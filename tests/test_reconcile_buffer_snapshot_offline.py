#!/usr/bin/env python3
"""Offline regression tests for the fail-closed Buffer reconciliation gate."""
import datetime as dt
import unittest
from copy import deepcopy
from zoneinfo import ZoneInfo
from ops.reconcile_buffer_snapshot_offline import reconcile, CHANNELS

NOW = dt.datetime(2026, 11, 23, 4, 33, tzinfo=ZoneInfo("America/Los_Angeles"))

def fixtures():
    backlog = {"items": [{"content_id": f"item-{i:02d}", "channel": CHANNELS[i // 7]}
                         for i in range(42)]}
    orgs = [
        {"channels": [{"id": f"channel-{i}", "name": CHANNELS[i]} for i in range(3)], "posts": []},
        {"channels": [{"id": f"channel-{i}", "name": CHANNELS[i]} for i in range(3, 6)], "posts": []},
    ]
    return backlog, {"organizations": orgs}

class BufferReconciliationTests(unittest.TestCase):
    def test_empty_queues_are_not_approved(self):
        backlog, snapshot = fixtures()
        result = reconcile(backlog, snapshot, NOW)
        self.assertEqual(result["confirmed_slots"], 0)
        self.assertEqual(result["total_reference_slots"], 42)
        self.assertFalse(result["safe_to_dispatch"])

    def test_missing_organization_fails_closed(self):
        backlog, snapshot = fixtures()
        snapshot["organizations"].pop()
        with self.assertRaises(ValueError):
            reconcile(backlog, snapshot, NOW)

    def test_duplicate_provider_post_id_fails_closed(self):
        backlog, snapshot = fixtures()
        post = {"id": "same-id", "channelId": "channel-0", "status": "draft"}
        snapshot["organizations"][0]["posts"] = [post, deepcopy(post)]
        with self.assertRaises(ValueError):
            reconcile(backlog, snapshot, NOW)

    def test_duplicate_media_source_detected(self):
        backlog, snapshot = fixtures()
        snapshot["organizations"][0]["posts"] = [
            {"id": str(i), "channelId": "channel-0", "status": "draft",
             "assets": [{"source": "https://example.org/same.mp4"}]} for i in (1, 2)]
        result = reconcile(backlog, snapshot, NOW)
        self.assertTrue(any(issue["reason"] == "duplicate source" for issue in result["issues"]))
        self.assertFalse(result["safe_to_dispatch"])

    def test_unknown_content_identity_detected(self):
        backlog, snapshot = fixtures()
        snapshot["organizations"][0]["posts"] = [
            {"id": "post-1", "channelId": "channel-0", "status": "draft",
             "content_id": "invented"}]
        result = reconcile(backlog, snapshot, NOW)
        self.assertTrue(any("content ID" in issue["reason"] for issue in result["issues"]))

    def test_future_9am_slot_coverage(self):
        backlog, snapshot = fixtures()
        snapshot["organizations"][0]["posts"] = [
            {"id": "post-1", "channelId": "channel-0", "status": "scheduled",
             "dueAt": "2026-11-23T17:00:00Z", "content_id": "item-00"}]
        result = reconcile(backlog, snapshot, NOW)
        self.assertEqual(result["confirmed_slots"], 1)
        self.assertFalse(result["safe_to_dispatch"])

if __name__ == "__main__":
    unittest.main()
