#!/usr/bin/env python3
"""Offline regression tests for the fail-closed DAAS technical AV gate.

Run: python -m unittest discover -s ops -p 'test_check_render_av.py'
No cloud compute, media uploads, or paid services required.
"""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace

MODULE = Path(__file__).with_name("check_render_av.py")
spec = importlib.util.spec_from_file_location("check_render_av", MODULE)
av = importlib.util.module_from_spec(spec)
spec.loader.exec_module(av)


def probe(*, width=1080, fps="30/1", sar="1:1", audio="aac"):
    return json.dumps({
        "streams": [
            {"codec_type": "video", "codec_name": "h264", "width": width,
             "height": 1920, "sample_aspect_ratio": sar,
             "avg_frame_rate": fps, "r_frame_rate": fps, "pix_fmt": "yuv420p"},   # gate also checks nominal fps
            {"codec_type": "audio", "codec_name": audio}
        ],
        "format": {"format_name": "mov,mp4,m4a,3gp,3g2,mj2", "duration": "70.0"}
    })


def loudness(i="-16.0", tp="-2.0"):
    return '[Parsed_loudnorm_0] ' + json.dumps({"input_i": i, "input_tp": tp})


class RenderAVGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "test.mp4"
        self.path.write_bytes(b"test-placeholder-not-a-real-mp4")

    def inspect_mocked(self, probe_json=None, loud_text=None):
        responses = [
            SimpleNamespace(returncode=0, stdout=probe_json or probe(), stderr=""),
            SimpleNamespace(returncode=0, stdout="", stderr=loud_text or loudness()),
        ]
        with patch.object(av, "run", side_effect=responses) as run:
            result = av.inspect(self.path)
        self.assertEqual(run.call_count, 2)
        return result

    def test_technical_pass_never_grants_publication(self):
        result = self.inspect_mocked()
        self.assertTrue(result["technical_pass"])
        self.assertFalse(result["editorial_approved"])
        self.assertFalse(result["publish_authorized"])
        self.assertFalse(result["captions_verified"])
        self.assertFalse(result["safe_zones_verified"])
        self.assertFalse(result["mobile_preview_verified"])

    def test_wrong_dimensions_are_rejected(self):
        result = self.inspect_mocked(probe_json=probe(width=720))
        self.assertIn("video_must_be_1080x1920", result["errors"])

    def test_non_square_pixels_are_rejected(self):
        result = self.inspect_mocked(probe_json=probe(sar="4:3"))
        self.assertIn("sar_must_be_1_to_1", result["errors"])

    def test_wrong_frame_rate_is_rejected(self):
        result = self.inspect_mocked(probe_json=probe(fps="30000/1001"))
        self.assertIn("average_fps_must_be_30", result["errors"])

    def test_non_aac_audio_is_rejected(self):
        result = self.inspect_mocked(probe_json=probe(audio="mp3"))
        self.assertIn("audio_must_be_aac", result["errors"])

    def test_over_peak_is_rejected(self):
        result = self.inspect_mocked(loud_text=loudness(tp="-0.2"))
        self.assertIn("true_peak_above_minus1_dbtp", result["errors"])

    def test_loudness_outside_range_is_rejected(self):
        result = self.inspect_mocked(loud_text=loudness(i="-24.0"))
        self.assertIn("integrated_loudness_outside_minus18_to_minus12_lufs", result["errors"])

    def test_empty_file_fails_without_external_commands(self):
        self.path.write_bytes(b"")
        with patch.object(av, "run") as run:
            result = av.inspect(self.path)
        run.assert_not_called()
        self.assertFalse(result["technical_pass"])
        self.assertFalse(result["publish_authorized"])


if __name__ == "__main__":
    unittest.main()
