"""Automated image QA for the BP-04 to BP-11 illustration beats (visuals-25nov).

Checks each illustration still against the parts of the image-quality rubric
that a machine can measure, then a person scores clarity, composition and
craft from contact sheets (see ILLUSTRATION_QA.md).

Machine checks (tesseract OCR, 2x upscale, confidence >= 45; small-text needs >= 60):
  legibility   every word box at least 20 px tall. A 20 px box is about the
               cap height of 28 px type, so anything smaller is under 28 px.
  label        no number on the picture that this beat does not say
  compliance   no profit, income or guarantee claim, no Market Pros, no names
  sentence     the picture does not just print the spoken sentence

Writes v4/qa/illustrations.json. Pictures are not changed.
"""
from __future__ import annotations

import csv
import importlib.util
import io
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
VIS = ROOT / "course/visuals-25nov"
OUT = Path(__file__).resolve().parent / "qa"

spec = importlib.util.spec_from_file_location("plan_beats", VIS / "plan_beats.py")
plan_beats = importlib.util.module_from_spec(spec)
spec.loader.exec_module(plan_beats)

BANNED = re.compile(
    r"profit|income|earn|passive|guaranteed returns?|consistent returns?|proven|"
    r"market\s*pros|stewart|kyle|crown|\bABN\b|\bAFSL\b|10x|moon",
    re.I,
)
LEAKED = re.compile(r"cyan|white mark|never red|no slogan|slogan chip|stamp it|prompt|\bbeat\b", re.I)
NEGATED = re.compile(r"(not|no)\s+(a\s+)?guarantee", re.I)
NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
MIN_BOX = 20
MIN_INK = 0.08


def manifest_beats(number: str) -> list[dict]:
    """Beat rows from visuals-25nov/BP-NN/MANIFEST.md (written by plan_beats.py)."""
    rows = []
    for line in (VIS / f"BP-{number}" / "MANIFEST.md").read_text(encoding="utf-8").splitlines():
        if not re.match(r"\|\s*\d+\s*\|", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 9:
            continue
        rows.append({
            "n": int(cells[0]), "start": float(cells[1]), "seconds": float(cells[2]),
            "sentence": cells[3], "visual": cells[4], "window": cells[5],
            "chatgpt": cells[6], "source": cells[7],
        })
    return rows


def numbers(text: str) -> set[str]:
    return {n.replace(",", "").rstrip(".") for n in NUM.findall(text)}


def ocr(path: Path) -> list[dict]:
    """OCR at 2x so small labels are found too. Heights are reported at 1x."""
    from PIL import Image
    big = Path("/tmp") / f"qa2x-{path.parent.parent.name}-{path.stem}.png"
    im = Image.open(path).convert("L")
    im.resize((im.width * 2, im.height * 2), Image.Resampling.LANCZOS).save(big)
    tsv = subprocess.run(
        ["tesseract", str(big), "-", "--psm", "6", "tsv"],
        capture_output=True, text=True, check=False,
    ).stdout
    big.unlink(missing_ok=True)
    rows = []
    for row in csv.DictReader(io.StringIO(tsv), delimiter="\t", quoting=csv.QUOTE_NONE):
        text = (row.get("text") or "").strip()
        try:
            conf = float(row.get("conf") or -1)
        except ValueError:
            conf = -1
        if text and conf >= 45 and re.search(r"[A-Za-z0-9]{2,}", text):
            rows.append({"t": text, "h": int(row["height"]) / 2, "conf": conf})
    return rows


def ink_fraction(path: Path) -> float:
    """Share of pixels that are not the empty navy field. Placeholders sit under 3%."""
    import numpy as np
    from PIL import Image

    arr = np.asarray(Image.open(path).convert("RGB"))
    return float((arr.max(axis=2) > 48).mean())


def check(number: str, beat: dict) -> dict:
    path = VIS / f"BP-{number}" / "stills" / f"{beat['n']:03d}.png"
    ink = ink_fraction(path)
    words = ocr(path)
    text = " ".join(w["t"] for w in words)
    small = [w["t"] for w in words if w["h"] < MIN_BOX and len(w["t"]) > 2 and w["conf"] >= 60]
    said = numbers(beat["sentence"])
    shown = {n for n in numbers(text) if len(n.replace(".", "")) >= 1}
    extra = sorted(n for n in shown if n not in said)
    claims = [m.group(0) for m in BANNED.finditer(text)]
    if NEGATED.search(text):
        claims = [c for c in claims if "guarantee" not in c.lower()]
    spoken = [w.lower().strip(".,;:") for w in beat["sentence"].split()]
    printed = sum(1 for w in spoken if w and w in text.lower())
    sentence_ratio = printed / max(1, len(spoken))
    problems = []
    if small:
        problems.append(f"text under 28 px: {len(small)} words")
    if extra:
        problems.append("numbers the beat does not say: " + ", ".join(extra[:6]))
    leaked = [m.group(0) for m in LEAKED.finditer(text)]
    if leaked:
        problems.append("prompt wording printed in the picture: " + ", ".join(sorted(set(leaked))))
    if claims:
        problems.append("compliance: " + ", ".join(sorted(set(claims))))
    if sentence_ratio > 0.8 and len(spoken) > 6:
        problems.append("prints the spoken sentence")
    if ink < MIN_INK:
        problems.append(f"empty placeholder, ink {ink:.1%}")
    return {
        "lesson": f"BP-{number}", "beat": beat["n"], "file": str(path.relative_to(ROOT)),
        "sentence": beat["sentence"], "ocr": text[:400], "small_words": small[:12],
        "extra_numbers": extra, "claims": claims, "sentence_ratio": round(sentence_ratio, 2),
        "ink": round(ink, 3),
        "auto_pass": not problems, "problems": problems,
    }


def main() -> None:
    numbers_arg = sys.argv[1:] or [f"{n:02d}" for n in range(4, 12)]
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = []
    for number in numbers_arg:
        for beat in manifest_beats(number):
            if beat.get("chatgpt") == "yes":
                jobs.append((number, beat))
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda job: check(*job), jobs))
    (OUT / "illustrations.json").write_text(json.dumps(results, indent=1))
    by = {}
    for r in results:
        by.setdefault(r["lesson"], [0, 0])
        by[r["lesson"]][0] += 1
        by[r["lesson"]][1] += r["auto_pass"]
    for lesson, (total, ok) in sorted(by.items()):
        print(f"{lesson}: {ok}/{total} pass the machine checks")


if __name__ == "__main__":
    main()
