from pathlib import Path
import yaml

WF = Path("omega-one/recovery-2026-11-27/cloud/produce-one.workflow.yml")
DOC = yaml.safe_load(WF.read_text())
ON = DOC.get(True, DOC.get("on"))


def test_not_registered_with_github():
    assert not Path(".github/workflows/produce-one.yml").exists() and ".github" not in WF.parts


def test_manual_dispatch_only():
    assert set(ON) == {"workflow_dispatch"}


def test_read_only_default_permissions_and_concurrency():
    assert DOC["permissions"] == {"contents": "read"} and DOC["concurrency"]["cancel-in-progress"] is False


def test_secrets_only_in_deliver_job():
    produce, deliver = DOC["jobs"]["produce"], DOC["jobs"]["deliver"]
    assert "secrets." not in yaml.safe_dump(produce)
    assert "secrets.R2_ACCESS_KEY_ID" in yaml.safe_dump(deliver)


def test_timeouts_set():
    assert DOC["jobs"]["produce"]["timeout-minutes"] <= 25 and DOC["jobs"]["deliver"]["timeout-minutes"] <= 10


def test_inputs_never_interpolated_inside_shell_scripts():
    for job in DOC["jobs"].values():
        for step in job["steps"]:
            assert "${{" not in step.get("run", ""), step["name"]


def test_short_artifact_retention_to_protect_storage_quota():
    ups = [s for s in DOC["jobs"]["produce"]["steps"] if "upload-artifact" in s.get("uses", "")]
    assert ups and all(s["with"]["retention-days"] <= 2 for s in ups)


def test_no_publish_step_anywhere():
    text = WF.read_text().lower()
    assert "createpost" not in text and "buffer" not in text and "youtube.googleapis" not in text
