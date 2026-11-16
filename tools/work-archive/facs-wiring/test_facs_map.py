#!/usr/bin/env python3
"""Unit tests for facs_map.py on REAL video-143 timeline frames.
Run: python3 tests/test_facs_map.py   (or: python3 -m unittest discover -s tests)
No values are invented: expected numbers come from face_timeline.json itself.
"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from facs_map import (blendshapes_to_aus, aus_to_blendshapes,
                      aus_to_model, au43_from_blink_series, intensity_letter)

TL = os.path.expanduser("~/workspace/video-mocap/video143/animation/face_timeline.json")
with open(TL) as f:
    TIMELINE = json.load(f)
FRAMES = {fr["frame"]: fr["blendshapes"] for fr in TIMELINE["frames"]}


def au(frame_no):
    return blendshapes_to_aus(FRAMES[frame_no])


def val(frame_no, code):
    v, _ = au(frame_no)[code]
    return v


class TestRealFrames(unittest.TestCase):
    def test_frame0_brow_raise(self):
        # Frame 0: browInnerUp 0.94 in the timeline itself.
        self.assertAlmostEqual(val(0, "AU1"), 0.94, places=3)
        self.assertGreater(val(0, "AU2"), 0.9)

    def test_jaw_peak_magnitude_split(self):
        # Jaw peak frame 366: jawOpen 0.8491 -> AU25 0.8491, AU26 0.748,
        # AU27 0 (below the 0.85 extreme threshold).
        self.assertAlmostEqual(FRAMES[366]["jawOpen"], 0.8491, places=3)
        self.assertAlmostEqual(val(366, "AU25"), 0.8491, places=3)
        self.assertAlmostEqual(val(366, "AU26"), (0.8491 - 0.4) / 0.6, places=3)
        self.assertEqual(val(366, "AU27"), 0.0)

    def test_pucker_peak(self):
        # Pucker peak frame 443: mouthPucker 0.9837 -> AU18 the same.
        self.assertAlmostEqual(FRAMES[443]["mouthPucker"], 0.9837, places=3)
        self.assertAlmostEqual(val(443, "AU18"), 0.9837, places=3)
        self.assertEqual(intensity_letter(val(443, "AU18")), "E")

    def test_eye_roll_is_gaze_code_not_au(self):
        # Frame 138 is an eye-roll frame: gaze code G61 fires, and no AU
        # claims the eye movement.
        self.assertGreater(val(138, "G61"), 0.9)
        self.assertNotIn("AU61", au(138))

    def test_tongue_absent_not_zero(self):
        # Our tracker has no tongue column: AU19 must be None (unobserved),
        # never a measured 0.
        v, conf = au(443)["AU19"]
        self.assertIsNone(v)
        self.assertEqual(conf, "unobserved")

    def test_unobserved_aus_are_none(self):
        for code in ("AU13", "AU21", "AU31", "AU32", "AU35", "AU36", "AU37",
                     "AU38", "AU39", "AU41", "AU42"):
            v, conf = au(0)[code]
            self.assertIsNone(v, code)
            self.assertEqual(conf, "unobserved", code)

    def test_shared_pairs_match(self):
        # AU23/AU24 share mouthPress; AU33/AU34 share cheekPuff.
        self.assertEqual(val(0, "AU23"), val(0, "AU24"))
        self.assertEqual(val(0, "AU33"), val(0, "AU34"))

    def test_au43_sustained_closure(self):
        blinks = [max(fr["blendshapes"].get("eyeBlinkLeft", 0.0),
                      fr["blendshapes"].get("eyeBlinkRight", 0.0))
                  for fr in TIMELINE["frames"]]
        runs = au43_from_blink_series(blinks)
        # The long left-eye closure 173-198 in the timeline notes is a run.
        self.assertIn((173, 198), runs)
        # Short single-frame spikes are not AU43 runs.
        self.assertNotIn((0, 0), runs)

    def test_single_frame_au43_is_sequence(self):
        _, conf = au(336)["AU43"]
        self.assertEqual(conf, "sequence")


class TestReverseAndModels(unittest.TestCase):
    def test_au_to_blendshape_roundtrip(self):
        bs, ignored = aus_to_blendshapes({"AU1": 1.0, "AU2": 1.0, "AU12": 0.5})
        self.assertEqual(bs["browInnerUp"], 1.0)
        self.assertEqual(bs["browOuterUpLeft"], 1.0)
        self.assertEqual(bs["mouthSmileLeft"], 0.5)
        self.assertEqual(ignored, [])

    def test_au27_extreme_synthetic(self):
        bs, _ = aus_to_blendshapes({"AU27": 1.0})
        self.assertEqual(bs["jawOpen"], 1.0)
        back = blendshapes_to_aus({"jawOpen": 1.0})
        self.assertEqual(back["AU27"][0], 1.0)

    def test_adri_smile_keys(self):
        vals, notes = aus_to_model({"AU6": 1.0, "AU12": 1.0}, "adri")
        # AU12 -> mouthSmile keys (div2 doubled, capped at 1).
        self.assertIn("facs_bs_MouthSmileLeft_div2", vals)
        self.assertEqual(vals["facs_bs_MouthSmileLeft_div2"], 1.0)
        # AU6 -> cheekSquint keys.
        self.assertIn("facs_bs_CheekSquintLeft_div2", vals)

    def test_adri_brow_keys(self):
        vals, _ = aus_to_model({"AU1": 1.0, "AU2": 1.0}, "adri")
        self.assertIn("facs_bs_BrowInnerUpLeft_div2", vals)
        self.assertIn("facs_BrowOuterUpLeft", vals)

    def test_qhala_smile_and_pucker(self):
        vals, notes = aus_to_model({"AU12": 1.0, "AU18": 1.0}, "qhala")
        self.assertEqual(vals.get("smile"), 1.0)
        self.assertEqual(vals.get("pucker"), 1.0)

    def test_qhala_unmapped_channels_reported(self):
        # AU9 (noseSneer) has no Qhala head key: it must show up unmapped,
        # not silently dropped.
        _, notes = aus_to_model({"AU9": 1.0}, "qhala")
        self.assertIn("noseSneerLeft", notes["unmapped_channels"])

    def test_unmapped_au_ignored_not_crash(self):
        bs, ignored = aus_to_blendshapes({"AU13": 1.0, "AU1": 0.5})
        self.assertTrue(any(c == "AU13" for c, _ in ignored))
        self.assertEqual(bs["browInnerUp"], 0.5)

    def test_intensity_letters(self):
        self.assertEqual(intensity_letter(0.0), "0")
        self.assertEqual(intensity_letter(0.15), "A")
        self.assertEqual(intensity_letter(0.35), "B")
        self.assertEqual(intensity_letter(0.55), "C")
        self.assertEqual(intensity_letter(0.75), "D")
        self.assertEqual(intensity_letter(0.95), "E")
        self.assertEqual(intensity_letter(None), "-")


if __name__ == "__main__":
    unittest.main(verbosity=2)
