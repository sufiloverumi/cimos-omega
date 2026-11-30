"""Pure offline regression tests for the DAAS ffprobe gate."""
import unittest
from ops.validate_render_av_offline import check

GOOD = {
    "streams": [
        {"codec_type": "video", "codec_name": "h264", "width": 1080,
         "height": 1920, "sample_aspect_ratio": "1:1", "avg_frame_rate": "30/1",
         "r_frame_rate": "30/1", "pix_fmt": "yuv420p"},
        {"codec_type": "audio", "codec_name": "aac", "sample_rate": "48000"}
    ],
    "format": {"duration": "58.0"}
}
class AVGateTests(unittest.TestCase):
    def test_technical_pass_never_authorizes_publish(self):
        result = check(GOOD, "DAAS-Tech", expected_content_id="daas-tech-20261120-01")
        self.assertTrue(result["technical_pass"])
        for key in ("editorial_approved", "listening_approved", "captions_verified",
                    "loudness_verified", "mobile_preview_verified",
                    "visual_rights_verified", "publication_authorized"):
            self.assertFalse(result[key])

    def test_invalid_probe_fails(self):
        self.assertFalse(check({}, "DAAS-Tech")["technical_pass"])

    def test_unauthorized_channel_fails(self):
        self.assertIn("channel_not_authorized", check(GOOD, "Unknown")["issues"])

    def test_missing_audio_fails(self):
        p = {**GOOD, "streams": GOOD["streams"][:1]}
        self.assertIn("expected_exactly_one_audio_stream", check(p, "DAAS-Tech")["issues"])

    def test_bad_fps_and_sar_fail(self):
        v = {**GOOD["streams"][0], "avg_frame_rate": "30000/1001",
             "sample_aspect_ratio": "4:3"}
        p = {**GOOD, "streams": [v, GOOD["streams"][1]]}
        self.assertIn("frame_rate_not_constant_30", check(p, "DAAS-Tech")["issues"])
        self.assertIn("sar_not_1_to_1", check(p, "DAAS-Tech")["issues"])

    def test_missing_duration_fails(self):
        self.assertIn("missing_duration", check({**GOOD, "format": {}}, "DAAS-Tech")["issues"])

if __name__ == "__main__":
    unittest.main()
