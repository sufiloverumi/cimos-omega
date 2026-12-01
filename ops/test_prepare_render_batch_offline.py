#!/usr/bin/env python3
"""Offline fail-closed tests for bounded DAAS dispatch; no cloud calls."""
import unittest
import math
from datetime import datetime, timezone, timedelta
from unittest.mock import patch
from ops import prepare_render_batch_offline as prep

ITEM = {
    "content_id": "daas-tech-20261120-01", "channel": "DAAS-Tech",
    "script_path": "scripts/daas-tech-20261120-01.md",
    "source_urls": ["https://example.org/reference"],
    "script_editorial_approved": True, "visual_rights_verified": True,
    "render_attempts": 0, "status": "SCRIPT_APPROVED"
}
RESOURCES = {
    "verified_at": datetime.now(timezone.utc).isoformat(), "billing_month": datetime.now(timezone.utc).strftime("%Y-%m"),
    "net_billable_usd": 0, "remaining_included_compute_usd": 1,
    "remaining_storage_bytes": 10000000, "enforced_spending_limit_usd": 10,
    "next_job_estimated_compute_usd": 0.2, "next_job_estimated_storage_bytes": 2000000,
    "repository_jobs_reconciled": True
}
def selected():
    return {"selected": [{"content_id": ITEM["content_id"]}]}

class PrepareRenderTests(unittest.TestCase):
    def setUp(self):
        # stamp the resource snapshot when each test runs, not when the module is imported: a suite that starts on the
        # last day of a month and reaches this file after midnight UTC otherwise sees last month's billing_month (19 failures)
        now = datetime.now(timezone.utc)
        RESOURCES.update(verified_at=now.isoformat(), billing_month=now.strftime("%Y-%m"))

    def call(self, item=None, jobs=None, resources=None):
        manifest = {"items": [ITEM if item is None else item]}
        with patch.object(prep, "plan", return_value=selected()):
            return prep.prepare(manifest, [], [] if jobs is None else jobs,
                                RESOURCES if resources is None else resources)

    def test_dry_run_never_dispatches_or_publishes(self):
        result = self.call()
        self.assertTrue(result["dry_run"])
        self.assertFalse(result["cloud_job_triggered"])
        self.assertFalse(result["publishing_authorized"])
        self.assertEqual(result["inventory_cap"], 21)
        self.assertEqual(len(result["candidates"]), 1)
        self.assertEqual(result["candidates"][0]["action"], "MANUAL_DISPATCH_REVIEW")

    def test_unverified_repository_job_listing_blocks(self):
        with self.assertRaisesRegex(ValueError, "repository-wide"):
            self.call(resources={**RESOURCES, "repository_jobs_reconciled": False})
        with self.assertRaisesRegex(ValueError, "repository-wide"):
            self.call(resources={k: v for k, v in RESOURCES.items() if k != "repository_jobs_reconciled"})

    def test_malformed_job_snapshot_blocks(self):
        with self.assertRaisesRegex(ValueError, "Malformed"):
            self.call(jobs=[{"id": 123}])

    def test_active_jobs_block(self):
        for status in ("queued", "in_progress", "waiting", "pending", "requested"):
            with self.subTest(status=status), self.assertRaises(ValueError):
                self.call(jobs=[{"status": status}])

    def test_unverified_resources_block(self):
        for key, value in (
            ("verified_at", None), ("verified_at", (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat()),
            ("verified_at", (datetime.now(timezone.utc) + timedelta(hours=2)).isoformat()),
            ("billing_month", "2026-10"),
            ("net_billable_usd", 0.01), ("remaining_included_compute_usd", 0),
            ("remaining_storage_bytes", 0), ("enforced_spending_limit_usd", 11),
            ("next_job_estimated_compute_usd", None),
            ("next_job_estimated_compute_usd", 2),
            ("next_job_estimated_storage_bytes", None),
            ("next_job_estimated_storage_bytes", 20000000)
        ):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.call(resources={**RESOURCES, key: value})

    def test_nonfinite_and_boolean_resource_values_block(self):
        for key, value in (
            ("net_billable_usd", False),
            ("net_billable_usd", float("nan")),
            ("remaining_included_compute_usd", float("inf")),
            ("remaining_included_compute_usd", True),
            ("remaining_storage_bytes", True),
            ("enforced_spending_limit_usd", float("nan")),
            ("enforced_spending_limit_usd", -1),
            ("next_job_estimated_compute_usd", float("nan")),
            ("next_job_estimated_compute_usd", float("inf")),
            ("next_job_estimated_compute_usd", True),
            ("next_job_estimated_storage_bytes", True),
        ):
            with self.subTest(key=key, value=str(value)), self.assertRaises(ValueError):
                self.call(resources={**RESOURCES, key: value})

    def test_editorial_and_rights_block(self):
        for key in ("script_editorial_approved", "visual_rights_verified"):
            with self.subTest(key=key):
                result = self.call(item={**ITEM, key: False})
                self.assertEqual(result["candidates"], [])

    def test_missing_sources_and_script_block(self):
        for key, value in (("source_urls", []), ("script_path", "")):
            with self.subTest(key=key):
                self.assertEqual(self.call(item={**ITEM, key: value})["candidates"], [])

    def test_untrusted_source_urls_and_script_paths_block(self):
        for key, value in (("source_urls", "https://example.org"),
                           ("source_urls", ["http://example.org"]),
                           ("source_urls", ["https:///missing-host"]),
                           ("script_path", "../scripts/unsafe.md"),
                           ("script_path", "scripts/../unsafe.md"),
                           ("script_path", "scripts/not-markdown.txt")):
            with self.subTest(key=key, value=value):
                self.assertEqual(self.call(item={**ITEM, key: value})["candidates"], [])

    def test_delivered_media_and_invalid_attempts_block(self):
        for key, value in (("render_artifact_id", "14610328278"),
                           ("media_sha256", "a" * 64),
                           ("r2_public_url", "https://example.org/video.mp4"),
                           ("render_attempts", None), ("render_attempts", -1),
                           ("render_attempts", True), ("status", "RENDERED_REVIEW_REQUIRED")):
            with self.subTest(key=key, value=value):
                self.assertEqual(self.call(item={**ITEM, key: value})["candidates"], [])

    def test_retry_limit_blocks(self):
        self.assertEqual(self.call(item={**ITEM, "render_attempts": 2})["candidates"], [])

    def test_fixture_is_stamped_per_test_not_at_import(self):
        # regression for the 19 failures seen when a suite started on Nov 30 and reached this file after midnight UTC
        RESOURCES["billing_month"] = "1999-01"; self.setUp()
        self.assertEqual(RESOURCES["billing_month"], datetime.now(timezone.utc).strftime("%Y-%m"))

if __name__ == "__main__":
    unittest.main()
