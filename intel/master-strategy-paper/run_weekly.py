#!/usr/bin/env python3
"""Forward PAPER-trading tracker for the frozen grids. No accounts, no orders, no money.

Usage:
    python3 /workspace/master-strategy-paper/run_weekly.py
        Runs all three paper trades (BTC, ETH, ZEC), writes each strategy's report,
        and prints a combined weekly summary. Idempotent and resumable.
        Also writes the member-ready WEEKLY_SUMMARY.md and one equity chart per strategy
        (WEEKLY_SUMMARY_equity_{btc,eth,zec}.png) beside it.

    python3 /workspace/master-strategy-paper/run_weekly.py --only btc|eth|zec
    python3 /workspace/master-strategy-paper/run_weekly.py --replay-from 2026-11-02
        TEST ONLY, BTC only, writes into replay/ and does not touch state.
    python3 /workspace/master-strategy-paper/run_weekly.py --summary-only
        Rebuilds WEEKLY_SUMMARY.md and the charts from the saved WEEKLY_SUMMARY.json.
        No data fetch, no re-simulation, no state change. If the saved JSON has no equity
        curve yet (runs before 14 Dec 2026), the curve is rebuilt offline from the cached
        candles, cut off at the saved data-through time, and checked against the saved results.
"""
import argparse, json, os, sys
from datetime import datetime, timezone

import pandas as pd

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from tracker import run_strategy, one_line, local, pct, load_frozen

STRATS = {
    'btc': dict(cfg=ROOT, out=ROOT, state=os.path.join(ROOT, 'state'), data=os.path.join(ROOT, 'data')),
    'eth': dict(cfg=os.path.join(ROOT, 'strategies/eth'), out=os.path.join(ROOT, 'strategies/eth'),
                state=os.path.join(ROOT, 'strategies/eth/state'), data=os.path.join(ROOT, 'data')),
    'zec': dict(cfg=os.path.join(ROOT, 'strategies/zec'), out=os.path.join(ROOT, 'strategies/zec'),
                state=os.path.join(ROOT, 'strategies/zec/state'), data=os.path.join(ROOT, 'data')),
}
KEYS = ['btc', 'eth', 'zec']
TARGET_TRADES = 30
LABEL = 'Paper only. General education, not financial advice.'

RULE_WORDS = {
    'trades_ge_30': f'at least {TARGET_TRADES} trades',
    'win_rate_gt_75': 'win rate above 75%',
    'net_growth_gt_0': 'net growth above 0',
    'max_dd_le_15': 'max drawdown at most 15%',
    'no_liquidation': 'no liquidation',
}


def combined(reports):
    lines = ['Paper-trading suite (no money, no orders). Public Binance data only.', '']
    for r in reports:
        lines.append(one_line(r))
        lines.append('')
    lines.append('Frozen config sha256:')
    for r in reports:
        lines.append(f"  {r['id']}: {r['frozen_config_sha256']}")
    return '\n'.join(lines) + '\n'


# ---------------------------------------------------------------- presentation helpers

def plural(n, word):
    return f"{n} {word}" + ('' if n == 1 else 's')


def syd(ts):
    return pd.Timestamp(ts).tz_convert('Australia/Sydney')


def gen_time(ts):
    """e.g. 9:09am AEDT on Mon 14 Dec 2026"""
    t = syd(ts)
    return t.strftime('%-I:%M') + t.strftime('%p').lower() + f" {t.tzname()} on " + t.strftime('%a %-d %b %Y')


def coin_of(r):
    return (r.get('symbol') or 'BTCUSDT').replace('USDT', '')


def rule_words(code):
    return RULE_WORDS.get(code, code.replace('_', ' '))


def status_words(r):
    """Member wording of the pre-registered verdict. Reads the saved status; changes no result."""
    st = r['verdict']['status']
    t = r['tiers']['10000']
    n = t['cumulative']['trades']
    failing = sorted({k for v in r['verdict']['checks'].values() for k, ok in v.items() if not ok and k != 'trades_ge_30'})
    if st in ('PASS', 'FAIL'):
        base = 'Passed the 6-month check' if st == 'PASS' else 'Did not pass the 6-month check'
        return base if not failing or st == 'PASS' else base + ': not met: ' + ', '.join(rule_words(k) for k in failing)
    if n < TARGET_TRADES:
        base = f"Too early to judge ({n} of {TARGET_TRADES} trades)"
    else:
        base = 'Provisional until 1 Jun 2027'
    if failing:
        return base + '; not yet meeting: ' + ', '.join(rule_words(k) for k in failing)
    return base + '; all other checks currently met'


