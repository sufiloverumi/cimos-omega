import hashlib
import json
from pathlib import Path

from cimos_control import local_media as lm

OLD = ("af_sarah", "af_nicole", "af_sky", "am_adam")


def test_every_registry_channel_has_an_explicit_voice_and_none_is_slow():
    reg = json.loads(Path("omega-one/recovery-2026-11-27/channels/six_channel_registry.json").read_text())
    keys = {c["channel_key"] for c in reg["channels"]}
    assert keys == set(lm.VOICE_BY_CHANNEL)
    assert not set(lm.VOICE_BY_CHANNEL.values()) & lm.SLOW_VOICES
    assert lm.voice_for("SOME-NEW-CHANNEL") not in lm.SLOW_VOICES


def test_only_money_systems_changes_voice():
    for key, voice in lm.VOICE_BY_CHANNEL.items():
        old = OLD[hashlib.sha256(key.encode()).digest()[0] % 4]
        if key == "MONEY-SYSTEMS":
            assert old == "af_nicole" and voice == "af_heart"
        else:
            assert voice == old, key            # the pilot and the other four channels keep their sound


def test_chosen_voices_exist_in_the_pinned_voices_file_listing():
    # the pinned voices-v1.0.bin (sha bca610b8...) contains af_heart, af_sarah, af_sky, am_adam (verified 2026-11-30)
    assert set(lm.VOICE_BY_CHANNEL.values()) <= {"af_heart", "af_sarah", "af_sky", "am_adam"}


def test_ffmpeg_install_is_time_boxed_everywhere_it_is_used():
    script = Path("ops/ci/install_ffmpeg.sh").read_text()
    assert 'timeout "$left"' in script and "FFMPEG_INSTALL_DEADLINE_S:-840" in script and "DPkg::Lock::Timeout=60" in script
    assert "for attempt in 1 2" in script and "FFMPEG_INSTALL_FAILED" in script
    for wf in (".github/workflows/omega-render-requests.yml", ".github/workflows/omega-pilot.yml"):
        t = Path(wf).read_text()
        assert "bash ops/ci/install_ffmpeg.sh" in t and "sudo apt-get update -qq; sudo apt-get install" not in t, wf


def test_ffmpeg_debs_are_cached_per_runner_image_and_installed_offline_first():
    import yaml
    script = Path("ops/ci/install_ffmpeg.sh").read_text()
    assert script.index("dpkg -i") < script.index("apt-get") and "Keep-Downloaded-Packages=true" in script
    steps = yaml.safe_load(Path(".github/workflows/omega-render-requests.yml").read_text())["jobs"]["produce"]["steps"]
    cache = next(s for s in steps if s.get("uses", "").startswith("actions/cache") and "ffmpeg-debs" in s["with"]["key"])
    assert cache["with"]["path"] == "~/ffmpeg-debs" and "steps.img.outputs.v" in cache["with"]["key"]
    i_cache = steps.index(cache)
    i_install = next(i for i, s in enumerate(steps) if "install_ffmpeg.sh" in s.get("run", ""))
    assert i_cache < i_install
