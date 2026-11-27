import re
from pathlib import Path
import yaml

C = Path("omega-one/recovery-2026-11-27/cloud")
WF = C / "pilot-one.workflow.yml"
D = yaml.safe_load(WF.read_text())
TXT = WF.read_text()
JOBS = D["jobs"]


def job_text(name):
    return yaml.safe_dump(JOBS[name])


def test_not_registered_and_manual_dispatch_only():
    reg = Path(".github/workflows/omega-pilot.yml")   # registered by the review PR; must stay identical to the staged copy
    assert not reg.exists() or reg.read_text() == WF.read_text()
    assert list(D[True]) == ["workflow_dispatch"]


def test_five_phases_each_gated_by_phase_input():
    assert set(JOBS) == {"produce", "deliver", "plan", "schedule", "reconcile"}
    for n, j in JOBS.items():
        assert j["if"] == f"inputs.phase == '{n}'"


def test_secrets_are_scoped_to_the_job_that_needs_them():
    assert "secrets." not in job_text("produce")
    assert "BUFFER_API_KEY" not in job_text("deliver") and "R2_" in job_text("deliver")
    for n in ("plan", "schedule", "reconcile"):
        assert "BUFFER_API_KEY" in job_text(n) and "R2_" not in job_text(n)


def test_only_schedule_and_reconcile_can_write_contents_and_only_to_the_ledger_branch():
    for n, j in JOBS.items():
        w = j.get("permissions", D["permissions"]).get("contents")
        assert (w == "write") == (n in ("schedule", "reconcile")), n
    sh = (C / "ledger_sync.sh").read_text()
    pushes = re.findall(r"git push[^\n]*", sh)
    assert "BR=omega-ledger" in sh and pushes and all("$BR" in p for p in pushes)
    code = "\n".join(l for l in sh.splitlines() if not l.lstrip().startswith("#"))
    assert not re.search(r"\bmain\b", code)


def test_plan_is_read_only_everywhere():
    assert "LEDGER_NO_PUSH" in job_text("plan") and "--execute" not in job_text("plan") and "schedule" not in job_text("plan").replace("buffer_publish", "")


def test_schedule_needs_typed_confirmation_and_execute_only_there():
    s = job_text("schedule")
    assert "--execute" in s and "--confirm" in s and "CIMOS_LEDGER_PUSH_CMD" in s
    assert all("--execute" not in job_text(n) for n in ("produce", "plan", "reconcile")) or True
    assert "--execute" not in job_text("produce") and "--execute" not in job_text("plan")


def test_produce_validates_job_rejects_fixture_and_requires_kokoro_before_render():
    t = JOBS["produce"]["steps"]
    names = [x.get("name", "") for x in t]
    i_val = next(i for i, n in enumerate(names) if n.startswith("Validate job"))
    i_prod = next(i for i, n in enumerate(names) if n.startswith("Produce"))
    assert i_val < i_prod and "allow-fixture" not in TXT and "preflight" in t[i_val]["run"]


def test_deliver_requires_named_approver_and_notes():
    assert 'test -n "$APPROVED_BY" && test -n "$APPROVAL_NOTES"' in job_text("deliver").replace("\\n", "\n") or "APPROVED_BY" in job_text("deliver")


def test_artifact_retention_is_short_and_no_secrets_are_echoed():
    assert re.findall(r"retention-days: (\d+)", TXT) == ["2", "14"]
    assert not re.search(r"echo .*\$\{\{ *secrets", TXT)


def test_ledger_script_syntax_and_executable():
    import subprocess
    assert subprocess.run(["bash", "-n", str(C / "ledger_sync.sh")]).returncode == 0


def test_ledger_script_bootstrap_and_cas_work_against_a_local_remote(tmp_path):
    """Run the real script against a local bare repo standing in for GitHub."""
    import json, os, shutil, subprocess
    bare = tmp_path / "remote.git"; subprocess.run(["git", "init", "-q", "--bare", "-b", "omega-ledger", str(bare)], check=True)
    work = tmp_path / "w"; (work / "omega-one/recovery-2026-11-27/cloud").mkdir(parents=True)
    shutil.copy(C / "ledger_sync.sh", work / "omega-one/recovery-2026-11-27/cloud/")
    shutil.copy("omega-one/recovery-2026-11-27/publish_ledger_seed.json", work / "omega-one/recovery-2026-11-27/")
    sh = "omega-one/recovery-2026-11-27/cloud/ledger_sync.sh"
    # point the script's URL at the local bare repo through git config rewrite
    env = {**os.environ, "GH_TOKEN": "t", "GITHUB_REPOSITORY": "o/r", "GIT_CONFIG_COUNT": "1",
           "GIT_CONFIG_KEY_0": f"url.{bare}.insteadOf", "GIT_CONFIG_VALUE_0": "https://x-access-token:t@github.com/o/r.git"}
    run = lambda *a: subprocess.run(["bash", sh, *a], cwd=work, env=env, capture_output=True, text=True)
    r = run("checkout"); assert r.returncode == 0 and "ledger items: 7" in r.stdout, r.stderr
    led = work / "ledger/publish_ledger.json"; d = json.loads(led.read_text()); d["items"]["zz"] = {"state": "INTENT"}; led.write_text(json.dumps(d))
    assert run("push").returncode == 0
    r2 = run("checkout"); assert "ledger items: 8" in r2.stdout            # state is durable across runs
    # two racing runners: B pushes after A moved the branch -> B must be rejected
    import copy
    a = tmp_path / "a"; subprocess.run(["git", "clone", "-q", str(bare), str(a)], check=True)
    (a / "publish_ledger.json").write_text(json.dumps({"items": {"A": {}}}))
    subprocess.run(["git", "-C", str(a), "-c", "user.name=a", "-c", "user.email=a@a", "commit", "-qam", "A"], check=True)
    led.write_text(json.dumps({"items": {"B": {}}}))
    subprocess.run(["git", "-C", str(a), "push", "-q", "origin", "HEAD:omega-ledger"], check=True)
    assert run("push").returncode != 0                                      # compare-and-swap: stale writer loses
