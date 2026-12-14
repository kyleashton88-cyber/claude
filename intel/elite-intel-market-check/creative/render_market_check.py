#!/usr/bin/env python3
"""Elite Intel — Market Check renderer (dark theme, code-plotted, phone-legible).

USAGE
  python render_market_check.py 2026-10-25 am          # reads research/2026-10-25-am.md -> creative/2026-10-25-am/
  python render_market_check.py --levels <levels.json> --scores <scores.csv> --bt <research/bt.json> --candles <dir> --out <dir>   # sample mode (levels.json from select.py)

OUTPUTS (brief mode) in creative/{date}-{am|pm}/
  combined.png (1920x1080, BTC/ETH/SOL/XRP 2x2 + legend), {coin}.png per rotation pick (1600x900),
  funding-feargreed.png, flows.png (1600x900 each), newstape.png (1600x300 red tape, Sydney times).

DATA / FETCHES
  Every level, price, reason, funding, fear&greed, flow and headline comes ONLY from the brief.
  The only network fetch: daily candles for the chart lines from the Pionex public API
  (https://api.pionex.com/api/v1/market/klines?symbol={COIN}_USDT&interval=1D&limit=90), same source as
  selection-*/select.py. If a local candles_{COIN}.csv exists in --candles dir it is used instead (no fetch).

RESEARCH BRIEF FORMAT  (research/{YYYY-MM-DD}-{am|pm}.md)
  No research file existed when this was written, so this format is defined here. Free markdown is allowed;
  the renderer reads ONLY the first ```yaml fenced block:

  ```yaml
  asof: "9:47pm 24 Oct 2026"          # Sydney local time (required; shown in footer as "... Sydney time")
  sources: "Pionex public API daily candles + CoinGecko"   # footer {sources}
  four:                                # exactly BTC, ETH, SOL, XRP for combined.png
    - coin: BTC
      now: 80672.37
      enter: 80594.89                  # single example entry. Or entry_range: [lo, hi] -> midpoint used, labelled
      exit: [85057.47, 87778.56]       # example exit zone
      bottom: 79615.30
      top: 87778.56
      stop: 76430.69
      grids: 13
      type: arithmetic                 # or geometric
      reason: "Crossed 30-day midline 5x; 46% of 90-day closes in range"   # ~8 words, computed from data, no predictions
                                       # (or omit reason and give cross30 + inside90 -> line built by data_reason())
  picks:                               # rotation picks, same fields; one 1600x900 chart each ({coin}.png); renders exactly the picks listed
    - coin: WLD
      ...
  funding:                             # perp funding rate in percent per 8h
    - {coin: BTC, rate_pct: 0.0100}
  fear_greed: {value: 42, label: "Fear"}
  flows:                               # e.g. ETF net flows, USD millions (negative = outflow)
    - {name: "BTC spot ETFs", usd_m: -120.5}
  news:                                # newstape, times in Sydney
    - {time: "7:15pm", headline: "..."}
  ```
"""
import sys, os, re, io, json, math, textwrap, argparse, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt, matplotlib.ticker, matplotlib.text
from PIL import Image
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = "/workspace/elite-intel-market-check"
SAMPLE_SKIP = {"WLD", "KAS", "DOT"}   # applied only in sample (--levels) mode for the 2026-10-24 sample; brief mode renders exactly the picks listed

def data_reason(cross30, inside90):
    """Reason line computed from data: scores.csv cross30 + research bt.json 'inside' (% of 90 daily closes in range)."""
    return f"Crossed 30-day midline {int(cross30)}x; {int(inside90)}% of 90-day closes in range"
BG, PANEL, TXT, GRN, RED, MUT, YEL, LGRN = "#0d1117", "#161b22", "#e6edf3", "#3fb950", "#ff5c5c", "#8b949e", "#ffd33d", "#7ee787"

_SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")

def _fmt_tiny(v, sig=4):
    """Compact 0.0ₙxxx (subscript leading zeros) to `sig` significant figures.

    Works for any sub-0.001 price (SHIB, PEPE, etc.), so long labels do not
    crush the sparkline. 4.44e-6 -> 0.0₅444; 1.23e-8 -> 0.0₇123.
    """
    if v == 0:
        return "0"
    rounded = float(f"{v:.{sig-1}e}")
    if rounded == 0:
        return "0"
    exp = int(np.floor(np.log10(rounded)))
    zeros = -exp - 1
    if zeros < 1:
        # rounded up into the normal decimal range (e.g. 9.996e-4 -> 0.001)
        return f"{rounded:.4f}".rstrip("0").rstrip(".")
    mantissa = rounded * (10 ** (zeros + 1))  # in [1, 10)
    digits = f"{mantissa:.{sig-1}f}".replace(".", "").rstrip("0") or "0"
    return "0.0" + str(zeros).translate(_SUB) + digits

def fmt(v):
    """Price label. Tiny values use compact subscript-zero notation so they fit."""
    v = float(v)
    if v < 0:
        return r"\$-" + fmt(-v)[2:]  # fmt(-v) starts with \$
    if v == 0:
        r = "0"
    elif v >= 1000:
        r = f"{v:,.0f}"
    elif v >= 10:
        r = f"{v:.2f}"
    elif v >= 0.01:
        r = f"{v:.4f}"
    elif v >= 0.001:
        r = f"{v:.5f}".rstrip("0").rstrip(".")
    else:
        r = _fmt_tiny(v)
    return "\\$" + r


def footer(f, src, asof, y=0.012, fs=12, color=None):
    t = f.text(0.5, y, f"Example only. General education, not financial advice. Data: {src}, as of {asof} Sydney time",
           color=color or MUT, fontsize=fs, ha="center", va="center")
    r = f.canvas.get_renderer(); W = f.get_window_extent(r).width * 0.98
    if t.get_window_extent(r).width > W:
        t.set_text(f"Example only. General education, not financial advice.\nData: {src}, as of {asof} Sydney time")
        t.set_linespacing(1.3); t.set_y(y + 0.008)
    while t.get_window_extent(r).width > W and t.get_fontsize() > 6:
        t.set_fontsize(t.get_fontsize() - 0.5)
    return t

