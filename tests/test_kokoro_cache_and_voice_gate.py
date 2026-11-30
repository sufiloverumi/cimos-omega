import json
import sys
import types
from pathlib import Path
from types import SimpleNamespace
import pytest
from cimos_control import local_media as lm
from cimos_control import produce_one as po


def fake_runtime(monkeypatch, tmp_path):
    made = []
    class K:
        def __init__(self, m, v): made.append((m, v))
        def create(self, text, voice, speed, lang): K.last = (voice, speed); return [0.0] * 24000, 24000
    monkeypatch.setitem(sys.modules, "kokoro_onnx", types.SimpleNamespace(Kokoro=K))
    monkeypatch.setitem(sys.modules, "soundfile", types.SimpleNamespace(write=lambda p, s, r: Path(p).write_bytes(b"RIFF")))
    monkeypatch.setattr(lm.subprocess, "run", lambda *a, **k: None)
    (tmp_path / "m.onnx").write_bytes(b"x"); (tmp_path / "v.bin").write_bytes(b"x")
    monkeypatch.setenv("CIMOS_KOKORO_MODEL_PATH", str(tmp_path / "m.onnx")); monkeypatch.setenv("CIMOS_KOKORO_VOICES_PATH", str(tmp_path / "v.bin"))
    lm._KOKORO_CACHE.clear()
    return made, K


def test_model_loads_once_for_a_whole_batch(monkeypatch, tmp_path):
    made, _ = fake_runtime(monkeypatch, tmp_path)
    for i in range(12):
        lm.synthesize_voice("hello", tmp_path / f"o{i}.wav", "DAAS-FACTS")
    assert len(made) == 1


def test_speed_default_unchanged_override_and_bounds(monkeypatch, tmp_path):
    made, K = fake_runtime(monkeypatch, tmp_path)
    lm.synthesize_voice("x", tmp_path / "a.wav", "DAAS-FACTS"); assert K.last[1] == 0.92
    monkeypatch.setenv("CIMOS_KOKORO_SPEED", "1.0"); lm.synthesize_voice("x", tmp_path / "b.wav", "DAAS-FACTS"); assert K.last[1] == 1.0
    monkeypatch.setenv("CIMOS_KOKORO_SPEED", "2"); 
    with pytest.raises(RuntimeError, match="between"): lm.synthesize_voice("x", tmp_path / "c.wav", "DAAS-FACTS")


@pytest.mark.parametrize("dur,ok", [(49.9, False), (50.0, True), (58.9, True), (59.5, False), (62.0, False)])
def test_overlong_or_short_narration_stops_before_rendering(tmp_path, dur, ok):
    job = json.loads(Path("tests/fixtures/jobs/daas-facts.json").read_text())
    jp = tmp_path / "j.json"; jp.write_text(json.dumps(job))
    wav_src = tmp_path / "in.wav"
    import subprocess; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=frequency=180:duration=52,volume='if(lt(mod(t\\,1.3)\\,1.0)\\,1\\,0)':eval=frame", "-ar", "24000", str(wav_src)], check=True)
    deps = po.Deps(voice_qa=lambda p: SimpleNamespace(passed=True, duration_seconds=dur))
    res = po.produce(jp, tmp_path / "o", deps, voice_wav=wav_src, allow_fixture=True)
    if ok:
        assert res["status"] == "HOLD_EDITORIAL_REVIEW"
    else:
        assert res["status"] == "STOPPED_FAILED" and res["stopped_at"] == "narrate" and not (tmp_path / "o" / "video.mp4").exists()
