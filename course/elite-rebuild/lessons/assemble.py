#!/usr/bin/env python3
"""Assemble el-13, el-14, and el-15 and refuse a lesson that fails the schema."""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import schema  # noqa: E402

from lesson_copy import LESSONS  # noqa: E402

VOICE = {"engine": "piper", "voice": "lessac", "mood": "calm-teacher", "wpm": 148}
DISCLAIMER = "Educational content only, not financial advice."


def main() -> int:
    failed = False
    for lesson in LESSONS:
        lesson["series"] = "Grid Bot Elite"
        lesson["voice"] = VOICE
        lesson["disclaimer"] = DISCLAIMER
        words = schema.spoken_words(lesson)
        problems = schema.validate_lesson(lesson, full=True)
        dest = HERE / f"{lesson['id']}.json"
        dest.write_text(json.dumps(lesson, indent=2) + "\n", encoding="utf-8")
        print(f"{lesson['id']} {words} words -> {dest.name}")
        if problems:
            failed = True
            for problem in problems:
                print(" ", problem)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