def norm(p):
    """Normalise a level dict. Returns (p, note). Single enter wins; else midpoint of entry range."""
    p = dict(p); note = None
    if p.get("enter") is None:
        if p.get("optimal") is not None: p["enter"] = p["optimal"]
        elif p.get("entry_range") or p.get("entry"):
            lo, hi = p.get("entry_range") or p.get("entry"); p["enter"] = (lo + hi) / 2; note = "midpoint of entry range"
    return p, note

def candles(coin, cdir=None, n=90):
    fn = cdir and os.path.join(cdir, f"candles_{coin}.csv")
    if fn and os.path.exists(fn):
        return pd.read_csv(fn, parse_dates=["date"]).tail(n).reset_index(drop=True)
    import urllib.request
    u = f"https://api.pionex.com/api/v1/market/klines?symbol={coin}_USDT&interval=1D&limit={n}"
    k = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20))["data"]["klines"]
    d = pd.DataFrame(k).astype({c: float for c in ["open", "close", "high", "low"]}).sort_values("time")
    d["date"] = pd.to_datetime(d.time.astype("int64"), unit="ms"); return d.tail(n).reset_index(drop=True)

# ---- STOP CHECK (7 Dec 2026, Stewart-approved: permanent) -----------------------------------------
# A big-four coin whose latest COMPLETED UTC daily close, or whose Now price, is below the slot's example stop is drawn
# "Example range: NOT ACTIVE" (no range/entry/exit boxes or green bands; Now row + dashed example-stop line kept).
# The per-coin close/stop/Now values are written to <out>/stop-check.json. qa_stop_check.py re-checks the finished card.
import datetime as _dt

def last_completed_close(coin, cdir=None, today_utc=None):
    """(close, 'YYYY-MM-DD') of the last CLOSED UTC daily candle: the newest candle dated before today (UTC)."""
    today_utc = today_utc or _dt.datetime.now(_dt.timezone.utc).date()
    d = candles(coin, cdir, 5)
    d = d[d.date.dt.date < today_utc]
    if d.empty: raise ValueError(f"{coin}: no completed daily candle before {today_utc}")
    return float(d.close.iloc[-1]), str(d.date.iloc[-1].date())

def stop_check(four, cdir=None, today_utc=None, flags=None):
    """Annotate each big-four dict in place (lastclose, lastclose_date, inactive, inactive_reason); return sidecar records.
    Inactive if latest completed close < stop OR Now < stop. If the close cannot be fetched, falls back to Now only and says so."""
    recs = []
    for p in four:
        stop, now = float(p["stop"]), float(p["now"]); err = None
        try: close, cdate = last_completed_close(p["coin"], cdir, today_utc)
        except Exception as e: close, cdate, err = None, None, f"{type(e).__name__}: {e}"[:160]; print(f"WARNING stop-check {p['coin']}: close unavailable ({err}); using Now only")
        cb = close is not None and close < stop; nb = now < stop
        p["lastclose"], p["lastclose_date"] = close, cdate
        p["inactive_reason"] = "both" if (cb and nb) else "close" if cb else "now" if nb else None
        flag = (flags or {}).get(p["coin"]); p["onchain_flag"] = flag
        drop = (flag == "DROP")   # 14 Dec 2026 (Stewart): DROP-flagged coin shows NO active example range
        p["inactive"] = bool(cb or nb or drop)
        recs.append(dict(coin=p["coin"], stop=stop, now=now, last_completed_close=close, last_completed_close_utc_date=cdate,
                         close_below_stop=cb, now_below_stop=nb, onchain_flag=flag, not_active=p["inactive"],
                         reason=p["inactive_reason"] or ("onchain" if drop else None), close_error=err))
    return recs

def write_stop_check(recs, b, out, images=None):
    doc = dict(asof=b["asof"], generated_utc=_dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               rule="NOT ACTIVE if latest completed UTC daily close < example stop OR Now < example stop OR on-chain flag is DROP",
               close_source="Pionex public 1D klines (last closed UTC candle)", coins=recs,
               footer=dict(line1=FOOTER_LINE1, asof=b["asof"]), images=images or {})
    json.dump(doc, open(f"{out}/stop-check.json", "w"), indent=1)
    print("STOP CHECK  coin   completed-close(UTC date)        stop          Now   status")
    for r in recs:
        c = "n/a" if r["last_completed_close"] is None else f"{r['last_completed_close']:<12.10g}({r['last_completed_close_utc_date']})"
        print(f"            {r['coin']:<5} {c:<30} {r['stop']:<12.10g} {r['now']:<10.10g} " + (f"NOT ACTIVE ({r['reason']})" if r["not_active"] else "active"))

def now_marker(ax, n, now, enter=None):
    """Small 'now' dot (and tiny entry diamond) parked in the empty margin right of the latest candle, so it never covers
    candles or the price-axis labels (13/14 Dec presentability fix)."""
    ax.scatter([n + 1.8], [now], s=26, color=YEL, edgecolor="white", lw=0.6, zorder=7, clip_on=False)
    if enter is not None: ax.scatter([n + 4.2], [enter], marker="D", s=20, color=LGRN, edgecolor="white", lw=0.5, zorder=6, clip_on=False)

