"""Duplicate topics, scripts and IDs can never reach main; batch-24 files stay in sync with their source."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cimos_control import content_dedupe as cd  # noqa: E402


def drafts():
    return {d["content_id"]: d for d in json.loads((ROOT / "ops/daas_42_script_drafts.json").read_text())["items"]}


class RepoAudit(unittest.TestCase):
    def test_no_duplicates_across_all_prepared_jobs(self):
        jobs = cd.load_jobs(ROOT)
        self.assertGreaterEqual(len(jobs), 43)
        self.assertEqual(cd.audit(jobs), [])

    def test_batch30_files_match_source_and_pass_editorial(self):
        # --check rebuilds in memory: job_spec, package, duplicate audit, word window and editorial-v1 AUTO_PASS (no warnings)
        r = subprocess.run([sys.executable, "omega-one/batch-30-2026-12-02/build_batch.py", "--check"], cwd=ROOT,
                           env={"PYTHONPATH": str(ROOT / "src"), "PATH": "/usr/bin:/bin"}, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        m = json.loads((ROOT / "omega-one/batch-30-2026-12-02/batch_30_jobs_manifest.json").read_text())
        keys = [i["channel_key"] for i in m["items"]]
        self.assertEqual({k: keys.count(k) for k in set(keys)}, {k: 4 for k in set(keys)})
        self.assertEqual(len(set(keys)), 6)
        self.assertEqual(len(set(keys[:6])), 6)
        self.assertFalse(m["publish_authorized"])

    def test_batch31_files_match_source_and_pass_editorial_and_growth(self):
        # --check also runs the growth-mode gates: hook/title/CTA lint, sameness, winner quota, viewer question
        r = subprocess.run([sys.executable, "omega-one/batch-31-2026-12-04/build_batch.py", "--check"], cwd=ROOT,
                           env={"PYTHONPATH": str(ROOT / "src"), "PATH": "/usr/bin:/bin"}, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        m = json.loads((ROOT / "omega-one/batch-31-2026-12-04/batch_31_jobs_manifest.json").read_text())
        keys = [i["channel_key"] for i in m["items"]]
        self.assertEqual(len(keys), 12)
        self.assertEqual(len(set(keys[:6])), 6)
        self.assertFalse(m["publish_authorized"])

    def test_batch24_files_match_source(self):
        r = subprocess.run([sys.executable, "omega-one/batch-24-2026-12-01/build_batch.py", "--check"], cwd=ROOT,
                           env={"PYTHONPATH": str(ROOT / "src"), "PATH": "/usr/bin:/bin"}, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_batch24_is_four_per_channel_and_channel_interleaved(self):
        m = json.loads((ROOT / "omega-one/batch-24-2026-12-01/batch_24_jobs_manifest.json").read_text())
        keys = [i["channel_key"] for i in m["items"]]
        self.assertEqual(len(keys), 24)
        self.assertEqual({k: keys.count(k) for k in set(keys)}, {k: 4 for k in set(keys)})
        self.assertEqual(len(set(keys[:6])), 6)      # first round touches every channel
        self.assertFalse(m["publish_authorized"])


class Detector(unittest.TestCase):
    def job(self, cid, key, title, script, query=""):
        return {"content_id": cid, "channel_key": key, "title": title, "script": script, "seo": {"primary_query": query}}

    def test_replaced_break_even_draft_is_flagged(self):
        jobs = cd.load_jobs(ROOT)
        d = drafts()["daas-business-20261120-04"]
        p = cd.find_duplicates(self.job("BIZ-X", "DAAS-BUSINESS", d["title"], d["script"]), jobs)
        self.assertTrue(any("TOPIC_COVERED_BY" in x and "BIZ-20261120-001" in x for x in p), p)

    def test_replaced_nominal_rate_draft_is_flagged_against_apr_apy(self):
        d = drafts()
        a = self.job("FIN-X", "DAAS-FINANCE", d["daas-finance-20261120-07"]["title"], d["daas-finance-20261120-07"]["script"])
        b = self.job("MON-X", "MONEY-SYSTEMS", d["the-money-systems-20261120-05"]["title"], d["the-money-systems-20261120-05"]["script"])
        self.assertTrue(any(x.startswith("SHARED_WORKED_FIGURE") for x in cd.find_duplicates(a, [b])))

    def test_exact_duplicates(self):
        s = "Why does ice float on water? " * 20
        a, b = self.job("FAC-1", "DAAS-FACTS", "Why ice floats", s), self.job("FAC-1", "DAAS-FACTS", "Why Ice Floats", s)
        p = cd.find_duplicates(a, [b])
        for tag in ("DUPLICATE_CONTENT_ID", "DUPLICATE_SCRIPT", "DUPLICATE_TITLE_ON_CHANNEL", "NEAR_DUPLICATE_SCRIPT"):
            self.assertTrue(any(x.startswith(tag) for x in p), (tag, p))

    def test_same_script_on_another_channel_is_flagged(self):
        s = "Soap molecules have a water loving head and an oil loving tail that trap grease in micelles. " * 8
        p = cd.find_duplicates(self.job("FAC-1", "DAAS-FACTS", "Soap", s), [self.job("TEC-1", "DAAS-TECH", "Cleaning", s)])
        self.assertTrue(any(x.startswith("DUPLICATE_SCRIPT") for x in p))

    def test_unrelated_jobs_pass(self):
        a = self.job("A", "DAAS-FACTS", "Why mirrors fog", "Warm humid air meets a cool mirror below the dew point.")
        b = self.job("B", "DAAS-TECH", "USB-C speeds", "A USB-C plug is a shape, not a speed or a power rating.")
        self.assertEqual(cd.find_duplicates(a, [b]), [])


if __name__ == "__main__":
    unittest.main()


class IntelligencePackage(unittest.TestCase):
    def test_every_batch24_job_carries_the_full_mandate_package(self):
        from cimos_control import content_intel as ci
        for f in sorted((ROOT / "omega-one/batch-24-2026-12-01/jobs").glob("*.json")):
            j = json.loads(f.read_text())
            self.assertEqual(ci.package_problems(j), [], f.name)

    def test_score_weights_sum_to_100_and_reject_partial_factors(self):
        from cimos_control import content_intel as ci
        self.assertEqual(sum(ci.WEIGHTS.values()), 100)
        self.assertEqual(ci.opportunity_score({k: 100 for k in ci.WEIGHTS}), 100.0)
        with self.assertRaises(ValueError):
            ci.opportunity_score({"audience_demand": 90})


class FrozenFindings(unittest.TestCase):
    def test_batch31_plan_check_uses_findings_frozen_at_build(self):
        # regenerating omega-one/growth_findings.json (daily growth loop) must not break an already-built batch
        src = (ROOT / "omega-one/batch-31-2026-12-04/build_batch.py").read_text(encoding="utf-8")
        self.assertIn('FINDINGS = HERE / "growth_findings_at_build.json"', src)
        self.assertNotIn('"omega-one/growth_findings.json"', src)
        self.assertIn("findings", json.loads((ROOT / "omega-one/batch-31-2026-12-04/growth_findings_at_build.json").read_text()))
