#!/usr/bin/env python3
"""Market Check QA gate: big-four stop check (added 7 Dec 2026, Stewart-approved).

USAGE   python3 qa_stop_check.py <slot-folder> [--brief research/DATE-SLOT.md] [--no-network]
EXAMPLE python3 /workspace/elite-intel-market-check/creative/qa_stop_check.py /workspace/elite-intel-market-check/creative/2026-12-08-am

FAILS (exit 1) if any big-four coin whose latest completed UTC daily close OR Now price is below that slot's example stop is
still drawn as active on big-four.png (green range/entry/exit text or green bands), or if the sidecar disagrees with the brief
or with an independent Pionex re-fetch of the closes, or the card is not 1080x1350. Exit 2 = could not run (missing files).
Prints a per-coin close / stop / Now table. Network problems on the re-fetch are WARN only (use --no-network to skip).
"""
import sys, os, re, json, argparse, datetime as dt, urllib.request
import yaml
from PIL import Image

ROOT = "/workspace/elite-intel-market-check"
COINS = ["BTC", "ETH", "SOL", "XRP"]
TOP, BOT, NROWS_MIN = 0.905, 0.06, 3           # same row geometry as render_market_check.stack()
ACTIVE_COLORS = [(0x7e, 0xe7, 0x87), (0x3f, 0xb9, 0x50), (0xff, 0xa1, 0x98)]   # LGRN, GRN, exit-label pink: only drawn on active rows
TOL, MIN_PX = 14, 150

def active_pixels(im, i, n=4):
    h = (TOP - BOT) / max(n, NROWS_MIN); top_f = TOP - i * h; bot_f = top_f - h
    y0, y1 = int((1 - top_f) * im.height) + 4, int((1 - bot_f) * im.height) - 4
    box = im.crop((0, y0, im.width, y1)).convert("RGB"); n_px = 0
    for p in (box.get_flattened_data() if hasattr(box, "get_flattened_data") else box.getdata()):
        if any(abs(p[0]-c[0]) <= TOL and abs(p[1]-c[1]) <= TOL and abs(p[2]-c[2]) <= TOL for c in ACTIVE_COLORS): n_px += 1
    return n_px

def refetch_close(coin):
    u = f"https://api.pionex.com/api/v1/market/klines?symbol={coin}_USDT&interval=1D&limit=5"
    k = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20))["data"]["klines"]
    today = dt.datetime.now(dt.timezone.utc).date(); rows = []
    for r in k:
        d = dt.datetime.fromtimestamp(int(r["time"]) / 1000, dt.timezone.utc).date()
        if d < today: rows.append((d, float(r["close"])))
    rows.sort(); return str(rows[-1][0]), rows[-1][1]

def main():
    a = argparse.ArgumentParser(); a.add_argument("slot_dir"); a.add_argument("--brief"); a.add_argument("--no-network", action="store_true")
    g = a.parse_args(); slot = g.slot_dir.rstrip("/"); fails, warns = [], []
    png, side = f"{slot}/big-four.png", f"{slot}/stop-check.json"
    brief = g.brief or f"{ROOT}/research/{os.path.basename(slot)}.md"
    for f in (png, side, brief):
        if not os.path.exists(f): print(f"QA-STOP-CHECK ERROR missing {f}"); sys.exit(2)
    im = Image.open(png); doc = json.load(open(side))
    b = yaml.safe_load(re.search(r"```ya?ml\s*\n(.*?)```", open(brief).read(), re.S).group(1))
    bf = {p["coin"]: p for p in b["four"]}; recs = {r["coin"]: r for r in doc["coins"]}
    if im.size != (1080, 1350): fails.append(f"big-four.png is {im.size}, expected (1080, 1350)")
    if [p["coin"] for p in b["four"]] != COINS or sorted(recs) != sorted(COINS): fails.append(f"coins in brief/sidecar are not {COINS}")
    print(f"QA STOP CHECK  {slot}\n  brief {brief}\n  {'coin':<5} {'completed close (UTC date)':<30} {'stop':<12} {'Now':<10} {'below?':<8} {'drawn':<11} result")
    for i, c in enumerate(COINS):
        r, p = recs.get(c), bf.get(c)
        if not r or not p: continue
        stop, now = float(p["stop"]), float(p["now"]); close = r.get("last_completed_close"); cdate = r.get("last_completed_close_utc_date")
        if abs(float(r["stop"]) - stop) > 1e-9 or abs(float(r["now"]) - now) > 1e-9: fails.append(f"{c}: sidecar stop/Now differ from brief ({r['stop']}/{r['now']} vs {stop}/{now})")
        if not g.no_network:
            try:
                d2, c2 = refetch_close(c)
                if close is None or abs(c2 - close) / c2 > 0.005: fails.append(f"{c}: sidecar close {close} != Pionex {c2} for {d2}")
                elif d2 != cdate: warns.append(f"{c}: sidecar close date {cdate} != latest completed {d2}")
                close = c2 if close is None else close
            except Exception as e: warns.append(f"{c}: could not re-fetch close ({type(e).__name__}); trusted sidecar")
        below = (close is not None and close < stop) or now < stop
        px = active_pixels(im, i); drawn_active = px >= MIN_PX
        res = "OK"
        if below and drawn_active: res = "FAIL below stop but drawn ACTIVE"; fails.append(f"{c}: below stop (close {close}, Now {now}, stop {stop}) but drawn as active ({px} green px)")
        elif below and not r.get("not_active"): res = "FAIL sidecar says active"; fails.append(f"{c}: below stop but sidecar not_active is false")
        elif not below and not drawn_active: res = "FAIL above stop but drawn NOT ACTIVE"; fails.append(f"{c}: above stop but range not drawn as active ({px} green px)")
        cs = "n/a" if close is None else f"{close:<10.10g} ({cdate})"
        print(f"  {c:<5} {cs:<30} {stop:<12.10g} {now:<10.10g} {'YES' if below else 'no':<8} {'active' if drawn_active else 'NOT ACTIVE':<11} {res}")
    for w in warns: print("  WARN", w)
    for f_ in fails: print("  FAIL", f_)
    print("QA STOP CHECK:", "FAIL" if fails else "PASS"); sys.exit(1 if fails else 0)

if __name__ == "__main__": main()
