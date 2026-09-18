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