def plot_levels(ax, p, d, fs=1.0, ticks=15, mini=False):
    c = d.close.values; n = len(c); t = np.arange(n); lo, hi, sl = p["bottom"], p["top"], p["stop"]; r = hi - lo
    ax.set_facecolor(PANEL); ax.axvspan(n-30, n-1, color="#ffffff", alpha=0.05)
    ax.axhspan(lo, hi, color="#2ea043", alpha=0.12)
    g = (6 if mini else min(int(p.get("grids", 12)), 20) + 1)   # mini phone charts: ~5 example grid lines, not 20-60
    for y in (np.geomspace(lo, hi, g) if p.get("type") == "geometric" else np.linspace(lo, hi, g)):
        ax.axhline(y, color=GRN, ls="--", lw=0.6, alpha=0.40 if mini else 0.55)
    ax.axhspan(*p["exit"], color=RED, alpha=0.16)
    ax.axhline(hi, color=GRN, lw=1.8); ax.axhline(lo, color=GRN, lw=1.8); ax.axhline(sl, color=RED, lw=2.2)
    col = np.where(d.close >= d.open, GRN, "#f85149")
    ax.vlines(t, d.low, d.high, color=col, lw=0.8); ax.bar(t, (d.close-d.open).abs(), bottom=np.minimum(d.open, d.close), color=col, width=0.6)
    ax.plot(t, c, color="#39d0ff", lw=1.8)
    if mini:
        now_marker(ax, n, float(p.get("now", c[-1])), p["enter"])
        ax.set_ylim(min(d.low.min(), sl, float(p.get("now", c[-1]))) - r*0.15, max(d.high.max(), hi) + r*0.3); ax.set_xlim(-1, n+6)
    else:
        ax.scatter([n-1], [p["enter"]], marker="D", s=90*fs, color=LGRN, edgecolor="white", zorder=6)
        ax.scatter([n-1], [c[-1]], s=120*fs, color=YEL, edgecolor="white", lw=1.5, zorder=7)
        ax.set_ylim(min(d.low.min(), sl) - r*0.15, max(d.high.max(), hi) + r*0.3); ax.set_xlim(-1, n+1)
    tk = list(range(0, n, ticks)); ax.set_xticks(tk); ax.set_xticklabels([d.date.iloc[i].strftime("%-d %b") for i in tk])
    ax.yaxis.set_major_formatter(lambda v, _: fmt(v)); ax.tick_params(colors=TXT, labelsize=11*fs); ax.yaxis.tick_right()
    for s in ax.spines.values(): s.set_color("#30363d")

def level_rows(f, x, y, p, fs=1.0, step=0.06):
    rows = [("EXIT ZONE (example)", f"{fmt(p['exit'][0])} – {fmt(p['exit'][1])}", "#ffa198"),
            ("ENTER (example)", fmt(p["enter"]), GRN),
            ("RANGE TOP (example)", fmt(p["top"]), LGRN), ("RANGE BOTTOM (example)", fmt(p["bottom"]), LGRN)]
    for i, (lab, v, c) in enumerate(rows):
        yy = y - i*step
        f.text(x, yy, lab, color=c, fontsize=13*fs, weight="bold", va="center")
        f.text(x, yy - step*0.42, v, color=TXT if i != 1 else GRN, fontsize=(15 if i != 1 else 19)*fs, weight="bold", va="center")

def legend(f, x=0.70, y=0.86):
    items = [(GRN, "Green = example entry zone (bot buys lower)"), (RED, "Red = example exit zone (bot sells higher) / stop-loss")]
    for i, (c, t) in enumerate(items):
        yy = y - i*0.028
        f.add_artist(Rectangle((x, yy - 0.009), 0.014, 0.018, color=c, transform=f.transFigure))
        f.text(x + 0.02, yy, t, color=TXT, fontsize=12, ha="left", va="center")

def combined(four, src, asof, cdir, out):
    f = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=BG)
    f.text(0.02, 0.955, "GRID BOT BUILDER", color=TXT, fontsize=20, weight="bold", va="center")
    f.text(0.5, 0.955, "ELITE INTEL — MARKET CHECK", color=TXT, fontsize=28, weight="bold", ha="center", va="center")
    f.add_artist(plt.Line2D([0.36, 0.64], [0.93, 0.93], color=RED, lw=3))
    f.text(0.98, 0.955, asof.upper() + " SYDNEY", color=TXT, fontsize=18, ha="right", va="center")
    f.text(0.02, 0.905, "BTC / ETH / SOL / XRP — EXAMPLE GRID LEVELS", color=RED, fontsize=17, weight="bold", va="center")
    legend(f, y=0.912)
    f.add_artist(plt.Line2D([0.01, 0.99], [0.875, 0.875], color="#2ea043", lw=1.2))
    pos = [(0.015, 0.47), (0.51, 0.47), (0.015, 0.06), (0.51, 0.06)]; W, H = 0.475, 0.395
    for (x, y), p in zip(pos, four):
        f.add_artist(FancyBboxPatch((x, y), W, H, boxstyle="round,pad=0.004,rounding_size=0.01", fc=PANEL, ec="#2ea043", lw=1.5, transform=f.transFigure, zorder=-1))
        f.text(x+0.012, y+H-0.03, p["coin"], color=TXT, fontsize=26, weight="bold", va="center")
        f.text(x+0.075, y+H-0.03, "Now " + fmt(p["now"]), color=YEL, fontsize=24, weight="bold", va="center")
        f.text(x+W-0.012, y+H-0.03, f"Example grid: {p['grids']} lines, {p['type']}", color=MUT, fontsize=13, ha="right", va="center")
        f.text(x+0.012, y+H-0.072, p["reason"], color=TXT, fontsize=16, style="italic", va="center")
        level_rows(f, x+0.012, y+H-0.108, p, fs=0.9, step=0.05)
        f.text(x+0.012, y+0.035, f"STOP-LOSS (example) {fmt(p['stop'])}", color=RED, fontsize=26, weight="bold", va="center")
        ax = f.add_axes([x+0.185, y+0.075, W-0.245, H-0.175]); plot_levels(ax, p, candles(p["coin"], cdir), fs=0.9, ticks=30)
    footer(f, src, asof, y=0.022, fs=13)
    f.savefig(out, facecolor=BG); plt.close(f)

