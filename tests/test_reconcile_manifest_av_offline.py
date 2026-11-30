"""Offline regression tests for manifest/ffprobe gate. No network or cloud compute."""
import unittest
from ops.reconcile_manifest_av_offline import reconcile

CID = "daas-tech-20261120-01"
HASH = "a" * 64

def probe():
    return {"streams": [
        {"codec_type": "video", "codec_name": "h264", "width": 1080,
         "height": 1920, "sample_aspect_ratio": "1:1",
         "avg_frame_rate": "30/1", "r_frame_rate": "30/1", "pix_fmt": "yuv420p"},
        {"codec_type": "audio", "codec_name": "aac", "sample_rate": "48000"}
    ], "format": {"duration": "85.0"}}

def manifest(**changes):
    item = {"content_id": CID, "channel": "DAAS-Tech",
            "status": "RENDERED_REVIEW_REQUIRED",
            "publish_authorized": False, "media_sha256": HASH}
    item.update(changes)
    return {"items": [item]}

class ManifestAVTests(unittest.TestCase):
    def test_valid_technical_gate_does_not_approve_publication(self):
        r = reconcile(manifest(), CID, probe(), media_sha256=HASH)
        self.assertTrue(r["technical_pass"])
        self.assertFalse(r["publication_authorized"])
        self.assertIn("human_listening", r["review_required"])

    def test_duplicate_identity_rejected(self):
        m = manifest()
        m["items"].append(dict(m["items"][0]))
        with self.assertRaises(ValueError):
            reconcile(m, CID, probe())

    def test_wrong_status_fails(self):
        r = reconcile(manifest(status="SCRIPT_DRAFT"), CID, probe(), media_sha256=HASH)
        self.assertIn("manifest_not_in_rendered_review_state", r["issues"])

    def test_premature_publish_authorization_fails(self):
        r = reconcile(manifest(publish_authorized=True), CID, probe(), media_sha256=HASH)
        self.assertIn("manifest_premature_publication_authorization", r["issues"])

    def test_mismatched_hash_fails(self):
        r = reconcile(manifest(), CID, probe(), media_sha256="b" * 64)
        self.assertIn("manifest_media_hash_mismatch", r["issues"])

    def test_bad_codec_fails(self):
        p = probe()
        p["streams"][0]["codec_name"] = "hevc"
        r = reconcile(manifest(), CID, p, media_sha256=HASH)
        self.assertIn("video_codec_not_h264", r["issues"])

if __name__ == "__main__":
    unittest.main()
