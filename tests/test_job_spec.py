import copy
import json
from pathlib import Path
import pytest
from cimos_control import channel_registry as cr
from cimos_control import job_spec as js

REG = cr.load_registry(js.REGISTRY)
FIX = {p.stem: json.loads(p.read_text()) for p in Path("tests/fixtures/jobs").glob("*.json")}
CHANNELS = ["daas-business", "money-systems", "daas-finance", "daas-facts", "daas-tech", "daas-luxury"]


def check(job, **kw):
    return js.validate_job(job, REG, allow_fixture=kw.pop("allow_fixture", True), **kw)


def test_exactly_one_fixture_per_channel_and_all_cover_the_registry():
    assert sorted(FIX) == sorted(CHANNELS)
    assert {f["channel_key"] for f in FIX.values()} == set(cr.REQUIRED)


@pytest.mark.parametrize("name", CHANNELS)
def test_each_channel_fixture_is_complete_and_valid(name):
    j = FIX[name]
    assert check(j) == []
    assert len(j["scenes"]) == 7 and len(j["sources"]) >= 2 and j["seo"]["primary_query"]
    assert j["content_id"].startswith(cr.channel(REG, j["channel_key"])["id_prefix"] + "-")


def test_fixtures_are_blocked_from_production_runs():
    assert "FIXTURE_JOB_NOT_ALLOWED_IN_PRODUCTION" in check(FIX["daas-tech"], allow_fixture=False)


def test_all_six_content_ids_scripts_and_titles_are_unique():
    assert len({f["content_id"] for f in FIX.values()}) == 6 and len({js.script_hash(f["script"]) for f in FIX.values()}) == 6
    assert len({f["title"] for f in FIX.values()}) == 6


@pytest.mark.parametrize("mutate,code", [
    (lambda j: j.update(schema_version=2), "SCHEMA_VERSION"),
    (lambda j: j.update(channel_key="DAAS-SIDE-HUSTLES"), "UNKNOWN_CHANNEL"),
    (lambda j: j.update(content_id="FIN-20261128-001"), "CONTENT_ID_FORMAT_OR_PREFIX"),
    (lambda j: j.update(content_id="bad"), "CONTENT_ID_FORMAT_OR_PREFIX"),
    (lambda j: j.update(title="x" * 101), "TITLE_LENGTH"),
    (lambda j: j.update(description=""), "DESCRIPTION_LENGTH"),
    (lambda j: j.update(hashtags=["#a"] * 6), "HASHTAGS"),
    (lambda j: j.update(hashtags=["nohash"]), "HASHTAGS"),
    (lambda j: j.update(script="too short"), "SCRIPT_WORDS"),
    (lambda j: j.update(scenes=j["scenes"][:6]), "SCENES_MUST_BE_7"),
    (lambda j: j["scenes"][0].update(text=""), "SCENE_0_TEXT"),
    (lambda j: j["scenes"][1].update(visual_intent=""), "SCENE_1_VISUAL_INTENT"),
    (lambda j: j.update(sources=j["sources"][:1]), "SOURCES_NEED_2"),
    (lambda j: j["sources"][1].update(url=j["sources"][0]["url"]), "SOURCES_NEED_2"),
    (lambda j: j["sources"][0].update(url="http://insecure.example"), "SOURCE_0_INCOMPLETE"),
    (lambda j: j["sources"][0].update(retrieved_on="yesterday"), "SOURCE_0_INCOMPLETE"),
    (lambda j: j.update(seo={}), "SEO_PRIMARY_QUERY"),
    (lambda j: j.update(ai_disclosure="MAYBE"), "AI_DISCLOSURE"),
    (lambda j: j.update(generated_by=""), "GENERATED_BY"),
])
def test_each_defect_is_caught(mutate, code):
    j = copy.deepcopy(FIX["daas-business"]); mutate(j)
    assert any(code in x for x in check(j)), check(j)


def test_duplicate_ids_scripts_titles_rejected_against_history():
    j = FIX["daas-finance"]
    known = {"content_ids": [j["content_id"]], "script_hashes": [js.script_hash(j["script"])], "titles": {"DAAS-FINANCE": [j["title"].upper()]}}
    out = check(j, known=known)
    assert {"CONTENT_ID_ALREADY_USED", "SCRIPT_ALREADY_USED", "TITLE_ALREADY_USED_ON_CHANNEL"} <= set(out)


def test_script_reuse_detected_despite_case_and_spacing_changes():
    j = copy.deepcopy(FIX["daas-facts"]); j["script"] = "  " + j["script"].upper().replace(" ", "  ") + " "
    assert js.script_hash(j["script"]) == js.script_hash(FIX["daas-facts"]["script"])


def test_to_produce_job_appends_hashtags_and_carries_spec():
    out = js.to_produce_job(FIX["daas-luxury"])
    assert out["description"].endswith("#shorts #luxbasics") and out["spec"]["sources"] and out["spec"]["script_sha256"]


def test_produce_one_rejects_fixture_unless_allowed_and_rejects_invalid_before_any_work(tmp_path):
    from cimos_control import produce_one as po
    jp = tmp_path / "j.json"; jp.write_text(json.dumps(FIX["daas-tech"]))
    with pytest.raises(ValueError, match="FIXTURE_JOB_NOT_ALLOWED"):
        po.produce(jp, tmp_path / "o", po.Deps())
    assert not (tmp_path / "o" / "voice.wav").exists()


def test_produce_records_runtime_and_resource_metrics(tmp_path):
    import shutil
    from cimos_control import produce_one as po
    from cimos_control.narrate import narrate  # noqa: F401
    if not shutil.which("ffmpeg"):
        pytest.skip("ffmpeg missing")
    import subprocess
    wav = tmp_path / "in.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=frequency=180:duration=52", "-ar", "24000", str(wav)], check=True)
    jp = tmp_path / "j.json"; jp.write_text(json.dumps(FIX["money-systems"]))
    out = po.produce(jp, tmp_path / "o", po.Deps(voice_qa=lambda p: __import__("types").SimpleNamespace(passed=True, duration_seconds=52.0)), voice_wav=wav, allow_fixture=True)
    rec = json.loads((tmp_path / "o" / "record.json").read_text())
    m = rec["metrics"]
    assert set(m["step_seconds"]) == {"narrate", "render", "qa"} and m["wall_seconds"] > 0 and m["peak_rss_mb_self"] > 0 and m["video_bytes"] > 1000
    assert rec["spec"]["is_fixture"] is True and rec["spec"]["sources"]