# ---------------------------------------------------------------- equity curves

def curve_from_cache(key, r):
    """Rebuild the $10k paper equity curve and buy-and-hold offline from cached candles.

    Uses only candles closed by the saved data-through time, so it reproduces the saved run.
    Returns None if the rebuilt result does not match the saved report.
    """
    import numpy as np
    from tracker import build, fetch_klines  # noqa: F401  (fetch not called)
    from engine5 import run as engine_run
    p_ = STRATS[key]
    cfg, _ = load_frozen(p_['cfg'])
    p = cfg['params']
    c = cfg['costs']
    symbol = cfg['symbol']
    tf = p.get('tf', cfg.get('signal_tf', '4h'))
    asof = pd.Timestamp(r['data_through_utc'])
    asof_ms = int(asof.timestamp() * 1000)

    def cached(path, tcol):
        df = pd.read_csv(path).astype(float)
        step = {'1h': 3600_000, '4h': 4 * 3600_000, '1d': 24 * 3600_000}
        iv = '1h' if path.endswith('_1h.csv') else ('4h' if path.endswith('_4h.csv') else '1d')
        return df[df[tcol] + step[iv] <= asof_ms]

    k1 = cached(os.path.join(p_['data'], f'{symbol}_perp_1h.csv'), 't')
    fu = pd.read_csv(os.path.join(p_['data'], f'{symbol}_funding.csv')).astype(float)
    fu = fu[fu.fundingTime <= asof_ms]
    kx = cached(os.path.join(p_['data'], f'{symbol}_perp_{tf}.csv'), 't')
    d, stf, sig, atr, vol1h, fund, lag_h = build(k1, fu, p)
    start_ts = pd.Timestamp(r['start_utc'])
    i0 = int(d.index.searchsorted(start_ts))
    end_i = int(d.index.searchsorted(pd.Timestamp(cfg['end_utc'])))
    i1 = min(len(d), end_i)
    if i1 - i0 < 2:
        return None
    rebuilt_asof = d.index[i1 - 1] + pd.Timedelta(hours=1)
    if rebuilt_asof != asof:
        print(f"  {key}: cached data ends {rebuilt_asof}, saved run is through {asof}; no curve drawn.")
        return None
    eq0 = 10000.0
    br_n = np.array(c['mmr_brackets']['upper'])
    br_r = np.array(c['mmr_brackets']['rate'])
    pnl, marg, s_, e_, r_, eqc = engine_run(
        d.o.values, d.h.values, d.l.values, d.c.values, d.qvol.values, sig, atr, vol1h, i0, i1,
        cfg['mode_geo'], p['side'], p['nlev'], cfg['derived']['k_dn'], cfg['derived']['k_up'], p['minstep'], p['stop'], p['tp'],
        p['maxbars'], float(cfg['leverage']), p['frac'], eq0, c['fee_maker'], c['fee_taker'], c['half_spread'], c['impact_y'],
        c['part_cap'], fund, br_n, br_r, p['cool'], c['risk_cap'], 0)
    saved_eq = r['tiers']['10000']['equity_now']
    bh = float(d.c.values[i1 - 1] / d.o.values[i0] - 1)
    saved_bh = r.get('buy_hold_pct', r.get('btc_buy_hold_pct'))
    if abs(float(eqc[-1]) - saved_eq) > 0.01 or abs(bh - saved_bh) > 1e-9:
        print(f"  {key}: rebuilt curve ends at {eqc[-1]:.2f} (saved {saved_eq:.2f}); no curve drawn.")
        return None
    return dict(tier='10000', t_utc=[str(t) for t in d.index[i0:i1]],
                paper=[round(float(x), 4) for x in eqc],
                buy_hold=[round(eq0 * float(x) / float(d.o.values[i0]), 4) for x in d.c.values[i0:i1]],
                source='rebuilt offline from cached candles')


