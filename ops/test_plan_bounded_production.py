#!/usr/bin/env python3
"""Offline regression tests for the bounded DAAS planner; no cloud actions."""
import unittest
from ops.plan_bounded_production import plan

CHANNELS = ["DAAS-Tech", "DAAS-Luxury", "DAAS-Finance",
            "DAAS-Business", "The Money Systems", "DAAS-Facts"]
QUOTAS = [5, 5, 5, 2, 2, 2]

def manifest():
    return {"items": [
        {"content_id": f"{channel}-{i}", "channel": channel, "sequence": i,
         "status": "SCRIPT_APPROVED", "publish_authorized": False}
        for channel in CHANNELS for i in range(1, 8)
    ]}

class PlannerTests(unittest.TestCase):
    def test_21_cap_and_fifo(self):
        result = plan(manifest(), [])
        self.assertEqual(len(result["selected"]), 21)
        self.assertEqual(result["remaining_capacity_after_selection"], 0)
        for channel, quota in zip(CHANNELS, QUOTAS):
            ids = [x["content_id"] for x in result["selected"] if x["channel"] == channel]
            self.assertEqual(ids, [f"{channel}-{i}" for i in range(1, quota + 1)])
        self.assertFalse(result["render_triggered"])
        self.assertFalse(result["publish_triggered"])

    def test_no_unapproved_publish(self):
        m = manifest()
        m["items"][0]["publish_authorized"] = True
        with self.assertRaises(ValueError):
            plan(m, [])

    def test_unknown_active_identity_fails_closed(self):
        with self.assertRaises(ValueError):
            plan(manifest(), [{"status": "scheduled", "content_id": "alien",
                                "media_sha256": "a" * 64, "channel": "DAAS-Tech"}])

    def test_duplicate_active_hash_fails_closed(self):
        posts = [{"status": "scheduled", "content_id": f"DAAS-Tech-{i}",
                  "media_sha256": "a" * 64, "channel": "DAAS-Tech"} for i in (1, 2)]
        with self.assertRaises(ValueError):
            plan(manifest(), posts)

    def test_existing_outstanding_respects_cap(self):
        m = manifest()
        for item in m["items"][:20]:
            item["status"] = "RENDERED_REVIEW_REQUIRED"
        result = plan(m, [])
        self.assertLessEqual(len(result["selected"]), 1)
        self.assertEqual(result["existing_outstanding"], 20)

if __name__ == "__main__":
    unittest.main()
