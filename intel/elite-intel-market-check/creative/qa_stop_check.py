#!/usr/bin/env python3
"""Market Check QA gate: big-four stop check (added 7 Dec 2026, Stewart-approved).

USAGE   python3 qa_stop_check.py <slot-folder> [--brief research/DATE-SLOT.md] [--no-network]
EXAMPLE python3 /workspace/elite-intel-market-check/creative/qa_stop_check.py /workspace/elite-intel-market-check/creative/2026-12-08-am

FAILS (exit 1) if any big-four coin whose latest completed UTC daily close OR Now price is below that slot's example stop is
still drawn as active on big-four.png (green range/entry/exit text or green bands), or if the sidecar disagrees with the brief
or with an independent Pionex re-fetch of the closes, or the card is not 1080x1350. Exit 2 = could not run (missing files).
ALSO (14 Dec 2026 presentability fixes): every image (big-four, watched, market) must be 1080x1350, carry the standard footer line 1 and a
second line "as of {h:mm}{am|pm} {D Mon YYYY} Sydney time" matching the brief (checked in the sidecar AND by OCR of the pixels), show the
"GridBot Builder" wordmark, contain no banned wording (market-regime gate / example-stop rule / "conditions don't suit a grid" /
exchange names; checked in the sidecar text AND by OCR), a DROP-flagged coin must be drawn NOT ACTIVE, and big-four.png must be a
palette PNG (so Whop keeps it as PNG). Prints a per-coin close / stop / Now table. Network problems on the re-fetch are WARN only (use --no-network to skip).
"""
import sys, os, re, json, argparse, shutil, subprocess, tempfile, datetime as dt, urllib.request
import yaml
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_market_check import onchain_flags, BANNED, ASOF_RE, FOOTER_LINE1, BRAND   # single source of truth for the rules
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

def ocr(im):
    """tesseract text of a PIL image (2x upscale for the small grey footer). None if tesseract is not installed."""
    if not shutil.which("tesseract"): return None
    im = im.convert("L"); im = im.resize((im.width * 2, im.height * 2))
    with tempfile.TemporaryDirectory() as d:
        fp = os.path.join(d, "x.png"); im.save(fp)
        out = subprocess.run(["tesseract", fp, "stdout", "--psm", "6"], capture_output=True, text=True, timeout=120).stdout
    return re.sub(r"\s+", " ", out)

