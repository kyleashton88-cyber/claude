"""Shared paper-trading simulator. No accounts, no orders, no money. Public Binance data only."""
import hashlib, json, math, os, time
from datetime import datetime, timezone
import numpy as np, pandas as pd, requests

ROOT = os.path.dirname(os.path.abspath(__file__))
API = 'https://fapi.binance.com'
H = 3600_000
STEP = {'1h': H, '4h': 4 * H, '1d': 24 * H}


def load_frozen(cfg_dir):
    raw = open(os.path.join(cfg_dir, 'FROZEN_CONFIG.json'), 'rb').read()
    want = open(os.path.join(cfg_dir, 'FROZEN_CONFIG.sha256')).read().split()[0]
    if hashlib.sha256(raw).hexdigest() != want:
        raise SystemExit(f'ABORT: {cfg_dir}/FROZEN_CONFIG.json does not match its hash - the frozen config was changed.')
    cfg = json.loads(raw)
    eng = os.path.join(ROOT, os.path.basename(cfg['engine_file']))
    if hashlib.sha256(open(eng, 'rb').read()).hexdigest() != cfg['engine_sha256']:
        raise SystemExit('ABORT: engine5.py does not match the frozen engine hash.')
    return cfg, want


def ms(ts):
    return int(pd.Timestamp(ts).timestamp() * 1000)


def get(path, params, tries=5):
    err = ''
    for k in range(tries):
        try:
            r = requests.get(API + path, params=params, timeout=20)
            if r.status_code == 200:
                return r.json()
            err = f'HTTP {r.status_code}: {r.text[:200]}'
        except Exception as e:
            err = str(e)
        time.sleep(2 * (k + 1))
    raise RuntimeError(f'Binance public API unavailable ({path}): {err}')


def fetch_klines(path_csv, symbol, interval, start_ms, now_ms):
    step = STEP[interval]
    old = pd.read_csv(path_csv) if os.path.exists(path_csv) else pd.DataFrame(columns=['t', 'o', 'h', 'l', 'c', 'vol', 'qvol'])
    t = int(old.t.max()) + step if len(old) else start_ms
    rows = []
    while t + step <= now_ms:
        r = get('/fapi/v1/klines', dict(symbol=symbol, interval=interval, startTime=t, limit=1500))
        r = [k for k in r if k[6] < now_ms]
        if not r:
            break
        rows += r
        t = r[-1][0] + step
        time.sleep(0.15)
    if rows:
        d = pd.DataFrame(rows).iloc[:, [0, 1, 2, 3, 4, 5, 7]]
        d.columns = ['t', 'o', 'h', 'l', 'c', 'vol', 'qvol']
        old = pd.concat([old, d.astype(float)]).drop_duplicates('t').sort_values('t')
        old.to_csv(path_csv, index=False)
    return old.astype(float), len(rows)


def fetch_funding(path_csv, symbol, start_ms, now_ms):
    old = pd.read_csv(path_csv) if os.path.exists(path_csv) else pd.DataFrame(columns=['fundingTime', 'fundingRate'])
    t = int(old.fundingTime.max()) + 1 if len(old) else start_ms
    f = []
    while t < now_ms:
        r = get('/fapi/v1/fundingRate', dict(symbol=symbol, startTime=t, limit=1000))
        if not r:
            break
        f += r
        t = r[-1]['fundingTime'] + 1
        time.sleep(0.15)
        if len(r) < 1000:
            break
    if f:
        d = pd.DataFrame(f)[['fundingTime', 'fundingRate']].astype(float)
        old = pd.concat([old, d]).drop_duplicates('fundingTime').sort_values('fundingTime')
        old.to_csv(path_csv, index=False)
    return old.astype(float), len(f)


def rma(x, n):
    return x.ewm(alpha=1 / n, adjust=False).mean()


