from pathlib import Path

import pytest

from cimos_control.project2_provider_ledger import (
    ProviderPublishEvidence,
    write_provider_evidence,
)


def _evidence(post_id="post-123", identity="ROYAL7_PAGE_ID"):
    return ProviderPublishEvidence(
        content_id="VN-004-AUTO",
        route_id="project2-royal7-facebook",
        provider="facebook",
        provider_identity=identity,
        provider_post_id=post_id,
        visibility="PUBLIC",
        provider_state="PROVIDER_VERIFIED",
        verified_at="2026-09-14T20:30:00Z",
        idempotent=True,
    )


def test_first_write_persists_and_identical_replay_is_idempotent(tmp_path: Path):
    first = write_provider_evidence(tmp_path, _evidence())
    second = write_provider_evidence(tmp_path, _evidence())
    assert first == "PROVIDER_VERIFIED"
    assert second == "ALREADY_PROVIDER_VERIFIED"
    path = tmp_path / "project2-royal7-facebook" / "VN-004-AUTO.json"
    assert path.exists()
    assert '"provider_post_id": "post-123"' in path.read_text()


def test_different_provider_post_for_same_content_route_is_collision(tmp_path: Path):
    write_provider_evidence(tmp_path, _evidence())
    with pytest.raises(ValueError, match="PROVIDER_POST_ID_COLLISION"):
        write_provider_evidence(tmp_path, _evidence(post_id="post-999"))


def test_provider_identity_change_for_same_content_route_is_collision(tmp_path: Path):
    write_provider_evidence(tmp_path, _evidence())
    with pytest.raises(ValueError, match="PROVIDER_IDENTITY_COLLISION"):
        write_provider_evidence(tmp_path, _evidence(identity="WRONG_PAGE"))


def test_non_verified_or_non_idempotent_evidence_is_rejected(tmp_path: Path):
    base = _evidence()
    with pytest.raises(ValueError, match="provider_state"):
        write_provider_evidence(tmp_path, ProviderPublishEvidence(**{**base.__dict__, "provider_state": "PENDING"}))
    with pytest.raises(ValueError, match="idempotent"):
        write_provider_evidence(tmp_path, ProviderPublishEvidence(**{**base.__dict__, "idempotent": False}))
