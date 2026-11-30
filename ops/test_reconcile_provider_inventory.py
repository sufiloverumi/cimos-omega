#!/usr/bin/env python3
"""Offline regression tests for the read-only DAAS provider reconciler.

Run: python -m unittest discover -s ops -p 'test_reconcile_provider_inventory.py'
No provider calls, publishing, billing, or media generation.
"""
import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

from reconcile_provider_inventory import reconcile, CHANNELS

NOW = datetime(2026, 11, 21, 16, 0, tzinfo=ZoneInfo("America/Los_Angeles"))

def manifest():
    return {"items": [
        {"content_id": "daas-tech-20261120-01", "channel": "DAAS-Tech", "status": "RESEARCH_PENDING"},
        {"content_id": "daas-facts-20261120-01", "channel": "DAAS-Facts", "status": "RENDERED_REVIEW_REQUIRED"},
    ]}

def post(pid="p1", **kwargs):
    value = {"id": pid, "channel": "DAAS-Tech", "status": "scheduled",
             "content_id": "daas-tech-20261120-01",
             "media_sha256": "a" * 64, "scheduled_at": "2026-11-22T17:00:00Z"}
    value.update(kwargs)
    return value

class ReconcileTests(unittest.TestCase):
    def test_six_channels_and_missing_slots(self):
        r = reconcile(manifest(), [], NOW)
        self.assertEqual(set(r["slots"]), set(CHANNELS))
        self.assertTrue(all(x["nine_am_filled"] == 0 for x in r["slots"].values()))
        self.assertEqual(r["manifest_outstanding"], 1)
        self.assertFalse(r["publish_authorized"])

    def test_verified_future_nine_am_slot(self):
        r = reconcile(manifest(), [post()], NOW)
        self.assertEqual(r["slots"]["DAAS-Tech"]["nine_am_filled"], 0)
        self.assertEqual(r["slots"]["DAAS-Tech"]["provider_nine_am_present"], 1)
        self.assertEqual(r["slots"]["DAAS-Tech"]["approved_future_scheduled"], 0)
        self.assertEqual(r["slots"]["DAAS-Tech"]["future_scheduled"], 1)

    def test_approved_hashed_slot_counts(self):
        m = manifest()
        m["items"][0]["status"] = "SCHEDULED"
        m["items"][0]["publish_authorized"] = True
        m["items"][0]["media_sha256"] = "a" * 64
        r = reconcile(m, [post()], NOW)
        self.assertEqual(r["slots"]["DAAS-Tech"]["nine_am_filled"], 1)
        self.assertEqual(r["slots"]["DAAS-Tech"]["approved_future_scheduled"], 1)

    def test_missing_manifest_hash_does_not_fill_slot(self):
        m = manifest()
        m["items"][0].update(status="SCHEDULED", publish_authorized=True)
        r = reconcile(m, [post()], NOW)
        self.assertEqual(r["slots"]["DAAS-Tech"]["nine_am_filled"], 0)
        self.assertIn("manifest_media_hash_missing_or_mismatch",
                      [e.get("reason") for e in r["errors"] if isinstance(e, dict)])

    def test_mismatched_manifest_hash_does_not_fill_slot(self):
        m = manifest()
        m["items"][0].update(status="SCHEDULED", publish_authorized=True,
                             media_sha256="b" * 64)
        r = reconcile(m, [post()], NOW)
        self.assertEqual(r["slots"]["DAAS-Tech"]["nine_am_filled"], 0)

    def test_wrong_channel_is_error(self):
        r = reconcile(manifest(), [post(channel="DAAS-Luxury")], NOW)
        self.assertIn("manifest_channel_mismatch", [e.get("reason") for e in r["errors"] if isinstance(e, dict)])

    def test_duplicate_content_and_bytes_warn(self):
        r = reconcile(manifest(), [post(), post("p2", scheduled_at="2026-11-23T17:00:00Z")], NOW)
        reasons = [x.get("reason") for x in r["warnings"] if isinstance(x, dict)]
        self.assertIn("duplicate_content_id", reasons)
        self.assertIn("duplicate_media_bytes", reasons)

    def test_duplicate_approved_posts_fail_closed(self):
        m = manifest()
        m["items"][0].update(status="SCHEDULED", publish_authorized=True,
                             media_sha256="a" * 64)
        r = reconcile(m, [post(), post("p2", scheduled_at="2026-11-23T17:00:00Z")], NOW)
        self.assertEqual(r["slots"]["DAAS-Tech"]["nine_am_filled"], 0)
        self.assertIn("duplicate_active_inventory_identity",
                      [e.get("reason") for e in r["errors"] if isinstance(e, dict)])

    def test_same_channel_time_collision(self):
        r = reconcile(manifest(), [post(), post("p2")], NOW)
        self.assertIn("same_channel_slot_collision",
                      [x.get("reason") for x in r["warnings"] if isinstance(x, dict)])

    def test_unverified_active_identity_not_approved(self):
        r = reconcile(manifest(), [post(content_id=None, media_sha256=None)], NOW)
        self.assertEqual(r["active_provider_identity_unverified_count"], 1)
        self.assertFalse(r["publish_authorized"])

    def test_sent_without_youtube_url(self):
        r = reconcile(manifest(), [post(status="sent", publication_url=None)], NOW)
        self.assertIn("youtube_url_unverified",
                      [x.get("reason") for x in r["warnings"] if isinstance(x, dict)])

    def test_inventory_cap_is_enforced(self):
        m = {"items": [{"content_id": f"id-{i}", "channel": "DAAS-Tech",
                        "status": "SCHEDULED"} for i in range(22)]}
        r = reconcile(m, [], NOW)
        self.assertTrue(r["inventory_cap_exceeded"])
        self.assertFalse(r["publish_authorized"])

if __name__ == "__main__":
    unittest.main()
