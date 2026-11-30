#!/usr/bin/env python3
"""Offline unit tests for DAAS queue admission; no network, media or billing."""
import copy
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("validator", ROOT / "validate_daas_queue.py")
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)

def fixture():
    return {"items": [
        {"content_id": f"{channel.lower().replace(' ', '-')}-{n}",
         "channel": channel, "sequence": n, "topic": "test topic",
         "status": "RESEARCH_PENDING", "publish_authorized": False}
        for channel in validator.CHANNELS for n in range(1, 8)
    ]}

class QueueAdmissionTests(unittest.TestCase):
    def test_baseline(self):
        self.assertEqual(validator.validate(fixture())[0], [])

    def test_duplicate_identity(self):
        data = fixture()
        data["items"][1]["content_id"] = data["items"][0]["content_id"]
        self.assertIn("duplicate content_id", validator.validate(data)[0])

    def test_unauthorized_publish(self):
        data = fixture()
        data["items"][0]["publish_authorized"] = True
        self.assertTrue(any("before editorial approval" in e for e in validator.validate(data)[0]))

    def test_approved_requires_media(self):
        data = fixture()
        data["items"][0]["status"] = "EDITORIAL_APPROVED"
        self.assertTrue(any("verified media hash" in e for e in validator.validate(data)[0]))

    def test_scheduled_requires_provider(self):
        data = fixture()
        data["items"][0].update(status="SCHEDULED", media_sha256="a"*64,
                                 public_mp4_url="https://example.org/verified.mp4")
        self.assertTrue(any("provider confirmation" in e for e in validator.validate(data)[0]))

    def test_published_requires_provider_and_url(self):
        data = fixture()
        data["items"][0].update(status="PUBLISHED", media_sha256="a"*64,
                                 public_mp4_url="https://example.org/verified.mp4")
        self.assertTrue(any("publication URL" in e for e in validator.validate(data)[0]))

    def test_rendered_candidate_requires_media_evidence(self):
        data = fixture()
        data["items"][0]["status"] = "RENDERED_REVIEW_REQUIRED"
        errors, _, _ = validator.validate(data)
        self.assertTrue(any("verified media hash and URL" in e for e in errors))

    def test_21_cap(self):
        data = fixture()
        for item in data["items"][:22]:
            item["status"] = "RENDERED_REVIEW_REQUIRED"
        self.assertIn("21-item concurrent inventory cap exceeded", validator.validate(data)[0])

    def test_published_not_counted_as_outstanding(self):
        data = fixture()
        data["items"][0].update(status="PUBLISHED", media_sha256="a"*64,
                                 public_mp4_url="https://example.org/verified.mp4",
                                 provider_post_id="provider-1",
                                 publication_url="https://youtube.com/shorts/test")
        self.assertEqual(len(validator.validate(data)[2]), 0)

    def test_duplicate_media_hash(self):
        data = fixture()
        for item in data["items"][:2]:
            item.update(status="EDITORIAL_APPROVED", media_sha256="a"*64,
                        public_mp4_url="https://example.org/verified.mp4")
        self.assertTrue(any("duplicate media hash" in e for e in validator.validate(data)[0]))

    def test_duplicate_provider_id(self):
        data = fixture()
        for item in data["items"][:2]:
            item.update(status="SCHEDULED", media_sha256=item["content_id"].encode().hex().ljust(64, "0")[:64],
                        public_mp4_url="https://example.org/verified.mp4",
                        provider_post_id="same-id", scheduled_at="2026-11-21T17:00:00Z",
                        publish_authorized=True)
        self.assertTrue(any("duplicate provider post ID" in e for e in validator.validate(data)[0]))

    def test_scheduled_requires_editorial_authorization(self):
        data = fixture()
        data["items"][0].update(status="SCHEDULED", media_sha256="a"*64,
                                 public_mp4_url="https://example.org/verified.mp4",
                                 provider_post_id="provider-1", scheduled_at="2026-11-21T17:00:00Z")
        self.assertTrue(any("without editorial publish authorization" in e for e in validator.validate(data)[0]))

    def test_fifo_blocks_later_approved_before_first(self):
        data = fixture()
        later = data["items"][1]
        later.update(status="EDITORIAL_APPROVED", media_sha256="b"*64,
                     public_mp4_url="https://example.org/second.mp4",
                     publish_authorized=True)
        self.assertTrue(any("FIFO admission blocked" in e for e in validator.validate(data)[0]))

    def test_fifo_allows_later_after_predecessor_published(self):
        data = fixture()
        first, second = data["items"][:2]
        first.update(status="PUBLISHED", media_sha256="a"*64,
                     public_mp4_url="https://example.org/first.mp4",
                     publish_authorized=True, provider_post_id="post-1",
                     publication_url="https://youtube.com/shorts/first")
        second.update(status="EDITORIAL_APPROVED", media_sha256="b"*64,
                      public_mp4_url="https://example.org/second.mp4",
                      publish_authorized=True)
        self.assertFalse(any("FIFO admission blocked" in e for e in validator.validate(data)[0]))

    def test_rendering_counts_toward_inventory_cap(self):
        data = fixture()
        for item in data["items"][:21]:
            item["status"] = "RENDERED_REVIEW_REQUIRED"
        data["items"][21]["status"] = "RENDERING"
        errors, _, active = validator.validate(data)
        self.assertIn("21-item concurrent inventory cap exceeded", errors)
        self.assertEqual(len(active), 22)

    def test_editorial_approved_requires_authorization(self):
        data = fixture()
        data["items"][0].update(status="EDITORIAL_APPROVED", media_sha256="a"*64,
                                public_mp4_url="https://example.org/first.mp4")
        self.assertTrue(any("without editorial publish authorization" in e
                            for e in validator.validate(data)[0]))

    def test_duplicate_rendered_media_hash(self):
        data = fixture()
        for item in (data["items"][0], data["items"][7]):
            item.update(status="RENDERED_REVIEW_REQUIRED", media_sha256="a"*64,
                        public_mp4_url="https://example.org/first.mp4")
        self.assertTrue(any("duplicate media hash" in e
                            for e in validator.validate(data)[0]))

    def test_planner_fails_closed_without_external_job_reconciliation(self):
        spec = importlib.util.spec_from_file_location("planner", ROOT / "plan_next_render.py")
        planner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(planner)
        result = planner.plan(fixture(), verified_budget=True, verified_storage=True)
        self.assertFalse(result["admitted"])
        self.assertEqual(result["reason"], "github_inflight_jobs_not_reconciled")

    def test_planner_rejects_unverified_live_resources(self):
        spec = importlib.util.spec_from_file_location("planner", ROOT / "plan_next_render.py")
        planner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(planner)
        result = planner.plan(fixture(), external_jobs_reconciled=True)
        self.assertFalse(result["admitted"])
        self.assertEqual(result["reason"], "live_compute_and_storage_verification_required")

    def test_planner_rejects_active_external_render(self):
        spec = importlib.util.spec_from_file_location("planner", ROOT / "plan_next_render.py")
        planner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(planner)
        result = planner.plan(fixture(), verified_budget=True, verified_storage=True,
                              external_jobs_reconciled=True, external_render_active=True)
        self.assertFalse(result["admitted"])
        self.assertEqual(result["reason"], "external_render_already_in_flight")

    def test_planner_rejects_placeholder_script_even_with_verified_paths(self):
        import tempfile
        spec = importlib.util.spec_from_file_location("planner", ROOT / "plan_next_render.py")
        planner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(planner)
        data = fixture()
        item = data["items"][0]
        item.update(status="RENDER_READY", script_path="script.txt",
                    source_evidence_path="sources.txt", render_assets_verified=True,
                    commercial_rights_verified=True)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "script.txt").write_text("This is a placeholder script.", encoding="utf-8")
            (root / "sources.txt").write_text("https://example.org/source", encoding="utf-8")
            result = planner.plan(data, verified_budget=True, verified_storage=True,
                                  repo_root=root, external_jobs_reconciled=True)
        self.assertEqual(result["reason"], "fifo_script_not_substantive")
        self.assertFalse(result["admitted"])

    def test_planner_admits_substantive_script_only_after_all_gates(self):
        import tempfile
        spec = importlib.util.spec_from_file_location("planner", ROOT / "plan_next_render.py")
        planner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(planner)
        data = fixture()
        item = data["items"][0]
        item.update(status="RENDER_READY", script_path="script.txt",
                    source_evidence_path="sources.txt", render_assets_verified=True,
                    commercial_rights_verified=True)
        narration = ("Watch movements store energy in a mainspring and release it "
                     "through an escapement that regulates oscillations. Different "
                     "components influence accuracy, service intervals, materials, "
                     "water resistance, maintenance, reliability, wear, friction, "
                     "temperature, balance, amplitude, jewels, lubrication, gears, "
                     "hands, dial, crown, case, rotor, power reserve, precision, "
                     "craftsmanship, assembly, calibration, testing, and repair. ")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "script.txt").write_text(narration * 2, encoding="utf-8")
            (root / "sources.txt").write_text("https://example.org/source", encoding="utf-8")
            result = planner.plan(data, verified_budget=True, verified_storage=True,
                                  repo_root=root, external_jobs_reconciled=True)
        self.assertTrue(result["admitted"], result)
        self.assertEqual(result["content_id"], item["content_id"])
        self.assertFalse(result["render_triggered"])

if __name__ == "__main__":
    unittest.main()