def draw_chart(key, r, curve, gen_utc, path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates

    bg, panel, grid, fg, muted = '#0d1117', '#11161d', '#26303b', '#e6edf3', '#8b949e'
    paper_c, bh_c = '#2dd4bf', '#f0b429'
    t = [syd(x) + pd.Timedelta(hours=1) for x in curve['t_utc']]  # bar close time
    t = [x.tz_localize(None) for x in t]
    dpi = 120
    fig = plt.figure(figsize=(1080 / dpi, 640 / dpi), dpi=dpi, facecolor=bg)
    ax = fig.add_axes([0.09, 0.18, 0.87, 0.63], facecolor=panel)
    ax.plot(t, [x / 1000 for x in curve['buy_hold']], color=bh_c, lw=2.0, label=f"{coin_of(r)} buy-and-hold")
    ax.plot(t, [x / 1000 for x in curve['paper']], color=paper_c, lw=2.4, label='Paper equity ($10k start)')
    ax.axhline(10, color=muted, lw=0.8, ls=':')
    ax.grid(True, color=grid, lw=0.7)
    for sp in ax.spines.values():
        sp.set_color(grid)
    ax.tick_params(colors=muted, labelsize=10)
    ax.set_ylabel('Equity ($k, paper)', color=muted, fontsize=11)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter('$%.1fk'))
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%-d %b'))
    leg = ax.legend(loc='best', frameon=False, fontsize=11)
    for txt in leg.get_texts():
        txt.set_color(fg)
    cu = r['tiers']['10000']['cumulative']
    fig.text(0.05, 0.92, f"{r['id']}: paper equity vs buy-and-hold", color=fg, fontsize=17, weight='bold')
    fig.text(0.05, 0.865, f"{plural(cu['trades'], 'trade')} so far of {TARGET_TRADES}   ·   net since start {pct(cu['net_pnl_pct'])}"
             f"   ·   buy-and-hold {pct(r.get('buy_hold_pct', r.get('btc_buy_hold_pct')))}", color=muted, fontsize=11.5)
    fig.text(0.96, 0.925, 'PAPER ONLY', color=bg, fontsize=12, weight='bold', ha='right', va='center',
             bbox=dict(boxstyle='round,pad=0.4', fc=paper_c, ec='none'))
    g = syd(gen_utc)
    dt_ = syd(r['data_through_utc'])
    foot1 = "Paper only. General education, not financial advice. Past results don't guarantee future ones."
    foot2 = (f"Data through {dt_.strftime('%-I:%M%p %-d %b %Y').lower()} {dt_.tzname()}"
             f"   ·   Generated {g.strftime('%-I:%M%p %-d %b %Y').lower()} {g.tzname()}   ·   Dates in Sydney time")
    fig.text(0.05, 0.058, foot1, color=muted, fontsize=9)
    fig.text(0.05, 0.022, foot2, color=muted, fontsize=9)
    fig.savefig(path, dpi=dpi, facecolor=bg)
    plt.close(fig)


# ---------------------------------------------------------------- member-ready summary

def combined_md(reports, charts):
    gen = reports[0]['generated_utc']
    L = ['# Master Strategy: weekly paper-trade check', '',
         f'**{LABEL}**', '',
         'Three paper strategies, each tracked from its own start date with fixed settings. No exchange account, no orders, no money.', '',
         f"Generated {gen_time(gen)}. Data through {local(reports[0]['data_through_utc']).strip()}.", '',
         '## This week at a glance', '']
    for r in reports:
        t = r['tiers']['10000']
        cu, wk = t['cumulative'], t['this_week']
        L.append(f"- **{r['id']}**: {cu['trades']} of {TARGET_TRADES} trades so far; net since start {pct(cu['net_pnl_pct'])}; "
                 f"this week {pct(wk['net_pnl_pct'])} ({plural(wk['trades'], 'trade')}).")
    L += ['', '| Strategy | Trades (of 30) | Net since start | This week | Max drawdown | Status |',
          '|---|---|---|---|---|---|']
    for r in reports:
        t = r['tiers']['10000']
        cu, wk = t['cumulative'], t['this_week']
        L.append(f"| {r['id']} | {cu['trades']} of {TARGET_TRADES} | {pct(cu['net_pnl_pct'])} | {pct(wk['net_pnl_pct'])} "
                 f"({plural(wk['trades'], 'trade')}) | {cu['max_drawdown']*100:.2f}% | {status_words(r)} |")
    L += ['', 'Figures are for a $10,000 paper account, after fees and funding. "This week" covers the last 7 days. '
          'Max drawdown is the largest fall from a previous high.', '',
          '## Paper equity against buy-and-hold', '']
    for key, r in zip(KEYS, reports):
        L.append(f"### {r['id']}")
        L.append('')
        if charts.get(key):
            L.append(f"![{r['id']}: paper equity against buy-and-hold (paper only)]({charts[key]})")
        else:
            L.append('_Chart not available for this run._')
        op = r['tiers']['10000']['open_position']
        L += ['', f"{coin_of(r)} buy-and-hold since start: {pct(r.get('buy_hold_pct', r.get('btc_buy_hold_pct')))}. "
              + ('A paper grid is open at the moment.' if op else 'No paper grid is open at the moment.'), '']
    L += ['Results stay provisional until 1 Jun 2027, when each strategy has had six months.', '',
          f'**{LABEL}**', '',
          '## Appendix (data checks)', '',
          '| Strategy | Started | Frozen config sha256 (prefix) | Win rate | Liquidations | Candle cross-check |',
          '|---|---|---|---|---|---|']
    for r in reports:
        cu = r['tiers']['10000']['cumulative']
        wr = '–' if cu['win_rate'] is None else f"{cu['win_rate']*100:.1f}% ({cu['wins']} of {plural(cu['trades'], 'trade')})"
        chk = r.get('check_signal_tf') or {}
        L.append(f"| {r['id']} | {syd(r['start_utc']).strftime('%-d %b %Y')} | `{r['frozen_config_sha256'][:16]}…` | {wr} | "
                 f"{r['tiers']['10000']['liquidations']} | {chk.get('mismatches', 0)} mismatches in {plural(chk.get('bars_compared', 0), chk.get('tf', '4h') + ' bar')} |")
    L += ['', '$1,000,000 paper tier (same trades, larger size):', '',
          '| Strategy | Trades | Net since start | Max drawdown | Liquidations |', '|---|---|---|---|---|']
    for r in reports:
        m = r['tiers']['1000000']
        L.append(f"| {r['id']} | {m['cumulative']['trades']} | {pct(m['cumulative']['net_pnl_pct'])} | "
                 f"{m['cumulative']['max_drawdown']*100:.2f}% | {m['liquidations']} |")
    L += ['', 'Checks against the pre-registered 6-month rule ($10,000 tier):', '',
          '| Strategy | ' + ' | '.join(RULE_WORDS[k] for k in RULE_WORDS) + ' |',
          '|---|' + '---|' * len(RULE_WORDS)]
    for r in reports:
        v = r['verdict']['checks']['10000']
        L.append(f"| {r['id']} | " + ' | '.join('met' if v[k] else 'not met' for k in RULE_WORDS) + ' |')
    L += ['', 'Individual reports: `weekly_report.md` (BTC, started 1 Dec 2026), `strategies/eth/weekly_report.md`, `strategies/zec/weekly_report.md`.',
          f'Generated {gen_time(gen)}.', '']
    return '\n'.join(L)