def coin_chart(p, src, asof, cdir, out):
    f = plt.figure(figsize=(16, 9), dpi=100, facecolor=BG)
    t = f.text(0.03, 0.94, p["coin"], color=TXT, fontsize=34, weight="bold", va="center")
    bb = t.get_window_extent(f.canvas.get_renderer()).transformed(f.transFigure.inverted())
    f.text(bb.x1 + 0.02, 0.94, "Now " + fmt(p["now"]), color=YEL, fontsize=30, weight="bold", va="center")
    f.text(0.97, 0.94, f"Example grid: {p['grids']} lines, {p['type']}", color=MUT, fontsize=16, ha="right", va="center")
    f.text(0.03, 0.88, p["reason"], color=TXT, fontsize=22, style="italic", va="center")
    level_rows(f, 0.03, 0.79, p, fs=1.3, step=0.12)
    ax = f.add_axes([0.32, 0.2, 0.6, 0.63]); plot_levels(ax, p, candles(p["coin"], cdir), fs=1.2)
    f.text(0.03, 0.115, f"STOP-LOSS (example) {fmt(p['stop'])}", color=RED, fontsize=40, weight="bold", va="center")
    f.text(0.92, 0.848, "Green band = example range · Red band = example exit zone", color=MUT, fontsize=13, ha="right", va="center")
    footer(f, src, asof, y=0.03, fs=12)
    f.savefig(out, facecolor=BG); plt.close(f)

def funding_fg(b, out):
    f = plt.figure(figsize=(16, 9), dpi=100, facecolor=BG)
    f.text(0.5, 0.93, "FUNDING RATES & FEAR/GREED", color=TXT, fontsize=32, weight="bold", ha="center")
    fu = b.get("funding", []); ax = f.add_axes([0.07, 0.15, 0.5, 0.68]); ax.set_facecolor(PANEL)
    if fu:
        names = [x["coin"] for x in fu]; v = [float(x["rate_pct"]) for x in fu]
        ax.barh(names, v, color=[GRN if a >= 0 else RED for a in v])
        for i, a in enumerate(v): ax.text(a, i, f" {a:+.4f}%", color=TXT, fontsize=16, va="center", ha="left" if a >= 0 else "right")
        lo, hi = min(v + [0]), max(v + [0]); pad = (hi - lo) * 0.35 or 0.001
        ax.set_xlim(lo - (pad if lo < 0 else 0), hi + (pad if hi > 0 else pad * 0.3))
        ax.axvline(0, color=MUT); ax.invert_yaxis()
    ax.set_title("Perp funding, % per 8h", color=TXT, fontsize=18); ax.tick_params(colors=TXT, labelsize=16)
    for s in ax.spines.values(): s.set_color("#30363d")
    fg = b.get("fear_greed") or {}
    if fg:
        v = int(fg["value"]); c = RED if v < 45 else (YEL if v <= 55 else GRN)
        f.text(0.79, 0.6, str(v), color=c, fontsize=110, weight="bold", ha="center", va="center")
        f.text(0.79, 0.42, fg.get("label", ""), color=c, fontsize=30, weight="bold", ha="center")
        f.text(0.79, 0.34, "Crypto Fear & Greed (0–100)", color=MUT, fontsize=16, ha="center")
    footer(f, b["sources"], b["asof"], y=0.03, fs=12); f.savefig(out, facecolor=BG); plt.close(f)

def flows(b, out):
    f = plt.figure(figsize=(16, 9), dpi=100, facecolor=BG)
    f.text(0.5, 0.93, "FLOWS", color=TXT, fontsize=32, weight="bold", ha="center")
    fl = b.get("flows", []); ax = f.add_axes([0.25, 0.15, 0.65, 0.68]); ax.set_facecolor(PANEL)
    if fl:
        names = [x["name"] for x in fl]; v = [float(x["usd_m"]) for x in fl]
        ax.barh(names, v, color=[GRN if a >= 0 else RED for a in v])
        for i, a in enumerate(v): ax.text(a, i, f" {'+' if a >= 0 else '-'}${abs(a):,.1f}M ", color=TXT, fontsize=16, va="center", ha="left" if a >= 0 else "right")
        lo, hi = min(v + [0]), max(v + [0]); pad = (hi - lo) * 0.35 or 1
        ax.set_xlim(lo - (pad if lo < 0 else 0), hi + (pad if hi > 0 else pad * 0.3))
        ax.axvline(0, color=MUT); ax.invert_yaxis()
    ax.set_title("Net flows, USD millions", color=TXT, fontsize=18); ax.tick_params(colors=TXT, labelsize=16)
    for s in ax.spines.values(): s.set_color("#30363d")
    footer(f, b["sources"], b["asof"], y=0.03, fs=12); f.savefig(out, facecolor=BG); plt.close(f)

def _clip(h, n=100):
    h = h.strip()
    if len(h) <= n:
        return h
    return h[:n].rsplit(" ", 1)[0].rstrip(",;:-") + "…"


def newstape(b, out):
    f = plt.figure(figsize=(16, 3), dpi=100, facecolor="#8b0000")
    f.text(0.015, 0.86, "NEWS TAPE · SYDNEY TIME", color="white", fontsize=18, weight="bold", va="center")
    items = b.get("news", [])[:4]
    for i, n in enumerate(items):
        y = 0.68 - i*0.15
        f.text(0.015, y, n["time"], color=YEL, fontsize=17, weight="bold", va="center")
        f.text(0.11, y, _clip(n["headline"]).replace("$", r"\$"), color="white", fontsize=17, va="center")
    footer(f, b["sources"], b["asof"], y=0.06, fs=11, color="#ffd0d0")
    f.savefig(out, facecolor="#8b0000"); plt.close(f)


