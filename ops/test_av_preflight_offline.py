#!/usr/bin/env python3
"""Offline regression tests for the fail-closed AV preflight; no cloud compute."""
import json
import math
import unittest
from types import SimpleNamespace  # unittest.mock no longer re-exports it (Python 3.13)
from unittest.mock import patch
from ops import av_preflight_offline as av

def probe(**video_changes):
    video = {"codec_type": "video", "codec_name": "h264", "width": 1080,
             "height": 1920, "sample_aspect_ratio": "1:1",
             "avg_frame_rate": "30/1", "pix_fmt": "yuv420p"}
    video.update(video_changes)
    return {"streams": [video, {"codec_type": "audio", "codec_name": "aac"}],
            "format": {"duration": "85.0"}}

def ffmpeg_result(i="-16.0", tp="-2.0"):
    return SimpleNamespace(returncode=0, stderr=(
        '[Parsed_loudnorm_0] ' + json.dumps({"input_i": i, "input_tp": tp})),
        stdout="")

class AVPreflightTests(unittest.TestCase):
    def inspect(self, metadata, audio=None):
        with patch.object(av, "command", return_value=SimpleNamespace(stdout=json.dumps(metadata))), \
             patch.object(av.subprocess, "run", return_value=audio or ffmpeg_result()), \
             patch.object(av, "fingerprint", return_value="a" * 64), \
             patch.object(av.Path, "stat", return_value=SimpleNamespace(st_size=1234)) :
            return av.inspect("fixture.mp4")

    def test_technical_pass_never_grants_editorial_approval(self):
        result = self.inspect(probe())
        self.assertTrue(result["technical_pass"])
        self.assertEqual(result["sha256"], "a" * 64)
        self.assertEqual(result["bytes"], 1234)
        for gate in ("editorial_approved", "mobile_preview_approved",
                     "caption_safe_zone_approved", "publish_authorized"):
            self.assertFalse(result[gate])

    def test_missing_sar_fails_closed(self):
        metadata = probe()
        metadata["streams"][0].pop("sample_aspect_ratio")
        self.assertFalse(self.inspect(metadata)["technical_pass"])

    def test_wrong_pixel_format_fails(self):
        self.assertFalse(self.inspect(probe(pix_fmt="yuv444p"))["technical_pass"])

    def test_nonfinite_loudness_fails(self):
        for value in ("nan", "inf", "-inf"):
            with self.subTest(value=value):
                self.assertFalse(self.inspect(probe(), ffmpeg_result(i=value))["technical_pass"])

    def test_peak_above_limit_fails(self):
        self.assertFalse(self.inspect(probe(), ffmpeg_result(tp="-0.5"))["technical_pass"])

    def test_missing_loudness_measurements_fails(self):
        self.assertFalse(self.inspect(probe(), SimpleNamespace(returncode=0, stderr="", stdout=""))["technical_pass"])

    def test_duration_over_180_fails(self):
        metadata = probe()
        metadata["format"]["duration"] = "181"
        self.assertFalse(self.inspect(metadata)["technical_pass"])

    def test_nonfinite_duration_fails(self):
        for value in ("nan", "inf", "-inf"):
            with self.subTest(value=value):
                metadata = probe()
                metadata["format"]["duration"] = value
                self.assertFalse(self.inspect(metadata)["technical_pass"])

    def test_no_audio_fails(self):
        metadata = probe()
        metadata["streams"] = metadata["streams"][:1]
        self.assertFalse(self.inspect(metadata)["technical_pass"])

if __name__ == "__main__":
    unittest.main()
