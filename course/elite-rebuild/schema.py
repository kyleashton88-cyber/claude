#!/usr/bin/env python3
"""Validate a Grid Bot Elite 25-minute lesson against the shared schema.

  python3 course/elite-rebuild/schema.py course/elite-rebuild/lessons/el-01.json --full
  python3 course/elite-rebuild/schema.py --scaffold el-01

`--full` also requires 3,500–3,700 spoken words (about 24–26 minutes at 148 wpm).
Structure-only mode checks the section order, the required chapter kinds, the
Bybit and Pionex walkthroughs, the EXAMPLE mark, and the disclaimer.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "template.lesson.json"
SCHEMA_PATH = HERE / "lesson.schema.json"
DISCLAIMER = "Educational content only, not financial advice."
ROLES = (
    "cold_open",
    "branded_intro",
    "learning_goals",
    "chapter",
    "recap_checklist",
    "outro",
)
CHAPTER_KINDS = ("how_to", "worked_example", "walkthrough", "pitfalls", "mini_recap")
BANNED = re.compile(
    r"win[ -]?rate|\bincome\b|\bprofits?\b|guaranteed return|make money",
    re.I,
)


def load(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def spoken_text(lesson: dict) -> str:
    return "\n".join(str(section.get("narration") or "") for section in lesson.get("sections") or [])


def spoken_words(lesson: dict) -> int:
    return len(spoken_text(lesson).split())


def _need(errors: list[str], ok: bool, message: str) -> None:
    if not ok:
        errors.append(message)


def validate_lesson(lesson: dict, *, full: bool = False) -> list[str]:
    """Return a list of problems. An empty list is a pass."""
    errors: list[str] = []
    if not isinstance(lesson, dict):
        return ["lesson must be a JSON object"]
    lesson_id = str(lesson.get("id") or "")
    _need(errors, bool(re.fullmatch(r"el-\d{2,}", lesson_id)), f"id must look like el-01, not {lesson_id!r}")
    title = str(lesson.get("title") or "")
    _need(errors, len(title.split()) >= 2, "title needs at least two words so the second word can be teal")
    _need(errors, lesson.get("series") == "Grid Bot Elite", "series must be 'Grid Bot Elite'")
    voice = lesson.get("voice") or {}
    _need(errors, voice.get("engine") == "piper", "voice.engine must be piper")
    _need(errors, voice.get("voice") == "lessac", "voice.voice must be lessac")
    _need(errors, voice.get("mood") == "calm-teacher", "voice.mood must be calm-teacher")
    _need(errors, voice.get("wpm") == 148, "voice.wpm must be 148")
    _need(errors, lesson.get("disclaimer") == DISCLAIMER, f"disclaimer must be exactly {DISCLAIMER!r}")

    sections = lesson.get("sections")
    if not isinstance(sections, list):
        return errors + ["sections must be a list"]
    roles = [section.get("role") for section in sections]
    expected_head = ["cold_open", "branded_intro", "learning_goals"]
    _need(errors, roles[:3] == expected_head, "sections must start cold_open, branded_intro, learning_goals")
    _need(errors, roles[-2:] == ["recap_checklist", "outro"], "sections must end recap_checklist, outro")
    chapters = [section for section in sections if section.get("role") == "chapter"]
    _need(errors, 5 <= len(chapters) <= 6, f"need 5 or 6 chapters, found {len(chapters)}")
    if roles[3:-2] != ["chapter"] * len(chapters):
        errors.append("chapters must sit together between the learning goals and the recap")

    for section in sections:
        role = section.get("role")
        _need(errors, role in ROLES, f"unknown role {role!r}")
        narration = str(section.get("narration") or "").strip()
        _need(errors, bool(narration), f"{section.get('id')}: narration is empty")
        _need(errors, len(str(section.get("title") or "").split()) >= 2, f"{section.get('id')}: title needs two words")
        if BANNED.search(narration):
            errors.append(f"{section.get('id')}: narration has a profit, income, or win-rate claim")
        if role == "learning_goals":
            goals = section.get("goals") or []
            _need(errors, isinstance(goals, list) and 3 <= len(goals) <= 5, "learning_goals needs 3 to 5 goals")
        if role == "recap_checklist":
            items = section.get("items") or []
            _need(errors, isinstance(items, list) and 4 <= len(items) <= 8, "recap_checklist needs 4 to 8 items")
        if role == "chapter":
            kind = section.get("kind")
            _need(errors, kind in CHAPTER_KINDS, f"{section.get('id')}: kind must be one of {', '.join(CHAPTER_KINDS)}")
            if kind == "walkthrough":
                exchange = str(section.get("exchange") or "").lower()
                _need(errors, exchange in {"bybit", "pionex"}, f"{section.get('id')}: walkthrough exchange must be Bybit or Pionex")
            if kind == "worked_example":
                blob = narration + " " + json.dumps(section.get("visual") or {})
                _need(errors, "EXAMPLE" in blob.upper(), f"{section.get('id')}: worked example must be marked EXAMPLE")

    kinds = {section.get("kind") for section in chapters}
    for kind in CHAPTER_KINDS:
        _need(errors, kind in kinds, f"missing chapter kind {kind}")
    exchanges = {str(section.get("exchange") or "").lower() for section in chapters if section.get("kind") == "walkthrough"}
    _need(errors, "bybit" in exchanges, "a walkthrough chapter must name Bybit")
    _need(errors, "pionex" in exchanges, "a walkthrough chapter must name Pionex")

    outros = [section for section in sections if section.get("role") == "outro"]
    if outros and DISCLAIMER not in str(outros[-1].get("narration") or ""):
        errors.append("outro narration must include the disclaimer sentence")

    if full:
        count = spoken_words(lesson)
        if not 3500 <= count <= 3700:
            errors.append(
                f"spoken words {count} outside 3500–3700 "
                f"(about {count / 148:.1f} minutes at 148 wpm before pauses)"
            )
    return errors


def scaffold(lesson_id: str, dest: Path) -> None:
    lesson = load(TEMPLATE)
    lesson["id"] = lesson_id
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(lesson, indent=2) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate or scaffold an Elite 25-minute lesson")
    parser.add_argument("lesson", nargs="?", type=Path, help="lesson JSON")
    parser.add_argument("--full", action="store_true", help="also require 3500–3700 spoken words")
    parser.add_argument("--scaffold", metavar="EL-NN", help="write lessons/el-NN.json from the template")
    args = parser.parse_args(argv)
    if args.scaffold:
        lesson_id = args.scaffold.strip().lower()
        if not re.fullmatch(r"el-\d{2,}", lesson_id):
            print(f"scaffold id must look like el-01, not {lesson_id}", file=sys.stderr)
            return 2
        dest = HERE / "lessons" / f"{lesson_id}.json"
        if dest.exists():
            print(f"refusing to overwrite {dest}", file=sys.stderr)
            return 2
        scaffold(lesson_id, dest)
        print(f"wrote {dest}")
        print("Fill the narration to 3500–3700 words, then run schema.py --full.")
        return 0
    if args.lesson is None:
        parser.error("a lesson path is required unless --scaffold is set")
    lesson = load(args.lesson)
    problems = validate_lesson(lesson, full=args.full)
    count = spoken_words(lesson)
    if problems:
        print(f"FAIL {args.lesson} ({count} spoken words)")
        for item in problems:
            print(f"  - {item}")
        return 1
    mode = "full" if args.full else "structure"
    print(f"PASS {args.lesson} ({mode}, {count} spoken words, about {count / 148:.1f} min at 148 wpm)")
    if SCHEMA_PATH.is_file():
        print(f"schema {SCHEMA_PATH.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
