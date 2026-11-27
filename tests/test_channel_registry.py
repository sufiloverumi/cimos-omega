import copy
import json
from pathlib import Path
import pytest
from cimos_control import channel_registry as cr

D = Path("omega-one/recovery-2026-11-27/channels")
REG = cr.load_registry(D / "six_channel_registry.json")


def test_shipped_registry_is_valid():
    assert cr.validate_registry(REG) == []


def test_two_distinct_slots_and_twelve_daily():
    assert all(len(c["slots_local"]) == 2 and len(set(c["slots_local"])) == 2 for c in REG["channels"])
    assert len(REG["channels"]) * REG["slots_per_channel"] == REG["daily_videos_target"] == 12


def test_luxury_and_tech_have_no_invented_youtube_id_and_are_not_publish_ready():
    for k in ("DAAS-LUXURY", "DAAS-TECH"):
        c = cr.channel(REG, k)
        assert c["youtube_channel_id"] is None and c["publish_ready"] is False
    assert all(cr.channel(REG, k)["publish_ready"] for k in ("DAAS-FINANCE", "DAAS-BUSINESS", "MONEY-SYSTEMS", "DAAS-FACTS"))


def test_ids_match_legacy_configs():
    for k, f in cr.LEGACY_FILES.items():
        assert json.loads(Path("config/channels", f).read_text())["expected_channel_id"] == cr.channel(REG, k)["youtube_channel_id"]


def test_legacy_configs_still_list_three_slots_and_are_untouched():
    assert set(cr.legacy_slot_report().values()) == {3}


@pytest.mark.parametrize("mutate,code", [
    (lambda r: r["channels"].pop(), "CHANNEL_SET_MISMATCH"),
    (lambda r: r["channels"][0].update(slots_local=["03:00"]), "NEED_TWO_DISTINCT_VALID_SLOTS"),
    (lambda r: r["channels"][0].update(slots_local=["03:00", "03:00"]), "NEED_TWO_DISTINCT_VALID_SLOTS"),
    (lambda r: r["channels"][0].update(slots_local=["03:00", "25:00"]), "NEED_TWO_DISTINCT_VALID_SLOTS"),
    (lambda r: r["channels"][0].update(slots_local=["03:00", "04:00"]), "SLOTS_LESS_THAN"),
    (lambda r: r["channels"][2].update(youtube_channel_id="UCshort"), "BAD_YOUTUBE_ID_FORMAT"),
    (lambda r: r["channels"][3].update(youtube_channel_id=r["channels"][2]["youtube_channel_id"]), "YOUTUBE_ID_SHARED_WITH"),
    (lambda r: r["channels"][0].update(publish_ready=True), "PUBLISH_READY_INCONSISTENT"),
    (lambda r: r.update(timezone="Mars/Base"), "BAD_TIMEZONE"),
    (lambda r: r.update(slots_per_channel=3), "TARGET_NOT_2_SLOTS"),
    (lambda r: r["channels"][1].update(id_prefix=r["channels"][0]["id_prefix"]), "BAD_OR_DUPLICATE_ID_PREFIX"),
])
def test_validator_catches_each_defect(mutate, code):
    r = copy.deepcopy(REG); mutate(r)
    assert any(code in p for p in cr.validate_registry(r))


def test_staged_luxury_tech_configs_match_legacy_schema_and_stay_out_of_config_dir():
    base = json.loads(Path("config/channels/daas-business.json").read_text())
    for f in ("daas-luxury.json", "daas-tech.json"):
        c = json.loads((D / f).read_text())
        assert set(c) == set(base) and c["expected_channel_id"] is None and c["activation_state"].startswith("DESIGN_ONLY")
        assert not Path("config/channels", f).exists()          # promotion is a deliberate human step
        assert c["quality"] == base["quality"]
    assert json.loads((D / "daas-luxury.json").read_text())["cadence_local"] == ["03:00", "15:00"]
