"""Tests for the full-stack wiring package. No Blender, no rendering, no network.

Run:  python3 -m pytest tests/  (or: python3 tests/test_fullstack.py)
"""
import json
import os
import subprocess
import sys
import unittest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "scripts"))

import numpy as np  # noqa: E402

from jiggle_volume_mass import jiggle, volume_proxy  # noqa: E402


class TestJiggle(unittest.TestCase):
    def test_sine_recovers_frequency(self):
        fps = 30.0
        t = np.arange(300) / fps
        x = 5.0 * np.sin(2 * np.pi * 1.0 * t) + 0.1 * np.random.default_rng(0).normal(size=300)
        out = jiggle(x, fps)
        self.assertAlmostEqual(out["dominant_freq_hz"], 1.0, delta=0.15)
        self.assertGreater(out["detrended_std"], 0)

    def test_flat_series_is_zero(self):
        out = jiggle(np.zeros(120), 30.0)
        self.assertEqual(out["detrended_std"], 0.0)

    def test_outliers_are_counted_not_hidden(self):
        x = np.full(120, 100.0)
        x[10] = 900.0
        x[50] = 50.0
        out = jiggle(x, 30.0)
        self.assertGreaterEqual(out["n_outliers_excluded_mad5"], 1)

    def test_volume_proxy_is_relative(self):
        rows = []
        for f in range(60):
            rows.append({
                "frame": str(f),
                "chest_width_mask_px": "200", "waist_width_mask_px": "220",
                "hip_width_mask_px": "260",
            })
        out = volume_proxy(rows, 0, 59)
        self.assertEqual(out["unit"], "px^2 (relative index, not m^3)")
        self.assertIn("PROXY", out["label"])


class TestRegistry(unittest.TestCase):
    def test_tools_json_complete_and_free(self):
        data = json.load(open(os.path.join(BASE, "config", "tools.json")))
        tools = data["tools"]
        self.assertEqual(len(tools), 10)
        ranks = sorted(t["rank"] for t in tools)
        self.assertEqual(ranks, list(range(1, 11)))
        for t in tools:
            self.assertTrue(t["licence"], t["name"])
            self.assertTrue(t["cost"].startswith("free"), t["name"])
            self.assertIn("wiring", t)
            self.assertIn("cannot", t)

    def test_blocked_json_explains_bans(self):
        data = json.load(open(os.path.join(BASE, "config", "blocked.json")))
        names = [b["name"] for b in data["blocked"]]
        self.assertTrue(any("SMPL" in n for n in names))
        self.assertTrue(any("Rokoko" in n for n in names))
        for b in data["blocked"]:
            self.assertTrue(b["reason"])

    def test_no_paid_tool_in_registry(self):
        data = json.load(open(os.path.join(BASE, "config", "tools.json")))
        for t in data["tools"]:
            self.assertNotIn("$", t["cost"].split(",")[0].replace("$0", ""))


class TestDocs(unittest.TestCase):
    def test_pipeline_covers_all_stages(self):
        doc = open(os.path.join(BASE, "PIPELINE.md")).read()
        for stage in ("capture", "track", "jiggle", "volume", "retarget", "phone"):
            self.assertIn(stage, doc.lower())

    def test_install_script_syntax_and_guards(self):
        r = subprocess.run(["bash", "-n",
                            os.path.join(BASE, "scripts", "install_free_tools.sh")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        script = open(os.path.join(BASE, "scripts", "install_free_tools.sh")).read()
        self.assertIn("small", script)
        self.assertIn("Rokoko: not installed", script)


if __name__ == "__main__":
    unittest.main(verbosity=2)