# ---- PROPOSAL (4 Nov review): phone-first 3-image set, 1080x1350 portrait --------------------------
# Font floor: a 1080px-wide image is shown ~390px wide on a phone (x0.361). At dpi 100, px_on_phone = pt * 1.389 * 0.361 = pt * 0.50.
# MIN_BODY 22pt -> ~11px on phone; MIN_SMALL 18pt -> ~9px (ticks, footer only). Nothing on any image below MIN_SMALL.
MIN_BODY, MIN_SMALL, PW, PH = 22, 18, 10.8, 13.5

EXCH = r"\b(Pionex|Bybit|Binance|OKX|Coinbase|Kraken|Bitget|KuCoin|Gate\.io|MEXC|HTX|Huobi|Crypto\.com|Upbit|Bitstamp|Gemini)\b"
def neutral(t):
    """Strip exchange names from any on-image text (exchange-neutral rule)."""
    t = re.sub(EXCH + r"[- ]?(public )?(API|spot|funding|perps?)?", "exchange data", str(t))
    t = re.sub(r"(exchange data)(\s*[+,/&]\s*exchange data)+", r"\1", t)
    return re.sub(r"\s{2,}", " ", t).strip()

# ---- 14 Dec 2026 presentability fixes (Stewart: "make all fixes to intel for future posting") -------------------
FOOTER_LINE1 = "Example levels only. Education only. Not financial advice."
ASOF_RE = re.compile(r"^(1[0-2]|[1-9]):[0-5]\d(am|pm) (3[01]|[12]\d|[1-9]) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (20\d\d)$")
BRAND = "GridBot Builder"
# Banned on-image wording (plain-language rule + exchange-neutral rule). Linted at render time AND re-checked by qa_stop_check.py.
BANNED = [r"market[- ]?regime", r"regime gate", r"example[- ]stop rule", r"conditions? (do not|don't|dont) suit", r"suit a grid", EXCH]
IMAGES_META = {}

def validate_asof(asof):
    """The footer date is mandatory: 'as of {h:mm}{am|pm} {D Mon YYYY} Sydney time'. Anything else raises (no render)."""
    s_ = str(asof if asof is not None else "").strip()
    if not ASOF_RE.match(s_):
        raise ValueError(f"footer as-of must look like '2:48pm 14 Dec 2026' (h:mm am/pm, day, month, year); got {asof!r}. Refusing to render.")
    return s_

def footer_lines(data, asof):
    """THE one place the footer text is built. Line 1 = standard education line; line 2 = data + as-of with date and 'Sydney time'."""
    asof = validate_asof(asof)
    return FOOTER_LINE1, f"Data: {data}, as of {asof} Sydney time"

def footer_p(f, src, asof):
    """Two lines, >= MIN_SMALL. Falls back to a shorter data label if the full source list doesn't fit. Raises if asof lacks the date/time."""
    validate_asof(asof)
    r = f.canvas.get_renderer(); W = f.get_window_extent(r).width * 0.96
    for data in (neutral(src), "market data APIs"):
        l1, l2 = footer_lines(data, asof)
        t = f.text(0.5, 0.026, l1 + "\n" + l2, color=MUT, fontsize=MIN_SMALL, ha="center", va="center", linespacing=1.3)
        if t.get_window_extent(r).width <= W:
            f._footer = (l1, l2); return t
        t.remove()
    raise ValueError("footer does not fit at the minimum font size")

def lint_texts(texts, where=""):
    bad = [(t, p) for t in texts for p in BANNED if re.search(p, t, re.I)]
    if bad: raise ValueError(f"banned wording on {where}: " + "; ".join(f"{t!r} matches {p!r}" for t, p in bad[:5]))

def brand(f):
    """Small 'GridBot Builder' wordmark (only brand allowed) in the card header."""
    f.add_artist(FancyBboxPatch((0.03, 0.9715), 0.006, 0.0165, boxstyle="square,pad=0", fc=GRN, ec="none", transform=f.transFigure))
    f.text(0.045, 0.980, BRAND, color=LGRN, fontsize=MIN_SMALL, weight="bold", va="center")

def header(f, title, subtitle=None):
    brand(f)
    f.text(0.03, 0.949, title, color=TXT, fontsize=30, weight="bold", va="center")
    if subtitle: f.text(0.03, 0.918, subtitle, color=MUT, fontsize=MIN_SMALL, va="center")

