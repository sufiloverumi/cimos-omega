#!/usr/bin/env python3
"""Fail-closed offline regression checks for DAAS render eligibility.

Run: python -m unittest discover -s ops -p 'test_render_manifest_contract_offline.py'
No cloud dispatch, billing, or publication is performed.
"""
import unittest
from render_manifest_contract_offline import contract

BASE = {
    "content_id": "daas-tech-20261120-01",
    "channel": "DAAS-Tech",
    "script_path": "scripts/daas-tech-20261120-01.md",
    "source_urls": ["https://fidoalliance.org/passkeys/"],
    "script_editorial_approved": True,
    "visual_rights_verified": True,
    "status": "SCRIPT_APPROVED",
    "render_attempts": 0,
}

class RenderContractTests(unittest.TestCase):
    def check_blocked(self, **changes):
        item = {**BASE, **changes}
        result = contract(item)
        self.assertFalse(result["eligible_for_dispatch_review"])
        self.assertFalse(result["cloud_job_triggered"])
        self.assertFalse(result["publishing_authorized"])
        return result["errors"]

    def test_eligible_does_not_dispatch(self):
        result = contract(BASE)
        self.assertTrue(result["eligible_for_dispatch_review"])
        self.assertFalse(result["cloud_job_triggered"])
        self.assertFalse(result["publishing_authorized"])
        self.assertEqual(result["render_spec"]["width"], 1080)
        self.assertEqual(result["render_spec"]["height"], 1920)
        self.assertEqual(result["render_spec"]["fps"], 30)

    def test_review_and_rights_gates(self):
        self.assertIn("script_editorial_approval_missing", self.check_blocked(script_editorial_approved=False))
        self.assertIn("visual_rights_verification_missing", self.check_blocked(visual_rights_verified=False))

    def test_research_and_draft_are_not_renderable(self):
        for status in ("RESEARCH_PENDING", "SCRIPT_DRAFT", "RENDERED_REVIEW_REQUIRED"):
            with self.subTest(status=status):
                self.assertIn("invalid_render_state", self.check_blocked(status=status))

    def test_existing_media_prevents_duplicate_render(self):
        for key in ("render_artifact_id", "media_sha256", "r2_public_url", "media_url"):
            with self.subTest(key=key):
                self.assertIn("existing_render_must_not_be_repeated", self.check_blocked(**{key: "already-exists"}))

    def test_attempt_limits(self):
        for value in (-1, 2, None, True, "0"):
            with self.subTest(value=value):
                self.assertIn("render_attempt_counter_missing_or_exceeded", self.check_blocked(render_attempts=value))

    def test_untrusted_sources_and_paths(self):
        self.assertIn("missing_or_invalid_source_urls", self.check_blocked(source_urls=["http://example.org"]))
        self.assertIn("missing_or_invalid_source_urls", self.check_blocked(source_urls=["https://user:pass@example.org"]))
        self.assertIn("invalid_script_path", self.check_blocked(script_path="scripts/../secrets.md"))

    def test_channel_and_identity_allowlist(self):
        self.assertIn("unauthorized_channel", self.check_blocked(channel="DAAS-Other"))
        self.assertIn("invalid_content_id", self.check_blocked(content_id="../oops"))

if __name__ == "__main__":
    unittest.main()
