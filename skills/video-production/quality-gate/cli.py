#!/usr/bin/env python3
"""Pass/fail a master against its format profile.

  python3 cli.py check master.mp4 --format short --captions master.vtt --out report-dir
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VP = HERE.parent
if str(VP) not in sys.path:
    sys.path.insert(0, str(VP))
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from gate.evaluate import evaluate  # noqa: E402
from gate.profiles import PROFILES, get_profile  # noqa: E402
from gate.report import write_reports  # noqa: E402


def refuse_course(path: Path) -> None:
    if "course" in path.resolve().parts:
        raise SystemExit(f"refusing to write into course/: {path}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Pass/fail gate for a finished master",
        epilog=(
            "elite-25 is a 24–26 minute Elite lesson (1440–1560 seconds). "
            "It allows the exchange names Bybit and Pionex and still blocks every other exchange. "
            "Its palette check is Elite teal #14E0C8 on navy #050A12, with white #FFFFFF and muted #A0C4BE. "
            "Loudness stays −14 LUFS and −1 dBTP."
        ),
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    check = sub.add_parser("check", help="write report.json and report.md")
    check.add_argument("master", type=Path)
    check.add_argument("--format", required=True, help=", ".join(sorted(PROFILES)))
    check.add_argument("--captions", type=Path)
    check.add_argument("--transcript", type=Path)
    check.add_argument("--lesson", type=Path, help="lesson.yaml or script used for figure checks")
    check.add_argument("--out", type=Path, required=True)
    check.add_argument("--max-hold", type=float, default=None)

    sub.add_parser("formats", help="list format profiles")

    args = parser.parse_args(argv)
    if args.cmd == "formats":
        for profile in PROFILES.values():
            extra = ""
            if profile.allowed_brands:
                extra += "  allows " + ", ".join(profile.allowed_brands)
            if profile.palette:
                extra += "  palette " + profile.palette
            print(
                f"{profile.name:14} {profile.label:18} "
                f"{profile.min_seconds:7.0f}s–"
                f"{'none' if profile.max_seconds is None else f'{profile.max_seconds:7.0f}s'}  "
                f"{profile.width}x{profile.height}  hold {profile.max_hold_seconds:.0f}s"
                f"{extra}"
            )
        return 0

    refuse_course(args.out)
    overrides = {}
    if args.max_hold is not None:
        overrides["max_hold_seconds"] = args.max_hold
    try:
        profile = get_profile(args.format, **overrides)
    except KeyError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    payload = evaluate(
        args.master,
        profile,
        captions=args.captions,
        transcript=args.transcript,
        lesson=args.lesson,
    )
    json_path, md_path = write_reports(payload, args.out)
    print(f"{payload['result'].upper()} {json_path}")
    print(md_path)
    return 0 if payload["result"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