def presentability_checks(slot, doc, brief, warns):
    """14 Dec 2026 fixes: footer date, brand, banned wording, 1080x1350, palette big-four. Returns list of failure strings."""
    fails = []; asof = str(brief.get("asof", "")).strip()
    if not ASOF_RE.match(asof): fails.append(f"brief asof {asof!r} is not 'h:mm am/pm D Mon YYYY' (footer date/time rule)")
    m_ = ASOF_RE.match(asof); day, mon, year = (m_.group(3), m_.group(4), m_.group(5)) if m_ else (None, None, None)
    exp_l2_tail = f"as of {asof} Sydney time"
    side = doc.get("images") or {}
    print("  -- presentability checks --")
    for name in ("big-four.png", "watched.png", "market.png"):
        fp = f"{slot}/{name}"; tag = name
        if not os.path.exists(fp): fails.append(f"{name} is missing"); continue
        im = Image.open(fp)
        if im.size != (1080, 1350): fails.append(f"{name} is {im.size}, expected (1080, 1350)")
        meta = side.get(name)
        if not meta: fails.append(f"{name}: sidecar has no text/footer record (re-render with the current renderer)"); texts, ft = [], None
        else: texts, ft = meta.get("texts", []), meta.get("footer")
        # footer in sidecar
        if meta:
            if not ft or ft[0] != FOOTER_LINE1: fails.append(f"{name}: footer line 1 is not the standard line")
            if not ft or not ft[1].endswith(exp_l2_tail): fails.append(f"{name}: footer line 2 does not end with {exp_l2_tail!r} (got {ft[1] if ft else None!r})")
        # brand + banned wording (sidecar text)
        if meta and not any(BRAND in t for t in texts): fails.append(f"{name}: '{BRAND}' wordmark missing")
        for t in texts:
            for pat in BANNED:
                if re.search(pat, t, re.I): fails.append(f"{name}: banned wording {t!r} (pattern {pat})")
        # pixels: OCR of footer strip + whole image
        foot = ocr(im.crop((0, int(im.height * 0.925), im.width, im.height)))
        full = ocr(im)
        if foot is None: warns.append("tesseract not installed: footer/banned-wording OCR skipped")
        else:
            lo = foot.lower()
            toks = [("Sydney", "sydney" in lo), (f"day {day}", day and re.search(r"\b" + day + r"\b", foot)), (f"month {mon}", mon and mon.lower() in lo), (f"year {year}", year and year in foot)]
            miss = [t for t, ok in toks if not ok]
            if miss: fails.append(f"{name}: footer OCR is missing {miss} (read: {foot[-110:]!r})")
            for pat in BANNED:
                if re.search(pat, full, re.I): fails.append(f"{name}: banned wording found by OCR (pattern {pat})")
            if "gridbot builder" not in re.sub(r"[^a-z ]", "", full.lower()).replace("grid bot builder", "gridbot builder"): warns.append(f"{name}: OCR did not read the wordmark (sidecar has it)")
        print(f"  {tag:<13} {im.size[0]}x{im.size[1]} {im.mode} {os.path.getsize(fp)/1024:.0f} KB  footer/brand/banned: {'FAIL' if any(f_.startswith(name) for f_ in fails) else 'ok'}")
    fp = f"{slot}/big-four.png"
    if os.path.exists(fp):
        im = Image.open(fp)
        if im.format != "PNG" or im.mode != "P": fails.append(f"big-four.png must be a palette PNG (mode P) so Whop keeps it as PNG; it is {im.format}/{im.mode}")
        if os.path.getsize(fp) > 250_000: fails.append(f"big-four.png is {os.path.getsize(fp)/1024:.0f} KB (> 250 KB; Whop may re-encode it to JPEG)")
        elif os.path.getsize(fp) > 160_000: warns.append(f"big-four.png is {os.path.getsize(fp)/1024:.0f} KB (target ~100 KB)")
    return fails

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
    flags = onchain_flags({"four": b["four"], "_text": open(brief).read()})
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
        drop = flags.get(c) == "DROP"; expect_inactive = below or drop
        px = active_pixels(im, i); drawn_active = px >= MIN_PX
        res = "OK"
        if expect_inactive and drawn_active: res = "FAIL should be NOT ACTIVE but drawn ACTIVE"; fails.append(f"{c}: {'DROP-flagged' if drop else 'below stop'} (close {close}, Now {now}, stop {stop}) but drawn as active ({px} green px)")
        elif expect_inactive and not r.get("not_active"): res = "FAIL sidecar says active"; fails.append(f"{c}: {'DROP-flagged' if drop else 'below stop'} but sidecar not_active is false")
        elif not expect_inactive and not drawn_active: res = "FAIL above stop but drawn NOT ACTIVE"; fails.append(f"{c}: above stop (no DROP flag) but range not drawn as active ({px} green px)")
        cs = "n/a" if close is None else f"{close:<10.10g} ({cdate})"
        print(f"  {c:<5} {cs:<30} {stop:<12.10g} {now:<10.10g} {'YES' if below else 'no':<8} {'active' if drawn_active else 'NOT ACTIVE':<11} {res}")
    fails += presentability_checks(slot, doc, b, warns)
    for w in warns: print("  WARN", w)
    for f_ in fails: print("  FAIL", f_)
    print("QA STOP CHECK:", "FAIL" if fails else "PASS"); sys.exit(1 if fails else 0)

if __name__ == "__main__": main()
