#!/usr/bin/env python3
"""Offline regression tests for fail-closed AV gate. No media rendering or cloud calls."""
import math
import tempfile
import unittest
from pathlib import Path
from verify_render_av_offline import verify

class AVGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.media = Path(self.tmp.name) / "video.mp4"
        self.media.write_bytes(b"offline-fixture-not-a-real-video")
        self.probe = {"streams": [
            {"codec_type": "video", "codec_name": "h264", "pix_fmt": "yuv420p",
             "width": 1080, "height": 1920, "sample_aspect_ratio": "1:1",
             "avg_frame_rate": "30/1"},
            {"codec_type": "audio", "codec_name": "aac", "sample_rate": "48000", "channels": 2}],
                      "format": {"duration": "72.0"}}
        self.loudness = {"input_i": "-15.0", "input_tp": "-2.0"}

    def test_valid_metadata_passes_technical_gate_only(self):
        result = verify(self.media, self.probe, self.loudness)
        self.assertTrue(result["technical_gate_pass"])
        self.assertFalse(result["publishing_authorized"])
        self.assertFalse(result["human_listening_approved"])

    def test_nan_integrated_loudness_fails(self):
        self.loudness["input_i"] = "nan"
        self.assertIn("integrated_loudness_out_of_policy",
                      verify(self.media, self.probe, self.loudness)["errors"])

    def test_negative_infinite_peak_fails(self):
        self.loudness["input_tp"] = "-inf"
        self.assertIn("true_peak_out_of_policy",
                      verify(self.media, self.probe, self.loudness)["errors"])

    def test_missing_sar_fails(self):
        del self.probe["streams"][0]["sample_aspect_ratio"]
        self.assertIn("invalid_sample_aspect_ratio",
                      verify(self.media, self.probe, self.loudness)["errors"])

    def test_missing_duration_fails(self):
        del self.probe["format"]["duration"]
        self.assertIn("missing_media_duration", verify(self.media, self.probe, self.loudness)["errors"])

    def test_nonfinite_duration_fails(self):
        self.probe["format"]["duration"] = "nan"
        self.assertIn("invalid_media_duration", verify(self.media, self.probe, self.loudness)["errors"])

    def test_missing_audio_channels_fails(self):
        del self.probe["streams"][1]["channels"]
        self.assertIn("missing_audio_stream_parameters", verify(self.media, self.probe, self.loudness)["errors"])

    def test_missing_media_fails(self):
        self.media.unlink()
        self.assertIn("missing_or_empty_media",
                      verify(self.media, self.probe, self.loudness)["errors"])

if __name__ == "__main__":
    unittest.main()
