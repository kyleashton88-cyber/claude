"""Label chips stay on the geometry they name. A shuffled list must not move them."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from illustration_engine.render import build_canvas  # noqa: E402
from illustration_engine.spec import Spec  # noqa: E402
from illustration_engine.theme import get_theme  # noqa: E402


def _cy(mark) -> float:
    return (mark.bbox[1] + mark.bbox[3]) / 2


def _plate(kind: str, params: dict):
    spec = Spec(type=kind, params=params, preset="house", size=(1920, 1080), headline=params.get("headline"))
    canvas = build_canvas(spec, get_theme("house", (1920, 1080)))
    labels = {mark.text: mark for mark in canvas.marks if mark.role == "label"}
    return canvas, labels


class LabelRoleTests(unittest.TestCase):
    def test_stop_labels_stay_on_their_lines_even_if_the_list_is_shuffled(self):
        canvas, labels = _plate("price_range", {
            "variant": "stop", "stop": True, "headline": "THE STOP",
            "labels": ["Stop", "Lower", "Upper"],
        })
        guides = canvas.guides
        self.assertLess(_cy(labels["Upper"]), guides["upper"] + 8)
        self.assertLess(abs(_cy(labels["Lower"]) - guides["lower"]), abs(_cy(labels["Lower"]) - guides["upper"]))
        self.assertLess(abs(_cy(labels["Stop"]) - guides["stop"]), abs(_cy(labels["Stop"]) - guides["path"]))
        self.assertLess(_cy(labels["Upper"]), _cy(labels["Lower"]))
        self.assertLess(_cy(labels["Lower"]), _cy(labels["Stop"]))

    def test_daily_close_names_the_path_and_not_the_rails(self):
        canvas, labels = _plate("price_range", {
            "variant": "close", "daily_close": True, "headline": "DAILY CLOSE",
            "labels": ["Last", "Day", "Daily close"],
        })
        self.assertIn("Daily Close", labels)
        self.assertNotIn("Last", labels)
        self.assertNotIn("Day", labels)
        self.assertLess(abs(_cy(labels["Daily Close"]) - canvas.guides["path"]), 80)

    def test_stay_inside_puts_path_on_the_path_and_rail_on_a_rail(self):
        for labels in (["Rail", "Path"], ["Path", "Rail"], ["Inside", "Rail", "Path"]):
            canvas, marks = _plate("analogy_fence", {
                "headline": "STAY INSIDE", "labels": labels,
            })
            self.assertIn("Path", marks)
            self.assertIn("Rail", marks)
            path_y = _cy(marks["Path"])
            rail_y = _cy(marks["Rail"])
            self.assertLess(abs(path_y - canvas.guides["path"]), abs(rail_y - canvas.guides["path"]))
            self.assertLess(abs(rail_y - canvas.guides["rail_top"]), abs(path_y - canvas.guides["rail_top"]))
            self.assertLess(rail_y, path_y)

    def test_gap_points_between_rungs(self):
        canvas, labels = _plate("analogy_ladder", {
            "headline": "THE GAP", "labels": ["Rung", "Gap", "Wait"], "highlight": 2,
        })
        gap = _cy(labels["Gap"])
        rungs = canvas.guides["rungs"]
        nearest = min(abs(gap - y) for y in rungs)
        self.assertGreater(nearest, 12)
        self.assertLess(abs(gap - canvas.guides["gap"]), 36)


if __name__ == "__main__":
    unittest.main()