def write_summary(reports, keys=KEYS, allow_rebuild=False):
    charts = {}
    for key, r in zip(keys, reports):
        curve = r.get('equity_curve')
        if (not curve or not curve.get('paper')) and allow_rebuild:
            curve = curve_from_cache(key, r)
            if curve:
                r['equity_curve'] = curve
        name = f'WEEKLY_SUMMARY_equity_{key}.png'
        if curve and curve.get('paper'):
            draw_chart(key, r, curve, reports[0]['generated_utc'], os.path.join(ROOT, name))
            charts[key] = name
    open(os.path.join(ROOT, 'WEEKLY_SUMMARY.md'), 'w').write(combined_md(reports, charts))
    return charts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', choices=list(STRATS), help='run one strategy instead of all three')
    ap.add_argument('--replay-from', help='TEST ONLY: BTC only, write into replay/, leave state untouched')
    ap.add_argument('--summary-only', action='store_true', help='rebuild WEEKLY_SUMMARY.md and charts from WEEKLY_SUMMARY.json only')
    a = ap.parse_args()
    if a.summary_only:
        saved = json.load(open(os.path.join(ROOT, 'WEEKLY_SUMMARY.json')))
        reports = saved['strategies']
        if len(reports) != 3:
            raise SystemExit('WEEKLY_SUMMARY.json does not hold all three strategies.')
        charts = write_summary(reports, allow_rebuild=True)
        json.dump(saved, open(os.path.join(ROOT, 'WEEKLY_SUMMARY.json'), 'w'), indent=1, default=str)
        print('Rebuilt WEEKLY_SUMMARY.md; charts:', charts)
        return
    if a.replay_from:
        p = STRATS['btc']
        r = run_strategy(p['cfg'], os.path.join(ROOT, 'replay'), p['state'], p['data'], replay_from=a.replay_from)
        print(one_line(r))
        return
    keys = [a.only] if a.only else KEYS
    reports = []
    for k in keys:
        p = STRATS[k]
        reports.append(run_strategy(p['cfg'], p['out'], p['state'], p['data']))
    text = combined(reports)
    if len(reports) == 3:
        write_summary(reports)
        json.dump(dict(generated_utc=reports[0]['generated_utc'], strategies=reports),
                  open(os.path.join(ROOT, 'WEEKLY_SUMMARY.json'), 'w'), indent=1, default=str)
    print(text)


if __name__ == '__main__':
    main()
