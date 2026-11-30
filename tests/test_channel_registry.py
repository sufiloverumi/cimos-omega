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


def test_all_six_channels_publish_ready_and_luxury_tech_ids_recorded():
    assert all(c["publish_ready"] for c in REG["channels"])
    assert cr.channel(REG, "DAAS-LUXURY")["youtube_channel_id"] == "UC8ZLJvp0IZEqDSXn4HSnd9A" and cr.channel(REG, "DAAS-LUXURY")["buffer_channel_id"] == "6af24d0962b70b94b0d7a8aa"
    assert cr.channel(REG, "DAAS-TECH")["youtube_channel_id"] == "UCUameOFTqAg_kS7bfxrRvVg" and cr.channel(REG, "DAAS-TECH")["buffer_channel_id"] == "6af24d2e62b70b94b0d7a9b4"


def test_slots_match_owner_proposal():
    got = {c["channel_key"]: c["slots_local"] for c in REG["channels"]}
    assert got == {"DAAS-LUXURY": ["03:00", "15:00"], "DAAS-TECH": ["06:00", "18:00"], "DAAS-FINANCE": ["09:00", "21:00"], "DAAS-BUSINESS": ["10:00", "22:00"], "MONEY-SYSTEMS": ["00:00", "12:00"], "DAAS-FACTS": ["01:00", "13:00"]}


def test_bad_buffer_id_caught():
    r = copy.deepcopy(REG); r["channels"][0]["buffer_channel_id"] = "xyz"
    assert any("BAD_BUFFER_CHANNEL_ID_FORMAT" in p for p in cr.validate_registry(r))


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
    (lambda r: r["channels"][0].update(publish_ready=False), "PUBLISH_READY_INCONSISTENT"),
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
        assert set(c) == set(base) | {"buffer_channel_id"} and c["expected_channel_id"] and c["activation_state"].startswith("DESIGN_ONLY")
        assert not Path("config/channels", f).exists()          # promotion is a deliberate human step
        assert c["quality"] == base["quality"]
    assert json.loads((D / "daas-luxury.json").read_text())["cadence_local"] == ["03:00", "15:00"]
