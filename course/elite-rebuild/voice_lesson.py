#!/usr/bin/env python3
"""Speak an Elite lesson with Piper lessac only.

Adapted from course/blueprint-rebuild/v4/voice_lessons.py. That Blueprint
script requires Kokoro af_heart at speed 1.0. This script does not. Elite
uses Piper lessac, calm-teacher, about 148 words per minute. noise_scale and
noise_w_scale are 0 so the same sentence renders the same samples.

  python3 course/elite-rebuild/voice_lesson.py el-01
  python3 course/elite-rebuild/voice_lesson.py el-01 --out /home/claude/out/el-01

Audio is written outside the repo. It is never committed.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[2]
VOICE = ROOT / "skills/video-production/natural-voice"
sys.path.insert(0, str(VOICE))

from voice.align import phoneme_fallback  # noqa: E402
from voice.moods import PIPER_BASE_WPM, mood, piper_length_scale  # noqa: E402
from voice.piper_engine import PiperEngine  # noqa: E402

ENGINE = "piper"
VOICE_NAME = "lessac"
MOOD_NAME = "calm-teacher"
LEAD_IN = 0.45
SENTENCE_GAP = 0.28
SECTION_GAP = 0.45
TAIL = 0.40

DISCLAIMER = "Educational content only, not financial advice."


def lesson_id(raw: str) -> str:
    text = raw.strip().lower()
    if text.isdigit():
        text = f"el-{int(text):02d}"
    if not re.fullmatch(r"el-\d{2,}", text):
        raise SystemExit(f"lesson id must look like el-01, not {raw}")
    return text


def default_out(raw_id: str) -> Path:
    return Path("/home/claude/out") / lesson_id(raw_id)


def refuse_repo(path: Path) -> None:
    resolved = path.resolve()
    if ROOT in resolved.parents or resolved == ROOT:
        raise SystemExit(f"refusing to write media inside the repo: {resolved}")


def sentences(paragraph: str) -> list[str]:
    parts = re.split(r'(?:(?<=[.?!])|(?<=[.?!]["”]))\s+(?=[A-Z0-9"“])', paragraph.strip())
    return [part.strip() for part in parts if part.strip()]


class Lessac:
    """Piper lessac with the noise terms pinned at zero."""

    def __init__(self) -> None:
        from piper.config import SynthesisConfig

        preset = mood(MOOD_NAME)
        if preset["piper_voice"] != VOICE_NAME:
            raise SystemExit("calm-teacher must use Piper lessac")
        if preset["wpm"] != 148:
            raise SystemExit("calm-teacher must be 148 words per minute")
        # The linear map (base 222 / 148 = 1.5) is not a pure time stretch on the
        # lessac medium checkpoint. On a full Elite script, length_scale 1.72
        # spoke at about 141 words a minute and pushed a 3,550-word lesson past
        # 26 minutes. length_scale 1.60 lands that same script inside 24–26 minutes
        # while staying slower than the linear map, which still runs fast.
        linear = piper_length_scale(MOOD_NAME)
        if abs(linear - (PIPER_BASE_WPM / preset["wpm"])) > 1e-6:
            raise SystemExit("calm-teacher linear map drifted")
        self.length_scale = 1.60
        if self.length_scale <= linear:
            raise SystemExit("measured calm-teacher scale must be slower than the linear map")
        self.engine = PiperEngine(voice=VOICE_NAME)
        self.config = SynthesisConfig(
            length_scale=self.length_scale,
            noise_scale=0.0,
            noise_w_scale=0.0,
            normalize_audio=True,
            sentence_silence=0.0,
        )

    def say(self, text: str) -> tuple[np.ndarray, int]:
        parts = []
        rate = None
        for chunk in self.engine.voice.synthesize(text, syn_config=self.config):
            parts.append(np.asarray(chunk.audio_float_array, dtype=np.float32))
            rate = chunk.sample_rate
        if not parts or rate is None:
            raise RuntimeError("Piper returned no audio")
        return np.concatenate(parts), int(rate)


def _stamp(seconds: float) -> str:
    ms = max(0, int(round(seconds * 1000)))
    hours, ms = divmod(ms, 3_600_000)
    minutes, ms = divmod(ms, 60_000)
    secs, ms = divmod(ms, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}.{ms:03d}"


def write_vtt(path: Path, cues: list[dict]) -> None:
    lines = ["WEBVTT", ""]
    for cue in cues:
        lines.append(f"{_stamp(cue['s'])} --> {_stamp(cue['e'])}")
        lines.extend(cue.get("lines") or [cue["text"]])
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def _pack_lines(words: list[dict], max_chars: int) -> list[list[dict]]:
    lines: list[list[dict]] = []
    current: list[dict] = []
    for word in words:
        trial = current + [word]
        text = " ".join(item["w"] for item in trial)
        if current and len(text) > max_chars:
            lines.append(current)
            current = [word]
        else:
            current = trial
    if current:
        lines.append(current)
    return lines


def _sentences_of(words: list[dict]) -> list[list[dict]]:
    sentences: list[list[dict]] = []
    current: list[dict] = []
    for word in words:
        current.append(word)
        if word["w"][:1].isalnum() and word["w"].endswith((".", "?", "!")):
            sentences.append(current)
            current = []
    if current:
        sentences.append(current)
    return sentences


def cue_groups(words: list[dict], max_chars: int = 42, max_lines: int = 2) -> list[dict]:
    """One cue per sentence when it fits on two lines of 42 characters.

    The disclaimer sentence stays intact, so the gate reads
    "Educational content only, not financial advice."
    """
    chunks: list[list[list[dict]]] = []
    for sentence in _sentences_of(words):
        packed = _pack_lines(sentence, max_chars)
        for start in range(0, len(packed), max_lines):
            chunks.append(packed[start:start + max_lines])
    cues = []
    for index, chunk in enumerate(chunks):
        flat = [word for line in chunk for word in line]
        text_lines = [" ".join(word["w"] for word in line) for line in chunk]
        text = " ".join(text_lines)
        start = flat[0]["s"]
        end = flat[-1]["e"]
        need = max(0.4, len(text) / 17.0)
        if end - start < need:
            end = start + need
        if index + 1 < len(chunks):
            following = chunks[index + 1][0][0]["s"]
            end = min(end, max(following, start + 0.2))
        end = max(end, start + 0.2)
        cues.append({
            "s": round(start, 3),
            "e": round(end, 3),
            "text": text,
            "lines": text_lines,
            "section": flat[0]["section"],
        })
    return cues


def speak_lesson(lesson: dict, out: Path, speaker: Lessac | None = None) -> dict:
    refuse_repo(out)
    out.mkdir(parents=True, exist_ok=True)
    voice = lesson.get("voice") or {}
    if voice.get("engine") not in (None, ENGINE) or voice.get("voice") not in (None, VOICE_NAME):
        raise SystemExit("Elite voice is Piper lessac only")
    if voice.get("mood") not in (None, MOOD_NAME):
        raise SystemExit("Elite mood is calm-teacher only")
    speaker = speaker or Lessac()
    sections = lesson.get("sections") or []
    if not sections:
        raise SystemExit("lesson has no sections")
    pieces: list[np.ndarray] = []
    rate_hz = None
    clock = LEAD_IN
    words: list[dict] = []
    sentence_rows: list[dict] = []
    section_rows: list[dict] = []
    for section in sections:
        narration = str(section.get("narration") or "").strip()
        if not narration:
            raise SystemExit(f"{section.get('id')}: narration is empty")
        section_start = clock
        lines = sentences(narration)
        for index, line in enumerate(lines):
            audio, rate = speaker.say(line)
            if rate_hz is None:
                rate_hz = rate
                pieces.append(np.zeros(int(LEAD_IN * rate_hz), dtype=np.float32))
            if rate != rate_hz:
                raise SystemExit(f"sample rate changed from {rate_hz} to {rate}")
            duration = len(audio) / rate_hz
            for word in phoneme_fallback(line.split(), duration, clock):
                words.append({
                    "w": word.text,
                    "s": round(word.start, 3),
                    "e": round(word.end, 3),
                    "section": section.get("id"),
                })
            sentence_rows.append({
                "text": line,
                "s": round(clock, 3),
                "e": round(clock + duration, 3),
                "section": section.get("id"),
            })
            pieces.append(audio)
            clock += duration
            gap = TAIL if section is sections[-1] and index == len(lines) - 1 else (
                SECTION_GAP if index == len(lines) - 1 else SENTENCE_GAP
            )
            pieces.append(np.zeros(int(gap * rate_hz), dtype=np.float32))
            clock += gap
        section_rows.append({
            "id": section.get("id"),
            "role": section.get("role"),
            "s": round(section_start, 3),
            "e": round(clock, 3),
        })
    if rate_hz is None:
        raise SystemExit("nothing was spoken")
    audio = np.concatenate(pieces)
    sf.write(str(out / "voice.wav"), audio, rate_hz)
    spoken = " ".join(str(section.get("narration") or "") for section in sections)
    joined = " ".join(item["w"] for item in words)
    if joined.split() != spoken.split():
        raise SystemExit("timed words do not match the narration")
    cues = cue_groups(words)
    write_vtt(out / "captions.vtt", cues)
    (out / "transcript.txt").write_text(spoken.strip() + "\n", encoding="utf-8")
    payload = {
        "lesson": lesson.get("id"),
        "title": lesson.get("title"),
        "voice": "piper lessac",
        "mood": MOOD_NAME,
        "engine": ENGINE,
        "length_scale": speaker.length_scale,
        "noise_scale": 0.0,
        "noise_w_scale": 0.0,
        "sample_rate": rate_hz,
        "duration": round(len(audio) / rate_hz, 3),
        "word_count": len(spoken.split()),
        "disclaimer": lesson.get("disclaimer") or DISCLAIMER,
        "words": words,
        "sentences": sentence_rows,
        "sections": section_rows,
        "cues": cues,
    }
    (out / "timing.json").write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
    (out / "lesson.json").write_text(json.dumps(lesson, indent=2) + "\n", encoding="utf-8")
    print(
        f"{lesson.get('id')} voice {payload['duration']:.1f}s "
        f"{payload['word_count']} words piper lessac length_scale {speaker.length_scale:.3f}",
        flush=True,
    )
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Speak an Elite lesson with Piper lessac")
    parser.add_argument("lesson_id")
    parser.add_argument("--lesson", type=Path, help="lesson JSON (default lessons/<id>.json)")
    parser.add_argument("--out", type=Path, help="output directory (default /home/claude/out/el-NN)")
    args = parser.parse_args(argv)
    ident = lesson_id(args.lesson_id)
    lesson_path = args.lesson or (Path(__file__).resolve().parent / "lessons" / f"{ident}.json")
    lesson = json.loads(lesson_path.read_text(encoding="utf-8"))
    if lesson.get("id") and lesson_id(str(lesson["id"])) != ident:
        raise SystemExit(f"{lesson_path} is {lesson.get('id')}, not {ident}")
    out = args.out or default_out(ident)
    speak_lesson(lesson, out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
