"""Collect qa/BP-NN_GATES.json into qa/REPORT.md. No media is read or written."""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXES = {
    "format": "Encoder set to 1920x1080, 30 fps, H.264 High (CRF 18), AAC 320 kbps 48 kHz stereo.",
    "loudness": "Two-pass loudnorm to -14 LUFS with a -1.5 dBTP ceiling, then a limiter (was -16 LUFS on BP-01 to BP-03).",
    "silence": "Original pad bed about 17 dB under the voice fills every pause; no bare silence.",
    "holds": "Beats packed from the real voice timings to 7.4 s or less; a long sentence is split across pictures; "
             "disclaimer beats mark the line being read so freezedetect sees each change.",
    "text": "Every line goes through one text function that refuses anything under 28 px; illustrations are used "
            "only if they passed OCR (2x) and a visual review.",
    "layout": "Every line is measured into its box and the frame margins; the old open that printed the title twice "
              "is gone (title card only); the disclaimer card does not repeat the footer; no card overflows.",
    "script": "Narration is the signed BP-NN-APPROVED.md spoken script, checked word for word after voicing.",
    "compliance": "Screen text checked for names, Market Pros, and profit, income or guarantee claims.",
}


def main() -> None:
    rows = []
    for path in sorted(HERE.glob("qa/BP-*_GATES.json")):
        rows.append(json.loads(path.read_text()))
    lines = [
        "# BP-04 to BP-11 v4 render report",
        "",
        "Renderer: `course/blueprint-rebuild/v4` (voice_lessons.py, render.py, gates.py). Voice: Kokoro af_heart, speed 1.0. "
        "Media lives outside git (`/home/claude/out/bp-NN/`).",
        "",
        "| Lesson | Length | Overall | Format | Loudness | Holds | Text | Layout | Script | Compliance | Silence |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        g = r["gates"]
        mm, ss = divmod(round(r["duration_s"]), 60)
        cell = lambda k: "pass" if g[k]["pass"] else "**FAIL**"
        lines.append(
            f"| {r['lesson']} | {mm}:{ss:02d} | {r['overall']} | {cell('format')} | {cell('loudness')} "
            f"({g['loudness']['integrated']} LUFS, {g['loudness']['true_peak']} dBTP) | {cell('holds')} "
            f"(max {g['holds']['longest_hold_s']} s) | {cell('text')} (min {g['text']['min_px']} px) | {cell('layout')} "
            f"| {cell('script')} ({g['script']['words']} words) | {cell('compliance')} | {cell('silence')} |"
        )
    lines += ["", "## Area scores (BP-01 review rubric)", "",
              "| Lesson | Layout | Typography | Pacing | Frozen | Clutter | Overflow | Audio | Music | Picture share |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        a = r["areas"]
        lines.append(f"| {r['lesson']} | {a['layout']} | {a['typography']} | {a['pacing']} | {a['frozen_frames']} | "
                     f"{a['clutter']} | {a['text_overflow']} | {a['audio']} | {a['music']} | {r.get('picture_share')} |")
    lines += ["", "Picture share counts hero cards, charts and illustrations fully and a generic diagram card as half. "
              "Pacing 9 needs 0.85, 8 needs 0.60, 7 needs 0.45.", "", "## What changed to pass each gate", ""]
    for k, v in FIXES.items():
        lines.append(f"- **{k}**: {v}")
    lines += ["", "## Beat mix", ""]
    for r in rows:
        lines.append(f"- {r['lesson']}: {r['beat_kinds']}")
    (HERE / "qa" / "REPORT.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:16]))


if __name__ == "__main__":
    main()
