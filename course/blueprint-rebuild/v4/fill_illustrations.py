"""Replace empty BP-05 to BP-11 illustration slots with engine plates.

The illustration engine (Stewart approved for BP-03 to BP-11) draws each
ChatGPT-marked beat as one diagram: a short headline, two or three labels,
and an EXAMPLE stamp. No prices, no profit language, no spoken sentence.

Plates are drawn outside the repo (the engine refuses course/ paths), checked
with qa_illustrations.py, and copied over the placeholder only when they pass.
Spoken scripts are not touched.

  python3 fill_illustrations.py 05 06 07 08 09 10 11
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "skills/illustration-engine"))

from illustration_engine import Spec, render_spec  # noqa: E402
from qa_illustrations import check, manifest_beats  # noqa: E402

OUT = Path("/tmp/bp-engine")
VIS = ROOT / "course/visuals-25nov"
PROMPTS = HERE / "qa" / "prompts"

# Closed label set. None of these words are a profit claim or a sentence.
POOLS = {
    "risk": ("HIGH RISK", ["RISK", "MONEY", "IN"]),
    "forecast": ("NOT A FORECAST", ["PAST", "NEXT", "OPEN"]),
    "order": ("NO ORDER", ["NONE", "SENT", "HERE"]),
    "close": ("DAILY CLOSE", ["DAY", "CLOSE", "LAST"]),
    "range": ("THE RANGE", ["UPPER", "LOWER", "INSIDE"]),
    "stop": ("THE STOP", ["UPPER", "LOWER", "STOP"]),
    "leave": ("LEAVES BAND", ["UPPER", "LOWER", "OUT"]),
    "ladder": ("THE GAP", ["RUNG", "GAP", "WAIT"]),
    "fee": ("THE FEE", ["GROSS", "FEE", "LEFT"]),
    "page": ("YOUR PAGE", ["WROTE", "STOP", "DATE"]),
    "check": ("CHECK IT", ["COUNT", "GAP", "STOP"]),
    "trade": ("BUY AND SELL", ["BUY", "SELL", "WAIT"]),
    "skip": ("NOT THIS PART", ["SKIP", "SPOT", "PAGE"]),
    "secret": ("KEEP PRIVATE", ["SECRET", "YOURS", "KEEP"]),
    "cash": ("COIN OR CASH", ["COIN", "CASH", "HOLD"]),
    "width": ("THE WIDTH", ["HIGH", "LOW", "WIDTH"]),
    "path": ("WRITE IT", ["LOOK", "NAME", "NEXT"]),
    "readboth": ("READ BOTH", ["BEFORE", "FINISH", "STAND"]),
    "paper": ("ON PAPER", ["PAPER", "PRETEND", "NOTEBOOK"]),
    "row": ("FOURTH ROW", ["BLANK", "REVIEW", "LATER"]),
    "blank": ("LEAVE BLANK", ["SIZE", "BLANK", "CLOSE"]),
    "rails": ("STAY INSIDE", ["RAIL", "PATH", "INSIDE"]),
}

RULES = (
    ("secret", ("api", "secret", "password", "share")),
    ("skip", ("liquidat", "leverage", "isolated", "borrowed", "futures", "financial product", "does not teach", "does not recommend")),
    ("risk", ("high risk", "lose all", "money you put", "past performance")),
    ("forecast", ("forecast", "promise", "indicator of future", "next window")),
    ("readboth", ("finish sentence", "before sentence")),
    ("paper", ("paper reminder", "pretend money")),
    ("order", ("no order", "not sent", "do not send", "not a live", "affiliated", "not an exchange")),
    ("blank", ("leave size blank", "invent a number", "blank size", "blank finish", "leave the form", "close it than")),
    ("row", ("fourth row", "review record", "realised", "unrealised")),
    ("fee", ("fee", "fees", "cents", "charge")),
    ("stop", ("stop rule", "the stop", "fire the stop", "stop fired", "stop line", "do not fire")),
    ("leave", ("outside", "break", "leaves", "left the")),
    ("ladder", ("gap", "spacing", "ladder", "rung", "counted", "spaces")),
    ("close", ("closing price", "last price", "daily")),
    ("width", ("width", "minus")),
    ("range", ("range", "top line", "bottom", "sideways", "high and the low")),
    ("cash", ("cash", "holding the coin")),
    ("check", ("check", "recount", "count", "recap")),
    ("page", ("page", "write", "wrote", "paper", "notebook", "journal", "ceiling")),
    ("trade", None),
)


def kind_for(sentence: str) -> str:
    low = sentence.lower()
    if "not a fee" in low or "no fee" in low:
        low_fee = low.replace("not a fee", " ").replace("no fee", " ")
    else:
        low_fee = low
    for kind, keys in RULES:
        blob = low_fee if kind == "fee" else low
        if keys and any(k in blob for k in keys):
            return kind
    if "buy" in low and "sell" in low:
        return "trade"
    return ("path", "rails", "page", "check")[sum(map(ord, sentence[:12])) % 4]


def spec_for(sentence: str, n: int) -> Spec:
    kind = kind_for(sentence)
    headline, labels = POOLS[kind]
    # Neighbours of the same kind still differ: highlight, variant, label order.
    # Order and secret plates do not rotate: the checked row must stay the safe word.
    pinned = kind in {"stop", "close", "ladder", "leave", "range", "width", "order", "secret", "row", "blank", "path", "rails", "readboth", "paper"}
    roll = 0 if pinned else n % 3
    labels = list(labels[roll:] + labels[:roll])
    params: dict = {"headline": headline, "labels": list(labels), "example": True, "concept": kind}
    plate = "flowchart"
    if kind == "close":
        plate = "price_range"
        params["variant"] = "close"
        params["daily_close"] = True
        params["headline"] = "DAILY CLOSE"
        params["labels"] = ["Daily close"]
    elif kind in ("range", "width"):
        plate = "price_range"
        params["variant"] = "inside"
        params["labels"] = ["Upper", "Lower", "Inside"]
    elif kind == "stop":
        plate = "price_range"
        params["variant"] = "stop"
        params["stop"] = True
        params["headline"] = "THE STOP"
        params["labels"] = ["Upper", "Lower", "Stop"]
    elif kind == "leave":
        plate = "price_range"
        params["variant"] = "leave"
    elif kind == "ladder":
        plate = "analogy_ladder"
        params["headline"] = "THE GAP"
        params["labels"] = ["Gap"]
        params["highlight"] = 2
    elif kind in ("fee", "trade", "cash", "forecast"):
        plate = "comparison"
        params["variant"] = "shown"
        params["labels"] = labels[:2]
    elif kind == "readboth":
        plate = "flowchart"
        params["headline"] = "READ BOTH"
        params["labels"] = ["Before", "Finish", "Stand"]
        params["notes"] = ["Read it first", "Read it next", "Then stand"]
    elif kind == "paper":
        plate = "flowchart"
        params["headline"] = "ON PAPER"
        params["labels"] = ["Paper", "Pretend", "Notebook"]
        params["notes"] = ["The page", "Not real money", "Write it here"]
    elif kind == "path":
        plate = "flowchart"
        params["headline"] = "WRITE IT"
        params["labels"] = ["Look", "Name", "Next"]
    elif kind in ("page", "check", "order", "secret", "row", "blank"):
        plate = "checklist"
        params["highlight"] = 0 if kind in ("order", "secret") else n % 3
    elif kind in ("skip", "rails", "risk"):
        # The third fence chip sits on the EXAMPLE stamp. Two labels keep both readable.
        plate = "analogy_fence"
        params["labels"] = labels[:2]
    else:
        plate = "flowchart"
    return Spec(type=plate, params=params, preset="house", size=(1920, 1080), headline=headline, labels=list(params["labels"]))


def _draw(job: tuple) -> tuple:
    number, n, sentence = job
    spec = spec_for(sentence, n)
    dest = OUT / f"BP-{number}" / f"{n:03d}.png"
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        render_spec(spec, dest, preset="house", strict=True)
    except RuntimeError as exc:
        return number, n, "FAIL", str(exc).splitlines()[0], []
    return number, n, spec.type, spec.headline, list(spec.labels or [])


def main() -> None:
    check_only = "--check-only" in sys.argv
    numbers = [a for a in sys.argv[1:] if not a.startswith("--")] or [f"{n:02d}" for n in range(5, 12)]
    PROMPTS.mkdir(parents=True, exist_ok=True)
    jobs = []
    rows_by = {}
    for number in numbers:
        rows = [r for r in manifest_beats(number) if r["chatgpt"] == "yes"]
        rows_by[number] = rows
        backup = OUT / "backup" / f"BP-{number}"
        backup.mkdir(parents=True, exist_ok=True)
        for row in rows:
            still = VIS / f"BP-{number}" / "stills" / f"{row['n']:03d}.png"
            # Keep the placeholder backup from the first run. A later pass must
            # not back up a plate over that placeholder.
            if not (backup / still.name).is_file():
                shutil.copyfile(still, backup / still.name)
            elif not check_only:
                shutil.copyfile(still, backup / still.name)
            jobs.append((number, row["n"], row["sentence"]))
    # One plate at a time. Two fontconfig caches in parallel resolve the headline
    # face to a system font and the engine then refuses the plate.
    drawn = {}
    for job in jobs:
        number, n, sentence = job
        if check_only and (OUT / f"BP-{number}" / f"{n:03d}.png").is_file():
            spec = spec_for(sentence, n)
            drawn[(number, n)] = {"type": spec.type, "headline": spec.headline, "labels": list(spec.labels or [])}
            continue
        number, n, plate, headline, labels = _draw(job)
        drawn[(number, n)] = {"type": plate, "headline": headline, "labels": labels}
        print(f"drew BP-{number} {n:03d} {plate}", flush=True)
    summary = {}
    for number in numbers:
        log = {}
        passed = 0
        for row in rows_by[number]:
            meta = drawn[(number, row["n"])]
            if meta["type"] == "FAIL":
                log[row["n"]] = {"pass": False, "problems": [meta["headline"]], **meta}
                print(f"FAIL BP-{number} {row['n']:03d} {meta['headline']}", flush=True)
                continue
            src = OUT / f"BP-{number}" / f"{row['n']:03d}.png"
            still = VIS / f"BP-{number}" / "stills" / f"{row['n']:03d}.png"
            shutil.copyfile(src, still)
            result = check(number, row)
            meta = drawn[(number, row["n"])]
            if not result["auto_pass"]:
                shutil.copyfile(OUT / "backup" / f"BP-{number}" / still.name, still)
                log[row["n"]] = {"pass": False, "problems": result["problems"], **meta}
                print(f"FAIL BP-{number} {row['n']:03d} {result['problems']}", flush=True)
                continue
            passed += 1
            log[row["n"]] = {"pass": True, "ink": result["ink"], **meta}
        (PROMPTS / f"BP-{number}.json").write_text(json.dumps(log, indent=1) + "\n")
        summary[number] = {"slots": len(rows_by[number]), "passed": passed}
        print(f"BP-{number}: {passed}/{len(rows_by[number])} plates passed", flush=True)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