def indicators(s):
    h, l, c = s.h, s.l, s.c
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    atr = rma(tr, 14)
    up = h.diff(); dn = -l.diff()
    pdm = np.where((up > dn) & (up > 0), up, 0.0)
    ndm = np.where((dn > up) & (dn > 0), dn, 0.0)
    pdi = 100 * rma(pd.Series(pdm, s.index), 14) / atr
    ndi = 100 * rma(pd.Series(ndm, s.index), 14) / atr
    dx = 100 * (pdi - ndi).abs() / (pdi + ndi).replace(0, np.nan)
    adx = rma(dx.fillna(0), 14).ewm(span=3, adjust=False).mean()
    ma = c.rolling(20).mean(); sd = c.rolling(20).std(); bbw = 100 * 4 * sd / ma
    ema200 = c.ewm(span=200, adjust=False).mean(); ema50 = c.ewm(span=50, adjust=False).mean()
    atrp = atr / c; vrank = atrp.rolling(180).rank(pct=True); slope = (ema50 / ema50.shift(10) - 1).abs()
    return pd.DataFrame(dict(atr=atr, adx=adx, bbw=bbw, up=(c > ema200) & (ema50 > ema50.shift(10)), vrank=vrank, slope=slope, c=c))


def tf_frame(d, tf):
    if tf == '1h':
        return d[['o', 'h', 'l', 'c', 'qvol']].copy()
    return d.resample(tf.replace('d', 'D')).agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last', 'qvol': 'sum'})


