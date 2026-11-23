#!/usr/bin/env python3
"""Offline regression coverage for active Buffer post identity safety."""
import datetime as dt
import unittest
from ops.reconcile_buffer_snapshot_offline import reconcile, CHANNELS

NOW = dt.datetime(2026, 11, 23, 14, 30, tzinfo=dt.timezone.utc)

def fixture():
    backlog = {"items": [{"content_id": f"cid-{i}", "channel": CHANNELS[i % 6]} for i in range(42)]}
    orgs = [{"channels": [], "posts": []}, {"channels": [], "posts": []}]
    for i, name in enumerate(CHANNELS):
        orgs[i // 3]["channels"].append({"id": f"channel-{i}", "name": name})
    return backlog, {"organizations": orgs}

class ActiveIdentityTests(unittest.TestCase):
    def test_missing_content_id_is_reported(self):
        backlog, snapshot = fixture()
        snapshot["organizations"][0]["posts"].append({
            "id": "post-1", "channelId": "channel-0", "status": "scheduled",
            "dueAt": "2026-11-24T17:00:00Z", "assets": []})
        result = reconcile(backlog, snapshot, NOW)
        self.assertTrue(any(x["reason"] == "active post missing authoritative content ID"
                            for x in result["issues"]))
        self.assertFalse(result["safe_to_dispatch"])

    def test_duplicate_active_content_id_is_reported(self):
        backlog, snapshot = fixture()
        for n in (1, 2):
            snapshot["organizations"][0]["posts"].append({
                "id": f"post-{n}", "channelId": "channel-0", "status": "scheduled",
                "content_id": "cid-0", "dueAt": f"2026-11-2{n+3}T17:00:00Z",
                "assets": []})
        result = reconcile(backlog, snapshot, NOW)
        self.assertTrue(any(x["reason"] == "duplicate active content ID"
                            for x in result["issues"]))

    def test_sent_history_does_not_count_as_active_duplicate(self):
        backlog, snapshot = fixture()
        for status, n in (("sent", 1), ("scheduled", 2)):
            snapshot["organizations"][0]["posts"].append({
                "id": f"post-{n}", "channelId": "channel-0", "status": status,
                "content_id": "cid-0", "dueAt": "2026-11-24T17:00:00Z",
                "assets": []})
        result = reconcile(backlog, snapshot, NOW)
        self.assertFalse(any(x["reason"] == "duplicate active content ID"
                             for x in result["issues"]))

if __name__ == "__main__":
    unittest.main()
