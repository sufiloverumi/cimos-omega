import pytest
from cimos_control.domain import ContentJob, ContentState
from cimos_control.state_machine import InvalidTransition, StateMachine

def test_valid_idea_to_producing_transition():
    job=ContentJob.new('pilot-1','channel-1')
    updated,t=StateMachine().transition(job,ContentState.PRODUCING,'orchestrator','ev','corr')
    assert updated.state is ContentState.PRODUCING
    assert t.from_state is ContentState.IDEA

def test_invalid_idea_to_public_verified_is_rejected():
    with pytest.raises(InvalidTransition):
        StateMachine().transition(ContentJob.new('p','c'),ContentState.PUBLIC_VERIFIED,'publisher','claim','corr')
