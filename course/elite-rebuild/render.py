#!/usr/bin/env python3
"""Render an Elite lesson from Piper audio and a code-drawn picture.

Adapted from course/blueprint-rebuild/v4/render.py. The Blueprint cyan palette
and the Kokoro af_heart voice check are not used. Pictures are drawn in
course/elite-rebuild/style.py: navy #050A12, teal #14E0C8, white, muted.

  python3 course/elite-rebuild/render.py el-01
  python3 course/elite-rebuild/render.py el-01 --out /home/claude/out/el-01

The master is /home/claude/out/el-NN/<id>.mp4 unless --out DIR is set.
A moving teal playhead keeps the frame from freezing under the 8 second hold.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "skills/video-production"))

import style as S  # noqa: E402
from lib.ffmpeg_util import ebur128, loudnorm_wav, probe  # noqa: E402
from voice_lesson import default_out, lesson_id, refuse_repo  # noqa: E402

FPS = 30
# Content stops before the right-hand motion gutter so the playhead never covers type.
CARD = (96, 150, 1560, 790)
CHART_BOX = (128, 230, 1520, 600)


def _draw_chips(draw, log, chips: list[str], origin: tuple[int, int]) -> None:
    x, y = origin
    for chip in chips:
        label = str(chip).upper()
        width = S.chip(draw, log, label, (x, y))
        x += width + 16


def _visual(section: dict) -> dict:
    visual = dict(section.get("visual") or {})
    kind = section.get("kind")
    if "type" not in visual:
        if kind == "worked_example":
            visual["type"] = "chart"
        elif kind == "pitfalls":
            visual["type"] = "columns"
        elif kind in {"how_to", "walkthrough"}:
            visual["type"] = "steps"
        elif kind in {"mini_recap"} or section.get("role") in {"learning_goals", "recap_checklist"}:
            visual["type"] = "checklist"
        else:
            visual["type"] = "title"
    return visual


def plate(lesson: dict, section: dict, caption: str) -> Image.Image:
    log = S.Log()
    image = S.background().copy()
    draw = ImageDraw.Draw(image)
    S.one_line(draw, log, "GRID BOT", (S.MX, 56), 36, "bold", S.WHITE)
    S.one_line(draw, log, "ELITE", (360, 56), 36, "bold", S.TEAL)
    tag = str(section.get("title") or lesson.get("title") or "Elite lesson")
    S.headline(draw, log, tag, (980, 56), 36, 560)
    visual = _visual(section)
    kind = visual.get("type")
    title = str(visual.get("title") or section.get("title") or "")
    if kind == "chart":
        points = [float(value) for value in (visual.get("points") or [100, 98, 103, 97, 104, 99, 102])]
        S.chart(draw, log, CHART_BOX, points, title)
    elif kind == "steps":
        lines = [str(item) for item in (visual.get("steps") or [title])]
        S.steps(draw, log, CARD, lines, title)
    elif kind == "checklist":
        lines = [str(item) for item in (visual.get("items") or section.get("items") or section.get("goals") or [title])]
        S.checklist(draw, log, CARD, lines, title)
    elif kind == "columns":
        S.columns(
            draw, log, CARD,
            str(visual.get("left_title") or "Check First"),
            [str(item) for item in (visual.get("left") or ["A written range"])],
            str(visual.get("right_title") or "Common Miss"),
            [str(item) for item in (visual.get("right") or ["No written range"])],
        )
    else:
        S.title_block(
            draw, log,
            str(visual.get("kicker") or str(section.get("role") or "ELITE").replace("_", " ").upper()),
            title or str(lesson.get("title") or "Elite Lesson"),
            str(visual.get("subtitle") or ""),
        )
    chips = [str(item) for item in (visual.get("chips") or [])]
    exchange = section.get("exchange")
    if exchange and str(exchange).upper() not in chips:
        chips.append(str(exchange).upper())
    if chips and kind != "title":
        _draw_chips(draw, log, chips, (560, 48))
    S.footer(draw, log)
    S.caption(draw, log, caption)
    return image


def paint_motion(frame: np.ndarray, t: float) -> None:
    """Teal and white bars travel the right gutter so an 8 second hold cannot freeze.

    The gutter is empty of type. Both colours are in the Elite palette.
    """
    travel = 300
    y0 = 180 + int((t * 460) % travel)
    y1 = min(y0 + 220, 760)
    frame[y0:y1, 1672:1768] = S.TEAL
    y2 = 180 + int((t * 320 + 140) % travel)
    y3 = min(y2 + 140, 760)
    frame[y2:y3, 1588:1656] = S.WHITE


def _section_at(sections: list[dict], t: float) -> dict:
    for section in sections:
        if section["s"] <= t < section["e"]:
            return section
    return sections[-1]


def encode(lesson: dict, cues: list[dict], audio: Path, dest: Path, seconds: float) -> None:
    by_id = {section.get("id"): section for section in lesson.get("sections") or []}
    frames = int(round(seconds * FPS))
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{S.W}x{S.H}", "-r", str(FPS), "-i", "-",
        "-i", str(audio),
        "-map", "0:v", "-map", "1:a",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high",
        "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest", "-movflags", "+faststart",
        str(dest),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    cue_index = 0
    shown = -1
    base = None
    image = None
    # paint_motion only writes the right gutter. Restore that strip instead of
    # copying a full 1080p frame on every tick. The pixels match a full copy.
    gutter = slice(1580, 1780)
    for index in range(frames):
        t = index / FPS
        while cue_index + 1 < len(cues) and t >= cues[cue_index + 1]["s"]:
            cue_index += 1
        if cue_index != shown:
            section = by_id.get(cues[cue_index].get("section")) or next(iter(by_id.values()))
            base = np.asarray(plate(lesson, section, cues[cue_index]["text"]).convert("RGB"))
            image = base.copy()
            shown = cue_index
        else:
            image[:, gutter] = base[:, gutter]
        assert image is not None and base is not None
        paint_motion(image, t)
        proc.stdin.write(image.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("ffmpeg failed")


def master_audio(voice: Path, dest: Path) -> float:
    """Loudness-master to -14 LUFS. A short take can miss the target, so a capped makeup gain follows.

    The makeup cannot push true peak above -1.5 dBTP, which leaves room for the AAC encode under the -1 dBTP gate.
    """
    staged = dest.with_suffix(".loud.wav")
    loudnorm_wav(voice, staged, integrated=-14.0, true_peak=-1.5)
    measured = ebur128(staged)
    gain = -14.0 - float(measured["integrated_lufs"])
    peak = measured.get("true_peak_dbfs")
    if peak is not None:
        gain = min(gain, -1.5 - float(peak))
    gain = max(-3.0, min(3.0, gain))
    limit = 10 ** (-1.5 / 20.0)
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(staged),
            "-af", f"volume={gain:.3f}dB,alimiter=limit={limit:.5f}:level=disabled",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(dest),
        ],
        check=True,
    )
    staged.unlink(missing_ok=True)
    return float(probe(dest)["format"]["duration"])


def render_lesson(lesson: dict, out: Path) -> Path:
    refuse_repo(out)
    timing = json.loads((out / "timing.json").read_text(encoding="utf-8"))
    cues = timing.get("cues") or []
    if not cues:
        raise SystemExit(f"no cues in {out / 'timing.json'}")
    if not lesson.get("sections"):
        raise SystemExit("lesson has no sections")
    voice = out / "voice.wav"
    mastered = out / "master.wav"
    seconds = master_audio(voice, mastered)
    ident = lesson.get("id") or "elite"
    dest = out / f"{ident}.mp4"
    encode(lesson, cues, mastered, dest, seconds)
    print(f"wrote {dest}", flush=True)
    return dest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render an Elite lesson master")
    parser.add_argument("lesson_id")
    parser.add_argument("--lesson", type=Path, help="lesson JSON (default lessons/<id>.json or the copy in --out)")
    parser.add_argument("--out", type=Path, help="directory with voice.wav (default /home/claude/out/el-NN)")
    args = parser.parse_args(argv)
    ident = lesson_id(args.lesson_id)
    out = args.out or default_out(ident)
    if args.lesson:
        lesson = json.loads(args.lesson.read_text(encoding="utf-8"))
    elif (out / "lesson.json").is_file():
        lesson = json.loads((out / "lesson.json").read_text(encoding="utf-8"))
    else:
        path = HERE / "lessons" / f"{ident}.json"
        lesson = json.loads(path.read_text(encoding="utf-8"))
    render_lesson(lesson, out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
