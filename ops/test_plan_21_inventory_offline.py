#!/usr/bin/env python3
"""Offline regression tests for the 21-video inventory planner; no provider writes."""
import copy
import datetime as dt
import json
import unittest
from pathlib import Path
from zoneinfo import ZoneInfo

from plan_21_inventory_offline import CHANNELS, CAP, plan

QUEUE = Path(__file__).with_name("daas-production-queue-v1.json")
NOW = dt.datetime(2026, 11, 23, 0, 41, tzinfo=ZoneInfo("America/Los_Angeles"))


class PlannerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.queue = json.loads(QUEUE.read_text(encoding="utf-8"))

    def test_exact_21_fifo_selection_and_42_reference_slots(self):
        result = plan(copy.deepcopy(self.queue), NOW)
        self.assertEqual(result["inventory_cap"], 21)
        self.assertEqual(len(result["selected_ids"]), 21)
        self.assertEqual(len(set(result["selected_ids"])), 21)
        self.assertEqual(len(result["slots_unverified"]), 42)
        for channel in CHANNELS:
            expected = [x["content_id"] for x in sorted(
                (x for x in self.queue["items"] if x["channel"] == channel),
                key=lambda x: x["sequence"])][:CAP[channel]]
            actual = [x for x in result["selected_ids"] if x in expected]
            self.assertEqual(actual, expected)
        self.assertEqual(result["authorized_for_publication"], [])

    def test_no_backlog_mutation(self):
        original = copy.deepcopy(self.queue)
        plan(self.queue, NOW)
        self.assertEqual(self.queue, original)

    def test_duplicate_identity_rejected(self):
        q = copy.deepcopy(self.queue)
        q["items"][1]["content_id"] = q["items"][0]["content_id"]
        with self.assertRaises(ValueError):
            plan(q, NOW)

    def test_channel_distribution_rejected(self):
        q = copy.deepcopy(self.queue)
        q["items"][0]["channel"] = "DAAS-Tech"
        with self.assertRaises(ValueError):
            plan(q, NOW)

    def test_premature_publish_flag_rejected(self):
        q = copy.deepcopy(self.queue)
        q["items"][0]["publish_authorized"] = True
        with self.assertRaises(ValueError):
            plan(q, NOW)

    def test_naive_clock_rejected(self):
        with self.assertRaises(ValueError):
            plan(copy.deepcopy(self.queue), dt.datetime(2026, 11, 23, 8, 0))

    def test_past_nine_am_excluded(self):
        now = dt.datetime(2026, 11, 23, 10, 0, tzinfo=ZoneInfo("America/Los_Angeles"))
        slots = plan(copy.deepcopy(self.queue), now)["slots_unverified"]
        # 7 days x 6 channels; today's 09:00 has passed, so the first slot is tomorrow and none is at or before `now`
        self.assertEqual(len(slots), 42)
        self.assertTrue(all(dt.datetime.fromisoformat(s["at"]) > now for s in slots))
        self.assertEqual(slots[0]["at"], "2026-11-24T09:00:00-08:00")


if __name__ == "__main__":
    unittest.main()
