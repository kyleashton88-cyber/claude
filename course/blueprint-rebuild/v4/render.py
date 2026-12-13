"""BP-04 to BP-11 renderer (v4): beat plan from real voice timings, one picture per beat.

  python3 render.py 04 [--out /home/claude/out] [--stills-only]

Inputs: /home/claude/out/bp-NN/{voice.wav,timing.json} from voice_lessons.py,
the pass-list hero cards in heroes.py, illustration stills that passed QA
(v4/qa/illustrations_pass.json), and public daily prices in course/data.

Rules enforced here:
  * no picture is held longer than 8.0 s (beats are packed to 7.4 s or less)
  * no text under 28 px (style.font refuses it) and no text outside its box
  * the lesson title is drawn once, on the title card only
  * voice is the signed script word for word (checked by voice_lessons.py)
Video and audio are written outside the repo and never committed.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import heroes as heroes_mod  # noqa: E402
import motifs  # noqa: E402
import style as S  # noqa: E402
from style import CYAN, DIM, WHITE, Log  # noqa: E402

ROOT = S.ROOT
FPS = 30
MAX_BEAT = 7.4
XFADE = 0.20
DIP = 0.20
TEXTISH = {"keyline", "disclaimer", "end", "title", "lockup", "hero"}
# On-screen headlines only. The spoken track is not changed.
SCREEN = (
    ("05", "same test as 900", "Same test: 900 against about 54. Mark both Example."),
    ("05", "Equal dollars means", "Equal dollars: the same amount between each line."),
    ("05", "of dollars as the last gap", "Last gap: 175 to 200."),
    ("08", "Three hundred and thirty-nine is the distance", "339 above the middle. Not a result."),
    ("08", "Thirty-three thousand and eighty-six minus", "33,086 - 30,331"),
    ("11", "Thirty-three thousand and eighty-six minus", "33,086 - 30,331"),
    ("11", "thousand six hundred and thirty is three hundred", "27,630 is 339 above the middle."),
    ("11", "Twenty-seven thousand nine hundred and sixty-nine minus", "27,969 - 27,630"),
    ("11", "fee on the worked pair", "Worked pair fee: about US$0.54"),
    ("09", "sit just above", "Two prices inside the window sit just above 25,830."),
    ("09", "Six times 300 is 1,800", "Six times 300 is 1,800, not 5,401."),
    ("10", "Sixteen thousand one hundred and sixty", "16,160 divided by six is about 2,693."),
    ("10", "keep six gaps, at about 2,693", "Keep six gaps at about 2,693. Write the finish sentence."),
)
PRICES = json.loads((ROOT / "course/data/public-prices/btc-usd-windows.json").read_text())
VIS = ROOT / "course/visuals-25nov"
NEXT = {
    "04": "Choosing grid spacing and range", "05": "Entry and exit rules", "06": "Spot paper trading",
    "07": "Managing and monitoring", "08": "Common mistakes", "09": "Scaling up on spot",
    "10": "Optional wrap-up: the spot page, and what this course does not cover", "11": None,
}
LEGAL_STARTS = ("Education only", "Not financial advice", "This is general information", "Crypto is high risk",
                "Past performance")
DISCLAIMER_LINES = (
    "Education only. Not financial advice.",
    "This is general information and doesn't consider your objectives, financial situation or needs.",
    "Crypto is high risk; you could lose all the money you put in.",
    "Past performance is not a reliable indicator of future results.",
)
MONTHS = {m: i + 1 for i, m in enumerate(S.MONTHS)}
DATE_RE = re.compile(r"\b(\d{1,2}) (" + "|".join(S.MONTHS) + r")(?: (\d{4}))?")
NUM_RE = re.compile(r"(?<![\w.])\d{1,3}(?:,\d{3})+(?:\.\d+)?|(?<![\w.,])\d{4,6}(?![\d,])")


# ------------------------------------------------------------------ beats

def pack(timing: dict) -> list[dict]:
    sents = timing["sentences"]
    total = timing["duration"]
    words = timing["words"]
    slots = []
    for i, s in enumerate(sents):
        nxt = sents[i + 1]["s"] if i + 1 < len(sents) else total
        ws = [w for w in words if w["k"] == i]
        slots.append({"s": s["s"], "end": nxt, "p": s["p"], "words": ws, "k": i})
    slots[0]["s"] = 0.0
    beats = []
    cur = None
    for slot in slots:
        dur = slot["end"] - slot["s"]
        if dur > MAX_BEAT:
            if cur:
                beats.append(cur)
                cur = None
            parts = math.ceil(dur / MAX_BEAT)
            target = dur / parts
            chunk, start = [], slot["s"]
            for w in slot["words"]:
                chunk.append(w)
                if w["e"] - start >= target * 0.98 and len(beats) >= 0 and w is not slot["words"][-1]:
                    remaining = slot["end"] - w["e"]
                    if remaining > 1.2:
                        beats.append({"s": start, "end": w["e"], "p": slot["p"], "words": chunk, "ks": [slot["k"]]})
                        chunk, start = [], w["e"]
            beats.append({"s": start, "end": slot["end"], "p": slot["p"], "words": chunk, "ks": [slot["k"]]})
            continue
        if cur and (cur["p"] != slot["p"] or slot["end"] - cur["s"] > MAX_BEAT):
            beats.append(cur)
            cur = None
        if cur is None:
            cur = {"s": slot["s"], "end": slot["end"], "p": slot["p"], "words": list(slot["words"]), "ks": [slot["k"]]}
        else:
            cur["end"] = slot["end"]
            cur["words"] += slot["words"]
            cur["ks"].append(slot["k"])
    if cur:
        beats.append(cur)
    # split any leftover over-long beat at the middle word
    out = []
    for b in beats:
        while b["end"] - b["s"] > MAX_BEAT and len(b["words"]) > 2:
            mid = b["s"] + (b["end"] - b["s"]) / 2
            cut = min(range(1, len(b["words"])), key=lambda j: abs(b["words"][j]["s"] - mid))
            first = dict(b, end=b["words"][cut]["s"], words=b["words"][:cut])
            out.append(first)
            b = dict(b, s=b["words"][cut]["s"], words=b["words"][cut:])
        out.append(b)
    idx = 0
    for n, b in enumerate(out):
        b["n"] = n
        b["text"] = " ".join(w["w"] for w in b["words"])
        b["w0"] = idx
        idx += len(b["words"])
        b["w1"] = idx
    out[-1]["end"] = total + 0.35
    return out


def on_screen(number: str, text: str) -> str:
    """Punchy on-screen line. Spoken words stay in the audio."""
    low = text.lower()
    for lesson, needle, line in SCREEN:
        if number == lesson and needle.lower() in low:
            return line
    return text


def append_lockup(beats: list[dict], total: float) -> None:
    """Large wordmark card after the next-lesson card. At least 3s, at most 8s."""
    last = beats[-1]
    last["end"] = total + 0.35
    if last["end"] - last["s"] > 7.9:
        last["end"] = last["s"] + 7.9
    start = last["end"]
    beats.append({
        "n": last["n"] + 1,
        "s": start,
        "end": start + 3.5,
        "p": last["p"],
        "words": [],
        "text": "",
        "w0": last.get("w1", 0),
        "w1": last.get("w1", 0),
        "ks": [],
        "kind": "lockup",
    })


# ------------------------------------------------------------------ illustrations

def manifest_beats(number: str) -> list[dict]:
    rows, idx = [], 0
    for line in (VIS / f"BP-{number}" / "MANIFEST.md").read_text(encoding="utf-8").splitlines():
        if not re.match(r"\|\s*\d+\s*\|", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        n = len(cells[3].split())
        rows.append({"n": int(cells[0]), "sentence": cells[3], "chatgpt": cells[6] == "yes", "w0": idx, "w1": idx + n})
        idx += n
    return rows


def passed_illustrations(number: str) -> set[int]:
    path = HERE / "qa" / "illustrations_pass.json"
    if not path.is_file():
        return set()
    data = json.loads(path.read_text())
    got = data.get(f"BP-{number}", [])
    return {int(b) for b in got} if isinstance(got, list) else set()


# ------------------------------------------------------------------ charts

def _iso(day: str, month: str, year: str | None, default_year: str) -> str:
    return f"{year or default_year}-{MONTHS[month]:02d}-{int(day):02d}"


def chart_for(number: str, text: str):
    nums = [float(n.replace(",", "")) for n in NUM_RE.findall(text)]
    prices = [n for n in nums if 1000 <= n <= 200000 and not (1990 <= n <= 2030)]
    dates = DATE_RE.findall(text)
    if not prices and not dates:
        return None
    if "2020" in text:
        key = "crash_2020"
    elif any(v in text for v in ("56,555", "72,715")) or ("2024" in text and "March 2024" not in text and number == "10"):
        key = "second_range_2024"
    elif any(v in text for v in ("33,086", "71,397", "33,902")) or "2024" in text or "23 October" in text \
            or "24 October" in text:
        key = "breakout_2023"
    else:
        key = "range_2023"
    series = PRICES[key]
    lo = min(p["low"] for p in series)
    hi = max(p["high"] for p in series)
    if key == "breakout_2023":
        series = series[:]  # whole window
    year = series[0]["date"][:4]
    levels, seen = [], set()
    for v in prices:
        if lo * 0.75 <= v <= hi * 1.25 and v not in seen:
            seen.add(v)
            levels.append((v, f"Example {v:,.0f}"))
    marks = []
    for d, m, y in dates:
        iso = _iso(d, m, y, year)
        hit = next((p for p in series if p["date"] == iso), None)
        if hit:
            marks.append((iso, f"{int(d)} {m[:3]}"))
    if not levels and not marks:
        return None
    title = f"{S._date(series[0]['date'])} to {S._date(series[-1]['date'])}"
    return {"series": series, "levels": levels[:5], "marks": marks[:4], "title": title, "key": key}


# ------------------------------------------------------------------ assignment

def assign(number: str, beats: list[dict], timing: dict) -> None:
    paras = timing["paragraphs"]
    last_p = len(paras) - 1
    disc_p = next((i for i, p in enumerate(paras) if p.startswith("Education only")), 1)
    end_p = last_p if (paras[last_p].startswith("Next lesson") or "last lesson" in paras[last_p]) else None
    for b in beats:
        b["kind"] = None
    for b in beats:
        if b["p"] == 0 and b["n"] == 0:
            b["kind"] = "title"  # one title card; a long title line hands its second beat to the opening card
        elif b["p"] == disc_p:
            b["kind"] = "disclaimer"
        elif end_p is not None and b["p"] == end_p:
            b["kind"] = "end"
    # heroes
    for hero in heroes_mod.HEROES.get(number, []):
        start = next((b for b in beats if b["kind"] is None
                      and any(re.search(t, b["text"]) for t in hero["triggers"])), None)
        if start is None:
            print(f"  hero {hero['id']} not triggered", flush=True)
            continue
        need = heroes_mod.rows_needed(hero)
        span = max(need, 2)
        step = 0
        for b in beats[start["n"]:]:
            if b["kind"] is not None or b["p"] != start["p"] or step >= min(span + 1, 6):
                break
            b["kind"] = "hero"
            b["hero"] = hero["id"]
            b["step"] = step
            step += 1
    # charts
    for b in beats:
        if b["kind"] is None:
            c = chart_for(number, b["text"])
            if c:
                b["kind"] = "chart"
                b["chart"] = c
    # illustrations: most-overlapping plan beat that passed QA, used once, never twice in a row
    ok = passed_illustrations(number)
    plan = manifest_beats(number)
    used: set[int] = set()
    for b in beats:
        if b["kind"] is not None:
            continue
        best, overlap = None, 0
        for r in plan:
            if not r["chatgpt"] or r["n"] not in ok or r["n"] in used:
                continue
            o = min(b["w1"], r["w1"]) - max(b["w0"], r["w0"])
            if o > overlap:
                best, overlap = r, o
        if best and overlap >= max(4, 0.4 * (b["w1"] - b["w0"])):
            b["kind"] = "illustration"
            made = Path("/home/claude/out/images") / f"BP-{number}" / f"{best['n']:03d}.png"
            b["image"] = str(made if made.is_file() else VIS / f"BP-{number}" / "stills" / f"{best['n']:03d}.png")
            used.add(best["n"])
    prev = None
    for b in beats:
        if b["kind"] is None:
            b["kind"] = "keyline"
            b["motif"] = motifs.pick(b["text"], prev)
            prev = b["motif"]
        else:
            prev = None


# ------------------------------------------------------------------ pictures

def picture(number: str, title: str, b: dict, beats: list[dict], timing: dict) -> tuple[Image.Image, Log]:
    log = Log()
    kind = b["kind"]
    if kind == "illustration":
        im = Image.open(b["image"]).convert("RGB")
        if im.size != (S.W, S.H):
            im = im.resize((S.W, S.H), Image.Resampling.LANCZOS)
        return im, log
    # The disclaimer card already prints the footer line, so it does not get a second copy.
    im = S.background().copy() if kind in {"title", "lockup"} else S.chrome(number, title, log, footer=kind != "disclaimer")
    dr = ImageDraw.Draw(im)
    x0, y0, x1, y1 = S.STAGE
    if kind == "title":
        wm = S.scaled(S.wordmark(), 150)
        im.paste(wm, (S.MX - 10, 170), wm)
        masc = S.scaled(S.mascot(), 760)
        im.paste(masc, (S.W - masc.width - 60, 200), masc)
        S.one_line(dr, log, "GridBot Blueprint", (S.MX, 380), 44, "medium", DIM)
        S.one_line(dr, log, f"Lesson {int(number)}", (S.MX, 450), 60, "bold", CYAN)
        S.text_block(dr, log, title, (S.MX, 540, S.W - masc.width - 120, 860), 92, min_size=56, weight="bold",
                     color=WHITE)
        S.one_line(dr, log, S.FOOT, (S.MX, S.FOOT_Y), S.FOOT_PX, "medium", DIM)
    elif kind == "disclaimer":
        said = " ".join(bb["text"] for bb in beats if bb["kind"] == "disclaimer" and bb["n"] <= b["n"])
        legal_now = any(b["text"].startswith(s) or s in b["text"] for s in LEGAL_STARTS)
        if legal_now or b["n"] == min(bb["n"] for bb in beats if bb["kind"] == "disclaimer"):
            S.glass(dr, S.STAGE)
            S.one_line(dr, log, "Before we start", (x0 + 40, y0 + 30), 40, "bold", CYAN)
            y = y0 + 110
            for i, line in enumerate(DISCLAIMER_LINES):
                spoken = line.split(".")[0][:24] in said or line[:24] in said
                # The line being read now is cyan with a bar, so every disclaimer beat visibly changes.
                current = line[:20] in b["text"] or (i == 0 and b["text"].startswith(("Education", "Not financial")))
                size = 52 if i == 0 else 40
                if current:
                    dr.rounded_rectangle((x0 + 30, y - 4, x0 + 40, y + size + 8), 4, fill=CYAN)
                _, y = S.text_block(dr, log, line, (x0 + 60, y, x1 - 40, y + 140), size, min_size=36,
                                    weight="bold" if i == 0 else "medium",
                                    color=CYAN if current else (WHITE if spoken else DIM))
                y += 34
        else:
            S.glass(dr, S.STAGE)
            S.one_line(dr, log, "How this lesson works", (x0 + 40, y0 + 30), 40, "bold", CYAN)
            sents = [s["text"] for s in timing["sentences"] if s["p"] == b["p"]
                     and not any(s["text"].startswith(t) for t in LEGAL_STARTS)
                     and not s["text"].startswith("Crypto is high risk")]
            y = y0 + 110
            for s in sents:
                if s[:20] not in said:
                    continue
                dr.ellipse((x0 + 44, y + 14, x0 + 62, y + 32), fill=CYAN)
                _, y = S.text_block(dr, log, s, (x0 + 90, y, x1 - 40, y + 130), 40, min_size=32, weight="medium",
                                    color=WHITE)
                y += 26
    elif kind == "end":
        first_end = min(bb["n"] for bb in beats if bb["kind"] == "end")
        S.glass(dr, S.STAGE)
        masc = S.scaled(S.mascot(), 520)
        im.paste(masc, (x1 - masc.width - 30, y0 + 90), masc)
        if NEXT[number]:
            S.one_line(dr, log, "Next lesson", (x0 + 50, y0 + 60), 44, "medium", DIM)
            S.text_block(dr, log, NEXT[number], (x0 + 50, y0 + 130, x1 - masc.width - 80, y0 + 420), 72,
                         min_size=48, weight="bold", color=WHITE)
        else:
            S.one_line(dr, log, "End of the Blueprint", (x0 + 50, y0 + 60), 44, "medium", DIM)
            S.text_block(dr, log, "The spot page stands.", (x0 + 50, y0 + 130, x1 - masc.width - 80, y0 + 420),
                         72, min_size=48, weight="bold", color=WHITE)
        S.caption(dr, log, on_screen(number, b["text"]))
    elif kind == "lockup":
        wm = S.scaled(S.wordmark(), 280)
        im.paste(wm, ((S.W - wm.width) // 2, 280), wm)
        S.one_line(dr, log, S.FOOT, (S.MX, S.FOOT_Y), S.FOOT_PX, "medium", DIM)
    elif kind == "hero":
        hero = next(h for h in heroes_mod.HEROES[number] if h["id"] == b["hero"])
        extra = b["text"] if hero["layout"] == "selfcheck" else ""
        if extra.startswith("The answer is about US$0.54, from 0.1 percent of the"):
            extra = ("The answer is about US$0.54, from 0.1 percent of the 26,730 buy "
                     "and 0.1 percent of the 27,630 sell.")
        said = " ".join(bb["text"] for bb in beats if bb.get("hero") == hero["id"] and bb["n"] <= b["n"])
        span = sum(1 for bb in beats if bb.get("hero") == hero["id"])
        heroes_mod.draw(im, log, hero, b["step"], extra, said, span)
        # The skip card already prints its phrase. A second copy in the caption is a duplicate subtitle.
        card_lines = [str(row[1]).strip().rstrip(".").lower() for row in hero["rows"] if len(row) > 1]
        spoken = b["text"].strip().rstrip(".").lower()
        skip_dup = (hero["id"] == "11-5" and "skipped on purpose" in spoken) or spoken in card_lines
        if hero["layout"] != "selfcheck" and not skip_dup:
            S.caption(dr, log, on_screen(number, b["text"]))
    elif kind == "chart":
        c = b["chart"]
        S.chart(dr, log, S.STAGE, c["series"], levels=c["levels"], marks=c["marks"], title=c["title"])
        S.caption(dr, log, on_screen(number, b["text"]))
    else:  # keyline: the spoken line large, with a diagram of what it is about
        S.glass(dr, S.STAGE)
        shown = on_screen(number, b["text"])
        if re.search(r"\d", shown) or b.get("motif") in {"fee", "ladder", "band", "stop", "ruler", "size", "break", "calendar"}:
            S.example_badge(dr, log, x1 - 28, y0 + 18)
        dr.rounded_rectangle((x0 + 36, y0 + 70, x0 + 46, y1 - 60), 5, fill=CYAN)
        motif = b.get("motif")
        if motif:
            side = y1 - y0 - 100
            motifs.draw(dr, log, motif, (x1 - side - 40, y0 + 88, x1 - 40, y1 - 36))
            right = x1 - side - 90
        else:
            masc = S.scaled(S.mascot(), 420)
            im.paste(masc, (x1 - masc.width - 40, y1 - masc.height - 30), masc)
            right = x1 - masc.width - 80
        S.text_block(dr, log, shown, (x0 + 90, y0 + 70, right, y1 - 60), 64, min_size=40,
                     weight="bold", color=WHITE, hot=CYAN, valign="middle")
    return im, log


# ------------------------------------------------------------------ audio

def pad_bed(seconds: float, sr: int = 48000) -> np.ndarray:
    """Original slow pad: detuned partials, no melody, no rhythm. Fades in and out."""
    from scipy.signal import lfilter
    n = int(seconds * sr)
    t = np.arange(n, dtype=np.float64) / sr
    left = np.zeros(n)
    right = np.zeros(n)
    for freq, amp in [(98.0, 0.20), (146.83, 0.11), (196.0, 0.07), (246.94, 0.035)]:
        wob = 0.9 + 0.1 * np.sin(2 * np.pi * 0.04 * t + freq)
        left += amp * wob * np.sin(2 * np.pi * freq * t)
        right += amp * wob * np.sin(2 * np.pi * freq * 1.002 * t + 0.6)
    noise = lfilter([0.015], [1, -0.985], np.random.default_rng(7).normal(0, 1, n))
    noise *= 0.06 / (np.max(np.abs(noise)) + 1e-9)
    left += noise
    right += noise * 0.85
    st = np.stack([left, right], 1)
    st /= np.max(np.abs(st)) + 1e-9
    fi, fo = int(2.5 * sr), int(4.0 * sr)
    st[:fi] *= np.linspace(0, 1, fi)[:, None]
    st[-fo:] *= np.linspace(1, 0, fo)[:, None]
    return (st * 0.5).astype(np.float32)


def master_audio(work: Path, seconds: float) -> Path:
    voice = work / "voice.wav"
    bed = work / "bed.wav"
    sf.write(str(bed), pad_bed(seconds), 48000)
    mix = work / "mix.wav"
    # Bed sits about 17 dB under the voice before normalising.
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(voice), "-i", str(bed), "-filter_complex",
        f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,apad=whole_dur={seconds}[v];"
        "[1:a]volume=-17dB[b];[v][b]amix=inputs=2:duration=first:normalize=0[m]",
        "-map", "[m]", "-ar", "48000", str(mix)], check=True)
    probe = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mix), "-af",
                            "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
    m = json.loads(probe[probe.rindex("{"):probe.rindex("}") + 1])
    out = work / "master.wav"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(mix), "-af",
        f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
        "alimiter=limit=0.84:level=false,aresample=48000",
        "-ar", "48000", str(out)], check=True)
    return out


# ------------------------------------------------------------------ frames

def _textish(kind: str) -> bool:
    return kind in TEXTISH


def _plate(kind: str) -> bool:
    return kind in {"illustration", "chart"}


def _dip(a: str, b: str) -> bool:
    """Text must not crossfade over another card's words, including a plate headline."""
    if not a or not b:
        return False
    if _textish(a) and _textish(b):
        return True
    if _plate(a) and _textish(b):
        return True
    if _textish(a) and _plate(b):
        return True
    return False