def finalize(f, out, name, quantize=False, test_label=None):
    """Lint every string drawn on the figure, require brand + footer, save. big-four is saved as a quantised palette PNG."""
    if test_label:
        f.text(0.5, 0.5, test_label, color="#ff5c5c", alpha=0.22, fontsize=44, weight="bold", rotation=30, ha="center", va="center", zorder=100)
    texts = sorted({t.get_text().strip() for t in f.findobj(matplotlib.text.Text) if t.get_text().strip()})
    lint_texts(texts, name)
    if not any(BRAND in t for t in texts): raise ValueError(f"{name}: brand wordmark '{BRAND}' missing")
    ft = getattr(f, "_footer", None)
    if not ft or not ASOF_RE.search(ft[1].split(", as of ", 1)[-1].replace(" Sydney time", "")): raise ValueError(f"{name}: footer with date missing")
    path = f"{out}/{name}"
    if quantize:
        buf = io.BytesIO(); f.savefig(buf, format="png", facecolor=BG); plt.close(f); buf.seek(0)
        im = Image.open(buf).convert("RGB"); best = None
        for nc in (256, 192, 128, 96, 64):   # flat-fill palette PNG: Whop keeps palette PNGs as PNG (a 300 KB RGB PNG was re-encoded to JPEG)
            q = im.quantize(colors=nc, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
            q.save(path, format="PNG", optimize=True); best = (nc, os.path.getsize(path))
            if best[1] <= 125_000: break
        print(f"  {name}: palette PNG {best[0]} colours, {best[1]/1024:.0f} KB")
        IMAGES_META[name] = dict(texts=texts, footer=list(ft), palette_colours=best[0], bytes=best[1], size=list(im.size))
    else:
        f.savefig(path, facecolor=BG); plt.close(f)
        IMAGES_META[name] = dict(texts=texts, footer=list(ft), bytes=os.path.getsize(path), size=list(Image.open(path).size))

def onchain_flags(b, four=None):
    """On-chain flag per big-four coin, from the brief only: yaml 'onchain_flag' on the coin, else the brief's 'On-Chain Analyst'
    line ('BTC marked DROP'). Never guessed. Returns {coin: 'DROP'|...|None}."""
    coins = [p["coin"] for p in (four if four is not None else b.get("four", []))]
    fl = {c: None for c in coins}
    for p in (four if four is not None else b.get("four", [])):
        if p.get("onchain_flag"): fl[p["coin"]] = str(p["onchain_flag"]).upper()
    for line in str(b.get("_text", "")).splitlines():
        if "On-Chain Analyst" in line:
            for c in coins:
                if fl[c] is None and re.search(r"\b" + c + r"\b\**\s+marked\s+\**DROP\b", line): fl[c] = "DROP"
    return fl

def watched_context(b):
    """(reason, closest[]) for the empty coins-watched card. Only from the brief: yaml 'watched: {reason, closest}', else the
    brief's '**No rotation picks.**' line. If nothing is stated, a neutral line (never an invented cause)."""
    w = b.get("watched") or {}; reason = w.get("reason"); closest = w.get("closest")
    if closest: closest = [c["coin"] if isinstance(c, dict) else str(c) for c in closest]
    line = next((l for l in str(b.get("_text", "")).splitlines() if "No rotation picks" in l and l.lstrip().startswith("-")), "")
    if not reason and line:
        m = re.search(r"\b[Nn]o ([\w\- ]{0,30}?coin) cleared it", line)
        if m: reason = f"No {m.group(1)} cleared the " + ("grid-suited " if "grid-suited" in line else "") + "screen."
    if not closest and line:
        m = re.search(r"Closest:\s*(.*?)\.\s+Picks left", line)
        if m: closest = re.findall(r"(?:^|;\s*)([A-Z][A-Z0-9]{1,9}) \(", m.group(1))
    return (reason or "No coin cleared the rotation screen this run."), (closest or [])

def row_inactive(f, y, h, p, cdir):
    """Big-four row with NO active example range: close and/or Now below the example stop, or the brief's on-chain flag is DROP."""
    r = f.canvas.get_renderer(); drop = p.get("onchain_flag") == "DROP"
    t = f.text(0.03, y+h-0.012, p["coin"], color=TXT, fontsize=30, weight="bold", va="top")
    bb = t.get_window_extent(r).transformed(f.transFigure.inverted())
    f.text(bb.x1 + 0.03, y+h-0.012, "Now " + fmt(p["now"]), color=YEL, fontsize=26, weight="bold", va="top")
    f.text(0.03, y+h-0.06, "Example range: NOT ACTIVE", color=RED, fontsize=MIN_BODY, weight="bold", va="top")
    if drop:   # plain wording (14 Dec 2026): descriptive, never "conditions don't suit a grid today"
        lines = textwrap.wrap("On-chain flag on: no active example range shown", 30)
        if p.get("inactive_reason"): lines.append("Also below the example invalidation.")
        else: lines.append("Example stop " + fmt(p["stop"]))
    elif p.get("inactive_reason") == "now":   # close still above the stop, but Now is below it
        lines = ["Latest daily close " + fmt(p["lastclose"]), "Now price is below the example", "invalidation (" + fmt(p["stop"]) + "). Not in play."]
    else:
        lc = "Latest daily close " + fmt(p["lastclose"]) if p.get("lastclose") is not None else "Now price"
        lines = [lc, "is below the example invalidation", "(" + fmt(p["stop"]) + "). Previous range not in play."]
    for i, ln in enumerate(lines): f.text(0.03, y+h-0.094-i*0.034, ln, color=(RED if ln.startswith("Example stop") else TXT), fontsize=MIN_BODY, va="top")
    ax = f.add_axes([0.585, y+0.02, 0.28, h-0.035]); d = candles(p["coin"], cdir); c = d.close.values; n = len(c)
    ax.set_facecolor(PANEL); ax.plot(np.arange(n), c, color="#39d0ff", lw=1.8); ax.axhline(p["stop"], color=RED, lw=2.2, ls="--")
    now_marker(ax, n, float(p["now"])); ax.set_xlim(-1, n+6)
    tk = list(range(0, n, 45)); ax.set_xticks(tk); ax.set_xticklabels([d.date.iloc[i].strftime("%-d %b") for i in tk])
    ax.yaxis.set_major_formatter(lambda v, _: fmt(v)); ax.tick_params(colors=TXT, labelsize=MIN_SMALL); ax.yaxis.tick_right()
    ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(3))
    for s_ in ax.spines.values(): s_.set_color("#30363d")
    f.add_artist(plt.Line2D([0.03, 0.97], [y, y], color="#30363d", lw=1))

