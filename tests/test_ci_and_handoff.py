from pathlib import Path

import yaml

PILOT = Path(".github/workflows/omega-pilot.yml"); P = yaml.safe_load(PILOT.read_text()); PT = PILOT.read_text()
CI = Path(".github/workflows/ci-verify.yml"); C = yaml.safe_load(CI.read_text()); CT = CI.read_text()
RENDER = yaml.safe_load(Path(".github/workflows/omega-render-requests.yml").read_text())


def test_deliver_accepts_render_route_artifacts_and_checks_the_content_id():
    assert "content_id" in P[True]["workflow_dispatch"]["inputs"]
    assert 'produced-$CONTENT_ID-$PRODUCE_RUN_ID' in PT and 'produced-$PRODUCE_RUN_ID"' in PT   # both routes
    assert "^[A-Z]{3}-[0-9]{8}-[0-9]{3}$" in PT and "r['content_id']==os.environ['CONTENT_ID']" in PT
    assert len(P[True]["workflow_dispatch"]["inputs"]) <= 10


def test_one_active_render_across_both_render_workflows():
    assert P["jobs"]["produce"]["concurrency"]["group"] == RENDER["concurrency"]["group"] == "omega-render"
    assert P["jobs"]["produce"]["concurrency"]["cancel-in-progress"] is False


def test_ci_runs_only_on_deliberate_verify_branches_read_only_without_secrets():
    assert C[True] == {"push": {"branches": ["ci/verify/**"]}}
    assert C["permissions"] == {"contents": "read"} and "secrets." not in CT
    for w in ("kokoro", "R2_", "BUFFER", "produce_one", "workflow_dispatch", "pull_request", "schedule"):
        assert w not in CT.split("jobs:")[1], w
    assert C["jobs"]["test"]["timeout-minutes"] <= 20


def test_ci_asserts_head_is_the_commit_named_in_the_branch_and_runs_full_suite():
    run = " ".join(s.get("run", "") for s in C["jobs"]["test"]["steps"])
    assert 'git rev-parse HEAD' in run and '"$head" == "$want"*' in run and "^[0-9a-f]{7,40}$" in run
    assert "python -m pytest -q" in run and "-k " not in run and "--deselect" not in run


def test_ci_installs_ffmpeg_through_the_bounded_cached_script():
    run = " ".join(s.get("run", "") for s in C["jobs"]["test"]["steps"])
    assert 'FFMPEG_PKGS="ffmpeg fonts-dejavu-core" bash ops/ci/install_ffmpeg.sh' in run and "apt-get install" not in run
    assert any(s.get("uses", "").startswith("actions/cache") for s in C["jobs"]["test"]["steps"])
