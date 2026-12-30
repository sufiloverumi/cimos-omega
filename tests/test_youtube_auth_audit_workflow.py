from pathlib import Path


def test_auth_audit_maps_all_publisher_credential_routes():
    publisher = Path(".github/workflows/direct-youtube-publish.yml").read_text()
    audit = Path(".github/workflows/youtube-authorization-audit.yml").read_text()
    for line in publisher.splitlines():
        if line.strip().startswith("REFRESH_") and "secrets.YT_REFRESH_" in line:
            assert line.strip() in audit
    assert "config/channels" in audit
    assert "videos?part=" not in audit
    assert "channels?part=id&mine=true" in audit


def test_audit_exercises_staged_routes_and_separates_read_from_upload(tmp_path, monkeypatch):
    import io
    import json
    import shutil
    import urllib.request
    import yaml

    source = Path(".github/workflows/youtube-authorization-audit.yml").read_text()
    job = yaml.safe_load(source)["jobs"]["audit"]
    assert job["if"] == "github.ref == 'refs/heads/main'"
    assert all("REFRESH_DAAS_" + name in job["env"] for name in ("TECH","LUXURY"))
    code = job["steps"][1]["run"].split("\n", 1)[1].rsplit("\nPY", 1)[0]
    staged = Path("omega-one/recovery-2026-11-27/channels")
    shutil.copytree(staged, tmp_path/staged)
    shutil.copytree("config/channels", tmp_path/"config/channels")
    monkeypatch.chdir(tmp_path)
    Path("ops").mkdir()
    for key in job["env"]:
        monkeypatch.setenv(key, "fixture" if key in ("YT_CLIENT_ID","YT_CLIENT_SECRET","REFRESH_DAAS_TECH","REFRESH_DAAS_LUXURY") else "")
    monkeypatch.setenv("GITHUB_SHA","fixture-sha")
    tech = json.loads((staged/"daas-tech.json").read_text())["expected_channel_id"]
    luxury = json.loads((staged/"daas-luxury.json").read_text())["expected_channel_id"]
    grant = "https://www.googleapis.com/auth/youtube.upload"
    def simulate(channel, scope):
        def open_fake(req, timeout):
            if req.full_url == "https://oauth2.googleapis.com/token":
                return io.BytesIO(json.dumps(dict(scope=scope,access_token="hidden")).encode())
            assert req.get_method() == "GET"
            assert req.full_url == "https://www.googleapis.com/youtube/v3/channels?part=id&mine=true"
            return io.BytesIO(json.dumps(dict(items=[dict(id=channel)])).encode())
        monkeypatch.setattr(urllib.request,"urlopen",open_fake)
        exec(compile(code,"audit","exec"),{})
        report = Path("ops/youtube_auth_audit.json").read_text()
        assert "hidden" not in report
        return {x["channel_key"]:x for x in json.loads(report)["results"]}
    rows = simulate(tech, grant)
    assert rows["DAAS-TECH"]["audit_only"] and rows["DAAS-TECH"]["upload_grant_verified"]
    assert rows["DAAS-LUXURY"]["reason"] == "CHANNEL_ID_MISMATCH"
    assert simulate(luxury, grant.replace("upload","readonly"))["DAAS-LUXURY"]["reason"] == "UPLOAD_SCOPE_UNCONFIRMED"
    assert not simulate(tech, "")["DAAS-TECH"]["upload_grant_verified"]
