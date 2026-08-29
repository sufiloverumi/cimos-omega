from dataclasses import FrozenInstanceError
from cimos_control.domain import ContentJob, ContentState, GraduationConfig


def test_new_content_job_starts_at_idea():
    job = ContentJob.new(pilot_id="pilot-1", channel_id="channel-1")
    assert job.state is ContentState.IDEA
    assert job.retry_count == 0
    assert job.content_id


def test_content_job_is_immutable():
    job = ContentJob.new(pilot_id="pilot-1", channel_id="channel-1")
    try:
        job.state = ContentState.PRODUCING
        raised = False
    except FrozenInstanceError:
        raised = True
    assert raised


def test_graduation_defaults_match_v1_policy():
    cfg = GraduationConfig()
    assert cfg.minimum_attempts == 20
    assert cfg.minimum_verified_rate == 0.95
    assert cfg.require_all_claimed_published_verified is True