def encode(work: Path, beats: list[dict], frames: list[np.ndarray], audio: Path, dest: Path, seconds: float) -> None:
    nframes = int(round(seconds * FPS))
    bg = cv2.cvtColor(np.asarray(S.background().convert("RGB")), cv2.COLOR_RGB2BGR)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{S.W}x{S.H}",
           "-r", str(FPS), "-i", "-", "-i", str(audio), "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high",
           "-r", str(FPS), "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2", "-shortest",
           "-movflags", "+faststart", str(dest)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    starts = [b["s"] for b in beats]
    bi = 0
    for f in range(nframes):
        t = f / FPS
        while bi + 1 < len(beats) and t >= starts[bi + 1]:
            bi += 1
        b = beats[bi]
        img = frames[bi]
        if b["kind"] == "illustration":
            dur = max(0.1, beats[bi]["end"] - b["s"])
            z = 1.0 + 0.035 * min(1.0, (t - b["s"]) / dur)
            M = cv2.getRotationMatrix2D((S.W / 2, S.H / 2), 0, z)
            img = cv2.warpAffine(img, M, (S.W, S.H), flags=cv2.INTER_LINEAR)
        prev_kind = beats[bi - 1]["kind"] if bi else ""
        next_kind = beats[bi + 1]["kind"] if bi + 1 < len(beats) else ""
        # Text cards dip to the background so two headlines never sit on screen together.
        if next_kind and _dip(b["kind"], next_kind):
            remain = beats[bi + 1]["s"] - t
            if 0 <= remain < DIP / 2:
                u = remain / (DIP / 2)
                img = cv2.addWeighted(img, u, bg, 1 - u, 0)
        elif prev_kind and _dip(prev_kind, b["kind"]) and t - b["s"] < DIP / 2:
            u = (t - b["s"]) / (DIP / 2)
            img = cv2.addWeighted(img, u, bg, 1 - u, 0)
        elif bi > 0 and t - b["s"] < XFADE and not _dip(prev_kind, b["kind"]):
            a = (t - b["s"]) / XFADE
            prev = frames[bi - 1]
            if beats[bi - 1]["kind"] == "illustration":
                M = cv2.getRotationMatrix2D((S.W / 2, S.H / 2), 0, 1.035)
                prev = cv2.warpAffine(prev, M, (S.W, S.H), flags=cv2.INTER_LINEAR)
            img = cv2.addWeighted(img, a, prev, 1 - a, 0)
        proc.stdin.write(img.tobytes())
        if f % (FPS * 60) == 0:
            print(f"  frame {f}/{nframes}", flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("ffmpeg failed")


def thumbnail(number: str, title: str, dest: Path) -> list:
    """1280x720 thumbnail: wordmark, lesson number, title, mascot. Drawn at 1080p, so 28 px floor holds."""
    log = Log()
    im = S.background().copy()
    dr = ImageDraw.Draw(im)
    wm = S.scaled(S.wordmark(), 130)
    im.paste(wm, (S.MX - 10, 90), wm)
    masc = S.scaled(S.mascot(), 860)
    im.paste(masc, (S.W - masc.width - 40, 150), masc)
    S.one_line(dr, log, f"Lesson {int(number)}", (S.MX, 330), 84, "bold", CYAN)
    S.text_block(dr, log, title, (S.MX, 450, S.W - masc.width - 60, 980), 120, min_size=72, weight="bold",
                 color=WHITE)
    im.resize((1280, 720), Image.Resampling.LANCZOS).save(dest, quality=92)
    return log.texts


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("number")
    ap.add_argument("--out", default="/home/claude/out")
    ap.add_argument("--stills-only", action="store_true")
    args = ap.parse_args()
    number = args.number
    work = Path(args.out) / f"bp-{number}"
    timing = json.loads((work / "timing.json").read_text())
    title = timing["title"].split(" ", 1)[1] if timing["title"].startswith("BP-") else timing["title"]
    beats = pack(timing)
    assign(number, beats, timing)
    append_lockup(beats, timing["duration"])
    frames, logs = [], []
    stills = work / "stills"
    stills.mkdir(exist_ok=True)
    for old in stills.glob("*.jpg"):
        old.unlink()
    for b in beats:
        im, log = picture(number, title, b, beats, timing)
        frames.append(cv2.cvtColor(np.asarray(im.convert("RGB")), cv2.COLOR_RGB2BGR))
        logs.append(log.texts)
        im.convert("RGB").resize((960, 540)).save(stills / f"{b['n']:03d}-{b['kind']}.jpg", quality=82)
    plan = [{k: v for k, v in b.items() if k not in ("words", "chart")} | (
        {"chart": {k: v for k, v in b["chart"].items() if k != "series"}} if "chart" in b else {})
        for b in beats]
    for p, lg, b in zip(plan, logs, beats):
        p["texts"] = lg
        p["hold"] = round(b["end"] - b["s"], 3)
    (work / "plan.json").write_text(json.dumps({"lesson": number, "title": title, "beats": plan}, indent=1))
    kinds = {}
    for b in beats:
        kinds[b["kind"]] = kinds.get(b["kind"], 0) + 1
    print(f"BP-{number}: {len(beats)} beats, longest hold {max(b['end'] - b['s'] for b in beats[:-1]):.2f}s, {kinds}")
    thumbnail(number, title, work / f"bp-{number}-thumbnail.jpg")
    if args.stills_only:
        return
    seconds = beats[-1]["end"]
    existing = work / "master.wav"
    reuse = False
    if existing.is_file():
        info = sf.info(str(existing))
        reuse = abs(info.frames / info.samplerate - seconds) < 0.05
    audio = existing if reuse else master_audio(work, seconds)
    if reuse:
        print(f"reuse audio {existing}")
    dest = work / f"bp-{number}.mp4"
    encode(work, beats, frames, audio, dest, seconds)
    print(f"wrote {dest}")


if __name__ == "__main__":
    main()
