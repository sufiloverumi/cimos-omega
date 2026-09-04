import pytest

from cimos_control.producer_contract import ProducerDemand, ProducerState


def test_next_required_demand_parses():
    demand=ProducerDemand.from_dict({
        "demand_id":"DEM-CH001-20260904-001",
        "channel_key":"DAAS-CLIPS",
        "state":"NEXT_REQUIRED",
        "target_publish_slot":"08:30",
        "attempt":1,
    })
    assert demand.state is ProducerState.NEXT_REQUIRED
    assert demand.attempt==1


def test_non_next_required_demand_is_rejected_at_claim_boundary():
    with pytest.raises(ValueError, match="NEXT_REQUIRED"):
        ProducerDemand.from_dict({
            "demand_id":"DEM-1","channel_key":"DAAS-CLIPS",
            "state":"PUBLISHED","target_publish_slot":"08:30","attempt":1,
        })


def test_malformed_demand_fails_closed():
    with pytest.raises(ValueError):
        ProducerDemand.from_dict({"channel_key":"DAAS-CLIPS","state":"NEXT_REQUIRED"})
