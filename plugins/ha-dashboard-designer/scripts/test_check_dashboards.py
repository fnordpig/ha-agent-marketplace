"""Offline regression fixtures. No live entities or Home Assistant access."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from check_dashboards import audit, load_dashboards


class DashboardChecks(unittest.TestCase):
    def test_nested_entities_scene_and_filters(self):
        cards = [
            {"entities": ["sensor.example", {"entity": "light.reading"}]},
            {"tap_action": {"perform_action": "scene.apply", "data": {
                "entities": {"light.missing": {"state": "off"}}
            }}},
            {"filter": {"exclude": [{"entity_id": "light.*_test"}]}},
            {"target": {"entity_id": ["light.reading", "{{ computed }}"]}},
        ]
        inventory = {"sensor.example": {}, "light.reading": {"state": "unavailable"}}
        errors, notes, count, _ = audit({"room": [{"sections": [{"cards": cards}]}]}, inventory)
        self.assertEqual(count, 3)
        self.assertEqual(len(errors), 1)
        self.assertIn("light.missing", errors[0])
        self.assertFalse(notes)

    def test_inventory_is_optional_and_capabilities_are_not_assumed(self):
        cards = [{"entity": "light.example", "features": [{"type": "light-color"}]}]
        dashboards = {"room": [{"cards": cards}]}
        self.assertEqual(audit(dashboards)[:2], ([], []))
        self.assertEqual(len(audit(dashboards, {"light.example": {}})[1]), 1)
        for mode, expected in (("color_temp", 1), ("onoff", 1), ("rgb", 0), ("xy", 0)):
            inventory = {"light.example": {"supported_color_modes": [mode]}}
            self.assertEqual(len(audit(dashboards, inventory)[0]), expected)

    def test_local_and_cross_dashboard_routes(self):
        links = ["#colors", "/room/0", "/other/details#light", "/other/1", "/other"]
        cards = [{"navigation_path": path} for path in links] + [{"hash": "#colors"}]
        dashboards = {
            "room": [{"cards": cards}],
            "other": [{}, {"path": "details", "back_path": "/room", "cards": [{"hash": "#light"}]}],
        }
        self.assertEqual(audit(dashboards), ([], [], 0, 6))
        cards.extend({"navigation_path": path} for path in
                     ["/other/wrong", "/other/2", "/outside", "#missing", "/other#light"])
        errors, notes, _, _ = audit(dashboards)
        self.assertEqual((len(errors), len(notes)), (2, 3))

    def test_reordering_removal_and_visibility_changes(self):
        before = {"room": [{"path": "main"}, {"path": "more", "subview": True, "visible": False}]}
        self.assertFalse(audit(before, baseline=before)[0])
        self.assertEqual(len(audit({"room": [{}]}, baseline=before)[0]), 2)
        after = {"room": [{"path": "main"}, {"path": "more"}]}
        self.assertEqual(len(audit(after, baseline=before)[0]), 2)
        self.assertTrue(audit({"room": [{"path": "1"}, {}]})[0])
        self.assertTrue(audit({"room": [{"path": "one"}, {"path": "one"}]})[0])

    def test_missing_and_duplicate_exports(self):
        with TemporaryDirectory() as tmp:
            directory = Path(tmp)
            with self.assertRaises(ValueError):
                load_dashboards(directory)
            export = json.dumps({"url_path": "room", "config": {"views": [{}]}})
            (directory / "a.json").write_text(export, encoding="utf-8")
            self.assertEqual(load_dashboards(directory), {"room": [{}]})
            (directory / "b.json").write_text(export, encoding="utf-8")
            with self.assertRaises(ValueError):
                load_dashboards(directory)


if __name__ == "__main__":
    unittest.main()