def build(k1, fund_df, p):
    d = k1.set_index(pd.to_datetime(k1.t, unit='ms', utc=True)).sort_index()
    d = d.reindex(pd.date_range(d.index[0], d.index[-1], freq='1h'))
    d['c'] = d.c.ffill()
    for k in 'ohl':
        d[k] = d[k].fillna(d.c)
    d['vol'] = d.vol.fillna(0)
    d['qvol'] = d.qvol.fillna(0)
    ft = pd.to_datetime((fund_df.fundingTime // H) * H, unit='ms', utc=True)
    fs = pd.Series(fund_df.fundingRate.values, index=ft).groupby(level=0).sum()
    fund = fs.reindex(d.index + pd.Timedelta(hours=1)).fillna(0.0).values.astype(np.float64)
    tf = p.get('tf', '4h')
    s = tf_frame(d, tf)
    f = indicators(s)
    if tf == '4h':
        f.index = f.index + pd.Timedelta(hours=3)
        boundary = (d.index.hour % 4) == 3
        lag_h = 3
    elif tf == '1d':
        f.index = f.index + pd.Timedelta(hours=23)
        boundary = d.index.hour == 23
        lag_h = 23
    else:
        boundary = np.ones(len(d), bool)
        lag_h = 0
    m = f.reindex(d.index).ffill()
    g = (m.adx < p['adx']) & (m.bbw < p['bbw']) & (m.vrank >= p['vlo']) & (m.vrank <= p['vhi']) & (m.slope <= p['slope'])
    if p['trend']:
        g &= m.up.astype(bool)
    sig = (g.fillna(False).values & boundary).astype(np.int8)
    vol1h = np.log(d.c).diff().rolling(24).std().fillna(0.01).values
    return d, s, sig, m.atr.fillna(0).values, vol1h, fund, lag_h


def wilson(w, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    ph = w / n
    den = 1 + z * z / n
    c = ph + z * z / (2 * n)
    r = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n))
    return ((c - r) / den, (c + r) / den)


def stats(pnl, eqc, eq0):
    n = len(pnl)
    w = int((pnl > 0).sum())
    gw = float(pnl[pnl > 0].sum())
    gl = float(-pnl[pnl <= 0].sum())
    pf = (gw / gl) if gl > 0 else (None if gw == 0 else float('inf'))
    dd = float(np.max(1 - eqc / np.maximum.accumulate(eqc))) if len(eqc) else 0.0
    lo, hi = wilson(w, n)
    return dict(trades=n, wins=w, win_rate=(w / n if n else None), wr_ci95=[lo, hi], profit_factor=pf,
                max_drawdown=dd, net_pnl_pct=float(eqc[-1] / eq0 - 1) if len(eqc) else 0.0)


def pct(x):
    return '–' if x is None else f'{x * 100:+.2f}%'


def fmt_pf(x):
    return '–' if x is None else ('∞ (no losses)' if x == float('inf') else f'{x:.2f}')


def local(ts):
    t = pd.Timestamp(ts).tz_convert('Australia/Sydney')
    return t.strftime('%a %d %b %Y %H:%M ') + t.tzname()


def label(cfg):
    return f"{cfg['mode']} {cfg['symbol'].replace('USDT', '')} {cfg['signal_tf']} {cfg['leverage']}x"


def run_strategy(cfg_dir, out_dir, state_dir, data_dir, replay_from=None):
    from engine5 import run as engine_run
    cfg, cfg_hash = load_frozen(cfg_dir)
    p = cfg['params']
    c = cfg['costs']
    symbol = cfg['symbol']
    tf = p.get('tf', cfg.get('signal_tf', '4h'))
    now = datetime.now(timezone.utc)
    now_ms = int(now.timestamp() * 1000)
    end_ms = ms(cfg['end_utc'])
    cap_ms = min(now_ms, end_ms + H)
    os.makedirs(data_dir, exist_ok=True)
    k1, new1 = fetch_klines(os.path.join(data_dir, f'{symbol}_perp_1h.csv'), symbol, '1h', ms(cfg['warmup_start_utc']), cap_ms)
    fu, newf = fetch_funding(os.path.join(data_dir, f'{symbol}_funding.csv'), symbol, ms(cfg['warmup_start_utc']), cap_ms)
    start_ts = pd.Timestamp(replay_from, tz='UTC') if replay_from else pd.Timestamp(cfg['first_bar_utc'])
    kx, _ = fetch_klines(os.path.join(data_dir, f'{symbol}_perp_{tf}.csv'), symbol, tf, ms(start_ts - pd.Timedelta(days=14)), cap_ms)
    d, stf, sig, atr, vol1h, fund, lag_h = build(k1, fu, p)
    bx = kx.set_index(pd.to_datetime(kx.t, unit='ms', utc=True))
    common = stf.index.intersection(bx.index)
    common = [t for t in common if t + pd.Timedelta(hours=lag_h) <= d.index[-1]]
    mism = int(sum(not np.allclose(stf.loc[t, ['o', 'h', 'l', 'c']].values.astype(float),
                                   bx.loc[t, ['o', 'h', 'l', 'c']].values.astype(float), rtol=1e-9) for t in common))
    os.makedirs(out_dir, exist_ok=True)
    i0 = int(d.index.searchsorted(start_ts))
    end_i = int(d.index.searchsorted(pd.Timestamp(cfg['end_utc']))) if not replay_from else len(d)
    i1 = min(len(d), end_i)
    asof = d.index[i1 - 1] + pd.Timedelta(hours=1) if i1 > i0 else min(start_ts, d.index[-1] + pd.Timedelta(hours=1) if len(d) else start_ts)
    coin = symbol.replace('USDT', '')
    rep = dict(id=label(cfg), name=cfg['name'], symbol=symbol, generated_utc=now.strftime('%Y-%m-%dT%H:%M:%SZ'),
               frozen_config_sha256=cfg_hash, replay=bool(replay_from), start_utc=str(start_ts), end_utc=cfg['end_utc'],
               data_through_utc=str(asof), new_1h_bars=new1, new_funding_prints=newf,
               check_signal_tf=dict(tf=tf, bars_compared=len(common), mismatches=mism), tiers={})
    br_n = np.array(c['mmr_brackets']['upper'])
    br_r = np.array(c['mmr_brackets']['rate'])
    if i1 - i0 >= 2:
        bh = float(d.c.values[i1 - 1] / d.o.values[i0] - 1)
        for eq0 in cfg['tiers']:
            pnl, marg, s_, e_, r_, eqc = engine_run(
                d.o.values, d.h.values, d.l.values, d.c.values, d.qvol.values, sig, atr, vol1h, i0, i1,
                cfg['mode_geo'], p['side'], p['nlev'], cfg['derived']['k_dn'], cfg['derived']['k_up'], p['minstep'], p['stop'], p['tp'],
                p['maxbars'], float(cfg['leverage']), p['frac'], float(eq0), c['fee_maker'], c['fee_taker'], c['half_spread'], c['impact_y'],
                c['part_cap'], fund, br_n, br_r, p['cool'], c['risk_cap'], 0)
            is_open = len(r_) > 0 and r_[-1] == 5 and asof < pd.Timestamp(cfg['end_utc'])
            closed = slice(0, len(pnl) - 1) if is_open else slice(0, len(pnl))
            cum = stats(pnl[closed], eqc, eq0)
            wk_start = asof - pd.Timedelta(days=7)
            jw = max(0, int(d.index.searchsorted(wk_start)) - i0)
            ends = d.index[e_[closed]] + pd.Timedelta(hours=1)
            wk_mask = np.asarray(ends > wk_start)
            eq_w0 = eqc[jw - 1] if jw > 0 else float(eq0)
            wk = stats(pnl[closed][wk_mask], eqc[jw:] if jw < len(eqc) else eqc[-1:], eq_w0)
            wk['net_pnl_pct'] = float(eqc[-1] / eq_w0 - 1)
            trades = [dict(open_utc=str(d.index[s_[k]]), close_utc=str(d.index[e_[k]] + pd.Timedelta(hours=1)),
                           margin=float(marg[k]), pnl=float(pnl[k]),
                           reason={1: 'take-profit', 2: 'stop', 3: 'time stop', 4: 'LIQUIDATION', 5: 'window end'}[int(r_[k])])
                      for k in range(len(pnl))][closed]
            if str(eq0) == '10000':
                # Presentation only: the $10k mark-to-market curve and buy-and-hold, for the weekly equity chart.
                rep['equity_curve'] = dict(
                    tier='10000',
                    t_utc=[str(t) for t in d.index[i0:i1]],
                    paper=[round(float(x), 4) for x in eqc],
                    buy_hold=[round(float(eq0) * float(x) / float(d.o.values[i0]), 4) for x in d.c.values[i0:i1]])
            rep['tiers'][str(eq0)] = dict(start_equity=eq0, equity_now=float(eqc[-1]), cumulative=cum, this_week=wk,
                liquidations=int((r_ == 4).sum()),
                open_position=(dict(opened_utc=str(d.index[s_[-1]]), margin=float(marg[-1]),
                                    mark_pnl_after_exit_costs=float(pnl[-1])) if is_open else None),
                trades=trades)
        rep['buy_hold_pct'] = bh
        if coin == 'BTC':
            rep['btc_buy_hold_pct'] = bh  # keep the original BTC field name
    else:
        rep['buy_hold_pct'] = 0.0
        if coin == 'BTC':
            rep['btc_buy_hold_pct'] = 0.0
        rep['equity_curve'] = dict(tier='10000', t_utc=[], paper=[], buy_hold=[])
        for eq0 in cfg['tiers']:
            z = stats(np.zeros(0), np.array([float(eq0)]), eq0)
            rep['tiers'][str(eq0)] = dict(start_equity=eq0, equity_now=float(eq0), cumulative=z, this_week=z,
                                          liquidations=0, open_position=None, trades=[])

    def verdict_checks(t):
        cu = t['cumulative']
        return dict(trades_ge_30=cu['trades'] >= 30, win_rate_gt_75=(cu['win_rate'] or 0) > 0.75,
                    net_growth_gt_0=cu['net_pnl_pct'] > 0, max_dd_le_15=cu['max_drawdown'] <= 0.15,
                    no_liquidation=t['liquidations'] == 0)

    finished = asof >= pd.Timestamp(cfg['end_utc']) - pd.Timedelta(hours=1)
    checks = {k: verdict_checks(v) for k, v in rep['tiers'].items()}
    allok = all(all(v.values()) for v in checks.values())
    if finished:
        status = 'PASS' if allok else 'FAIL'
    else:
        n10 = rep['tiers']['10000']['cumulative']['trades']
        bad = sorted({k for v in checks.values() for k, ok in v.items() if not ok and k != 'trades_ge_30'})
        status = f"provisional: {n10} of the 30 trades needed so far; " + ('all other checks currently met' if not bad else 'currently failing: ' + ', '.join(bad))
    rep['verdict'] = dict(final=finished and not replay_from, status=status, checks=checks)
    json.dump(rep, open(os.path.join(out_dir, 'weekly_report.json'), 'w'), indent=1, default=str)
    open(os.path.join(out_dir, 'weekly_report.md'), 'w').write(render(cfg, rep))
    if not replay_from:
        os.makedirs(state_dir, exist_ok=True)
        led = os.path.join(state_dir, 'ledger.jsonl')
        seen = set()
        if os.path.exists(led):
            seen = {json.loads(l)['data_through_utc'] for l in open(led) if l.strip()}
        if rep['data_through_utc'] not in seen:
            line = dict(run_utc=rep['generated_utc'], data_through_utc=rep['data_through_utc'],
                        buy_hold_pct=rep['buy_hold_pct'], status=rep['verdict']['status'],
                        **{f'tier_{k}': dict(equity=v['equity_now'],
                                             **{x: v['cumulative'][x] for x in ('trades', 'wins', 'win_rate', 'net_pnl_pct', 'max_drawdown', 'profit_factor')},
                                             liquidations=v['liquidations'], open=v['open_position'] is not None)
                           for k, v in rep['tiers'].items()})
            open(led, 'a').write(json.dumps(line, default=str) + '\n')
        json.dump(dict(last_run_utc=rep['generated_utc'], data_through_utc=rep['data_through_utc'],
                       frozen_config_sha256=cfg_hash, cached_1h_bars=len(k1), cached_funding_prints=len(fu)),
                  open(os.path.join(state_dir, 'state.json'), 'w'), indent=1)
    return rep


def render(cfg, r):
    coin = cfg['symbol'].replace('USDT', '')
    L = [f"# Paper-trading tracker: {label(cfg)}{' (REPLAY TEST, not the real paper run)' if r['replay'] else ''}", '',
         'Paper only: no exchange account, no orders, no money. Public Binance data, frozen settings, same engine and costs as the research rounds.', '',
         f"- Frozen config sha256: `{r['frozen_config_sha256']}`",
         f"- Period: {local(r['start_utc'])} to {local(cfg['end_utc'])}; data through {local(r['data_through_utc'])}",
         f"- {r['check_signal_tf']['tf']} bar cross-check vs Binance: {r['check_signal_tf']['bars_compared']} bars, {r['check_signal_tf']['mismatches']} mismatches",
         f"- {coin} buy-and-hold since start: {pct(r['buy_hold_pct'])}",
         f"- Verdict status (pre-registered rule): **{r['verdict']['status']}**", '']
    for k, t in r['tiers'].items():
        cu, wk = t['cumulative'], t['this_week']
        L += [f"## ${int(float(k)):,} notional", '',
              '| | Trades | Win rate (95% CI) | Net P&L after fees+funding | Max DD | Profit factor |',
              '|---|---|---|---|---|---|']
        for name, s in (('Since start', cu), ('Last 7 days', wk)):
            wr = '–' if s['win_rate'] is None else f"{s['win_rate']*100:.1f}% ({s['wr_ci95'][0]*100:.0f}-{s['wr_ci95'][1]*100:.0f}%)"
            L.append(f"| {name} | {s['trades']} | {wr} | {pct(s['net_pnl_pct'])} | {s['max_drawdown']*100:.2f}% | {fmt_pf(s['profit_factor'])} |")
        op = t['open_position']
        L += ['', f"- Equity now: ${t['equity_now']:,.2f} (open position marked at last close incl. taker exit cost)",
              f"- Open position: {'none' if not op else 'grid opened ' + local(op['opened_utc']) + f', margin ${op['margin']:,.2f}, mark P&L ${op['mark_pnl_after_exit_costs']:,.2f}'}",
              f"- Liquidations: {t['liquidations']}", '']
        if t['trades']:
            L += ['| Opened | Closed | Margin | Net P&L | Exit |', '|---|---|---|---|---|'] + [
                f"| {local(x['open_utc'])} | {local(x['close_utc'])} | ${x['margin']:,.2f} | ${x['pnl']:,.2f} | {x['reason']} |"
                for x in t['trades'][-15:]] + ['']
    L += ['## 6-month rule checks', '',
          '| Tier | ≥30 trades | WR >75% | Net growth >0 | Max DD ≤15% | No liquidation |', '|---|---|---|---|---|---|']
    for k, v in r['verdict']['checks'].items():
        L.append(f"| ${int(float(k)):,} | " + ' | '.join('yes' if v[x] else 'no' for x in ('trades_ge_30', 'win_rate_gt_75', 'net_growth_gt_0', 'max_dd_le_15', 'no_liquidation')) + ' |')
    L += ['', 'Provisional until the end date; the verdict is final only after 1 Jun 2027. Research only, not financial advice.']
    return '\n'.join(L) + '\n'


def one_line(r, cfg=None):
    t = r['tiers']['10000']
    cu, wk = t['cumulative'], t['this_week']
    m = r['tiers']['1000000']
    wr = 'no closed trades yet' if cu['trades'] == 0 else f"{cu['wins']}/{cu['trades']} wins ({cu['win_rate']*100:.1f}%, 95% CI {cu['wr_ci95'][0]*100:.0f}-{cu['wr_ci95'][1]*100:.0f}%)"
    op = t['open_position']
    name = r.get('id') or (label(cfg) if cfg else 'paper grid')
    coin = (r.get('symbol') or 'BTCUSDT').replace('USDT', '')
    chk = r.get('check_signal_tf') or r.get('check_4h') or {}
    return '\n'.join([
        f"{'[REPLAY TEST] ' if r['replay'] else ''}{name}, data through {local(r['data_through_utc'])}:",
        f"  $10k: {wr}; net {pct(cu['net_pnl_pct'])} since start ({pct(wk['net_pnl_pct'])} this week, {wk['trades']} trades); max DD {cu['max_drawdown']*100:.2f}%; PF {fmt_pf(cu['profit_factor'])}; liquidations {t['liquidations']}.",
        f"  $1M:  net {pct(m['cumulative']['net_pnl_pct'])}, {m['cumulative']['trades']} trades, max DD {m['cumulative']['max_drawdown']*100:.2f}%, liquidations {m['liquidations']}.",
        f"  Open grid: {'none' if not op else 'yes, opened ' + local(op['opened_utc']) + f', mark {pct(op['mark_pnl_after_exit_costs']/t['start_equity'])} of equity'}. {coin} buy-and-hold since start: {pct(r.get('buy_hold_pct', r.get('btc_buy_hold_pct')))}.",
        f"  Status vs the pre-registered 6-month rule: {r['verdict']['status']}. {chk.get('tf', '4h')} data check: {chk.get('mismatches', 0)} mismatches in {chk.get('bars_compared', 0)} bars."
    ])