def row(f, y, h, p, cdir):
    """One coin row: name + now, example levels in big type, larger phone-size chart (few grid lines, small now marker)."""
    if p.get("inactive"): return row_inactive(f, y, h, p, cdir)   # stop check / on-chain DROP: no active range
    r = f.canvas.get_renderer()
    t = f.text(0.03, y+h-0.012, p["coin"], color=TXT, fontsize=30, weight="bold", va="top")
    bb = t.get_window_extent(r).transformed(f.transFigure.inverted())
    f.text(bb.x1 + 0.03, y+h-0.012, "Now " + fmt(p["now"]), color=YEL, fontsize=26, weight="bold", va="top")
    lines = [("Example range", f"{fmt(p['bottom'])}–{fmt(p['top'])}", LGRN),
             ("Example entry", fmt(p["enter"]), GRN),
             ("Example exit", f"{fmt(p['exit'][0])}–{fmt(p['exit'][1])}", "#ffa198"),
             ("Example stop", fmt(p["stop"]), RED)]
    VX = 0.275; xmax = VX; probes = []
    for lab, v, c in lines:
        pr = f.text(VX, 0, v, ha="left", color=c, fontsize=MIN_BODY, weight="bold", va="top", alpha=0)
        xmax = max(xmax, pr.get_window_extent(r).transformed(f.transFigure.inverted()).x1); probes.append(pr)
    for pr in probes: pr.remove()
    side_x0 = max(0.585, xmax + 0.02)
    use_side = (0.865 - side_x0) >= 0.20
    if use_side:
        for i, (lab, v, c) in enumerate(lines):
            yy = y + h - 0.06 - i*0.034
            f.text(0.03, yy, f"{lab}:", color=c, fontsize=MIN_BODY, va="top")
            f.text(VX, yy, v, ha="left", color=c, fontsize=MIN_BODY, weight="bold", va="top")
        ax = f.add_axes([side_x0, y+0.02, 0.865 - side_x0, h-0.035])
        plot_levels(ax, p, candles(p["coin"], cdir), fs=MIN_SMALL/11, ticks=45, mini=True)
    else:
        for i, (lab, v, c) in enumerate(lines):
            yy = y + h - 0.048 - i*0.026
            f.text(0.03, yy, f"{lab}:", color=c, fontsize=MIN_BODY, va="top")
            f.text(VX, yy, v, ha="left", color=c, fontsize=MIN_BODY, weight="bold", va="top")
        ch = max(0.10, h * 0.40)
        ax = f.add_axes([0.08, y+0.016, 0.80, ch])
        plot_levels(ax, p, candles(p["coin"], cdir), fs=MIN_SMALL/11, ticks=30, mini=True)
    ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(3))
    f.add_artist(plt.Line2D([0.03, 0.97], [y, y], color="#30363d", lw=1))


def stack(coins, title, src, asof, cdir, out, name, quantize=False, test_label=None):
    f = plt.figure(figsize=(PW, PH), dpi=100, facecolor=BG)
    header(f, title, "Green band = example range · Red = example exit zone / example stop")
    n = len(coins); top, bot = 0.905, 0.06; h = (top - bot) / max(n, 3)
    for i, p in enumerate(coins): row(f, top - (i+1)*h, h, p, cdir)
    footer_p(f, src, asof); finalize(f, out, name, quantize=quantize, test_label=test_label)

def draw_bars(f, ax, names, v, fmtv):
    """Horizontal bars with a minimum visible width (9% of the largest bar) so tiny values (ETH -3.0) still show; labels are
    anchored 8pt beyond the drawn bar end (clear of tiny bars) and the axis widens until every label sits inside the panel."""
    m = max(abs(a) for a in v) or 1; minw = m * 0.09
    shown = [0 if a == 0 else (a if abs(a) >= minw else math.copysign(minw, a)) for a in v]
    ax.barh(names, shown, color=[GRN if a >= 0 else RED for a in v]); ax.axvline(0, color=MUT); ax.invert_yaxis(); ax.set_xticks([])
    labs = [ax.annotate(f" {fmtv(a)} ", (sh, i), xytext=(8 if a >= 0 else -8, 0), textcoords="offset points", color=TXT, fontsize=MIN_SMALL,
                        va="center", ha="left" if a >= 0 else "right") for i, (a, sh) in enumerate(zip(v, shown))]
    r = f.canvas.get_renderer(); lim = m * 1.6
    for _ in range(12):
        ax.set_xlim(-lim, lim); box = ax.get_window_extent(r)
        if all(box.x0 <= l.get_window_extent(r).x0 and l.get_window_extent(r).x1 <= box.x1 for l in labs): break
        lim *= 1.15

def dashboard(b, out, name, test_label=None):
    """Funding + Fear & Greed + flows in one image. Funding chart uses the SAME reading quoted in the post."""
    f = plt.figure(figsize=(PW, PH), dpi=100, facecolor=BG)
    header(f, "MOOD & MONEY FLOWS")
    fg = b.get("fear_greed") or {}
    if fg:
        v = int(fg["value"]); c = RED if v < 45 else (YEL if v <= 55 else GRN)
        f.text(0.03, 0.86, f"Fear & Greed: {v}", color=c, fontsize=44, weight="bold", va="center")
        f.text(0.03, 0.81, f"{fg.get('label','')} (0 = fear, 100 = greed)", color=MUT, fontsize=MIN_BODY, va="center")
    for (key, lab, fmtv, yb) in (("funding", "Funding, % per 8h", lambda a: f"{a:+.4f}%", 0.45), ("flows", "ETF net flows, US$M", lambda a: f"{a:+,.1f}", 0.09)):
        rows = b.get(key, [])
        ax = f.add_axes([0.30, yb, 0.62, 0.25]); ax.set_facecolor(PANEL)
        dt_ = sorted({m for x in rows for m in re.findall(r"\((.*?)\)", x.get("name", ""))})
        if dt_: lab += " · " + ", ".join(dt_)
        f.text(0.03, yb+0.28, lab, color=TXT, fontsize=26, weight="bold", va="center")
        if rows:
            names = [re.sub(r"\s*\(.*?\)", "", x.get("coin") or x.get("name")) for x in rows]; v = [float(x.get("rate_pct", x.get("usd_m", 0))) for x in rows]
            draw_bars(f, ax, names, v, fmtv)
        ax.tick_params(colors=TXT, labelsize=MIN_BODY)
        for s in ax.spines.values(): s.set_color("#30363d")
    footer_p(f, b["sources"], b["asof"]); finalize(f, out, name, test_label=test_label)

def empty_watched(b, out, name, test_label=None):
    """Coins-watched card when the brief lists no rotation picks. The box is sized to its text; no colour legend (nothing coloured to explain).
    Reason + closest coins come only from the brief (watched_context); never invented."""
    f = plt.figure(figsize=(PW, PH), dpi=100, facecolor=BG)
    header(f, "COINS WATCHED · EXAMPLE LEVELS")
    reason, closest = watched_context(b)
    r = f.canvas.get_renderer(); inv = f.transFigure.inverted(); X0 = 0.07; pad = 0.03; y = 0.84
    items = [("No rotation picks this run.", 28, TXT, "bold", 0.025),
             (textwrap.fill(reason, 42), MIN_BODY, MUT, "normal", 0.03)]
    if closest:
        items += [("Closest, not picks:", MIN_BODY, YEL, "bold", 0.012), (textwrap.fill("  ·  ".join(closest), 42), MIN_BODY, TXT, "normal", 0.03)]
    items += [("This describes the screen result, not a signal.", MIN_BODY, MUT, "normal", 0.0)]
    xs, ys = [], []
    for txt, fs_, col, wt, gap in items:
        t = f.text(X0, y, txt, color=col, fontsize=fs_, weight=wt, ha="left", va="top", linespacing=1.4, zorder=5)
        bb = t.get_window_extent(r).transformed(inv); xs += [bb.x0, bb.x1]; ys += [bb.y0, bb.y1]; y = bb.y0 - gap
    f.add_artist(FancyBboxPatch((min(xs) - pad, min(ys) - pad), max(xs) - min(xs) + 2*pad, max(ys) - min(ys) + 2*pad,
                 boxstyle="round,pad=0,rounding_size=0.008", fc=PANEL, ec="#30363d", lw=1.2, transform=f.transFigure, zorder=1))
    footer_p(f, b["sources"], b["asof"]); finalize(f, out, name, test_label=test_label)

def proposal_set(b, four, picks, cdir, out):
    validate_asof(b["asof"])   # raises BEFORE anything is drawn if the footer date/time is missing or malformed
    IMAGES_META.clear(); tl = b.get("test_label")
    flags = onchain_flags(b, four)
    recs = stop_check(four, cdir, flags=flags)   # sets p["inactive"] used by row()
    stack(four, "BIG FOUR · EXAMPLE GRID LEVELS", b["sources"], b["asof"], cdir, out, "big-four.png", quantize=True, test_label=tl)
    if picks: stack(picks, "COINS WATCHED · EXAMPLE LEVELS", b["sources"], b["asof"], cdir, out, "watched.png", test_label=tl)
    else: empty_watched(b, out, "watched.png", test_label=tl)
    dashboard(b, out, "market.png", test_label=tl)
    write_stop_check(recs, b, out, IMAGES_META)   # <out>/stop-check.json (+ per-image text + footer for qa_stop_check.py)

def load_brief(path):
    import yaml
    m = re.search(r"```ya?ml\s*\n(.*?)```", open(path).read(), re.S)
    if not m: sys.exit(f"No ```yaml block in {path}")
    d = yaml.safe_load(m.group(1)); d["_text"] = open(path).read(); return d

def main():
    a = argparse.ArgumentParser(); a.add_argument("date", nargs="?"); a.add_argument("slot", nargs="?", choices=["am", "pm"])
    a.add_argument("--levels"); a.add_argument("--legacy", action="store_true", help="old 7-image 1920/1600 set (past posts only)"); a.add_argument("--candles"); a.add_argument("--out"); a.add_argument("--scores", help="scores.csv (sample mode)"); a.add_argument("--bt", help="research/bt.json (sample mode)"); a.add_argument("--brief", help="brief .md to read instead of research/{date}-{slot}.md (tests)")
    g = a.parse_args(); notes = []
    if g.levels:  # sample mode from select.py levels.json
        L = json.load(open(g.levels)); sc = pd.read_csv(g.scores).set_index("coin"); bt = json.load(open(g.bt))
        b = dict(asof=L["asof"].replace(" oct ", " Oct "), sources=L["source"], four=L["four"], picks=L["picks"])
        for p in b["four"] + b["picks"]:
            p["reason"] = data_reason(sc.loc[p["coin"], "cross30"], bt[p["coin"]]["inside"])
            print("REASON", p["coin"], "cross30=%s inside90=%s ->" % (sc.loc[p["coin"], "cross30"], bt[p["coin"]]["inside"]), p["reason"])
        out, cdir = g.out, g.candles
    else:
        b = load_brief(g.brief or f"{ROOT}/research/{g.date}-{g.slot}.md"); out = g.out or f"{ROOT}/creative/{g.date}-{g.slot}"; cdir = g.candles
    os.makedirs(out, exist_ok=True)
    four = []; picks = []
    for src, dst in ((b["four"], four), (b.get("picks", []), picks)):
        for p in src:
            q, note = norm(p)
            if not q.get("reason") and "cross30" in q: q["reason"] = data_reason(q["cross30"], q["inside90"])
            dst.append(q)
            if note: notes.append(f"{q['coin']}: {note}")
    if not g.levels and not g.legacy:
        proposal_set(b, four, picks, cdir, out); print("\n".join(sorted(os.listdir(out)))); return
    combined(four, b["sources"], b["asof"], cdir, f"{out}/combined.png")
    for p in [q for q in (four + picks if g.levels else picks) if not (g.levels and q["coin"] in SAMPLE_SKIP)]: coin_chart(p, b["sources"], b["asof"], cdir, f"{out}/{p['coin'].lower()}.png")
    if not g.levels:
        funding_fg(b, f"{out}/funding-feargreed.png"); flows(b, f"{out}/flows.png"); newstape(b, f"{out}/newstape.png")
    print("\n".join(sorted(os.listdir(out)))); [print("NOTE", n) for n in notes]

if __name__ == "__main__": main()
