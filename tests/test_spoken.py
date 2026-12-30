import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from cimos_control import local_media
from cimos_control.spoken import FIRST_TAKE_S, SPELLED, estimate_seconds, spoken_form


@pytest.mark.parametrize("written,said", [
    ("costs $72,000 now", "costs 72,000 dollars now"),
    ("stays at $19,000. Next", "stays at 19,000 dollars. Next"),
    ("$33,200, up from $32,200", "33,200 dollars, up from 32,200 dollars"),
    ("the $25, if they", "the 25 dollars, if they"),
    ("a $200 holiday gift", "a 200 dollar holiday gift"),
    ("a separate $5,000 limit", "a separate 5,000 dollar limit"),
    ("That $5,000 is reduced", "That 5,000 dollars is reduced"),
    ("a $4 million threshold", "a 4 million dollar threshold"),
    ("paid $2.2 million over", "paid 2.2 million dollars over"),
    ("a $500-a-month plan", "a 500 dollar-a-month plan"),
    ("just $1 more", "just 1 dollar more"),
    ("$19.99 a month", "19 dollars and 99 cents a month"),
    ("only $0.50 each", "only 50 cents each"),
    ("about $10K", "about 10 thousand dollars"),
    ("run $20 to $30.", "run 20 to 30 dollars."),
    ("from $10,000 to $15,000, and", "from 10,000 to 15,000 dollars, and"),
    ("from $500,000 to $1 million", "from 500,000 dollars to 1 million dollars"),
    ("Add $500 to $2,000", "Add 500 dollars to 2,000 dollars"),
    ("run $20-$30.", "run 20 to 30 dollars."),
    ("into a 401(k), and a 403(b).", "into a four oh one K, and a four oh three B."),
    ("Its P/E is fifteen", "Its P-E is fifteen"),
    ("the FDIC and two IRAs", "the F-D-I-C and two I-R-A's"),
    ("The FAA's rule", "The F-AA's rule"),
    ("from the U.S. to 7 p.m., or", "from the U-S to 7 P-M, or"),
    ("sent to the U.S.", "sent to the U-S."),
    ("In 1944, the", "In nineteen forty-four, the"),
    ("October 4, 1582 was", "October 4, fifteen eighty-two was"),
    ("until 1904.", "until nineteen oh four."),
    ("the 1990s boom", "the nineteen nineties boom"),
])
def test_spoken_form(written, said):
    assert spoken_form(written) == said


@pytest.mark.parametrize("text", [
    "Rates rose 25% in 2026 to 4.35 percent.", "1,200 miles and 1500 watts", "NASA, HUD, FICO, SEP and the IRS", "in 1,500 homes",
    "Section 529 plans", "a 5-year term", "SECURE Act",
])
def test_everything_else_is_untouched(text):
    assert spoken_form(text) == text


def test_no_dollar_sign_or_spelled_name_survives_in_any_committed_script():
    import json
    import re
    root = Path(__file__).resolve().parents[1] / "omega-one"
    scripts = [json.loads(p.read_text()).get("script", "") for p in root.glob("batch-*/jobs/*.json")]
    assert len(scripts) > 100
    for s in map(spoken_form, scripts):
        assert "$" not in s
        assert not re.search(r"\b(" + "|".join(SPELLED) + r")\b", s)
        assert spoken_form(s) == s                       # idempotent


def test_the_narrator_receives_the_spoken_form(tmp_path, monkeypatch):
    heard = []
    fake = SimpleNamespace(create=lambda text, **kw: (heard.append(text) or [0.0], 24000))
    for var, name in (("CIMOS_KOKORO_MODEL_PATH", "m"), ("CIMOS_KOKORO_VOICES_PATH", "v")):
        (tmp_path / name).write_bytes(b"x"); monkeypatch.setenv(var, str(tmp_path / name))
    monkeypatch.setitem(sys.modules, "soundfile", SimpleNamespace(write=lambda *a: None))
    monkeypatch.setitem(sys.modules, "kokoro_onnx", SimpleNamespace(Kokoro=object))
    monkeypatch.setattr(local_media, "_kokoro", lambda *a: fake)
    monkeypatch.setattr(local_media.subprocess, "run", lambda *a, **k: None)
    local_media.synthesize_voice("The FDIC covers $250,000.", tmp_path / "v.wav", "MONEY-SYSTEMS")
    assert heard == ["The F-D-I-C covers 250,000 dollars."]


def _script(content_id):
    import json
    root = Path(__file__).resolve().parents[1] / "omega-one"
    return json.loads(next(root.glob(f"batch-*/jobs/{content_id}.json")).read_text())


def test_estimate_matches_measured_narration():
    # seconds measured with the pinned Kokoro model at speed 0.92, 4.5% added as in the pipeline
    for cid, measured in (("FAC-20261222-004", 57.9), ("LUX-20261222-004", 53.2), ("TEC-20261223-001", 47.2), ("FIN-20261223-002", 63.8)):
        assert abs(estimate_seconds(_script(cid)["script"]) - measured) <= 5, cid


def test_the_repaired_scripts_now_fit():
    lo, hi = FIRST_TAKE_S
    for cid in ("FIN-20261205-001", "FIN-20261208-004", "FIN-20261212-005", "FIN-20261222-002", "FIN-20261222-003", "FIN-20261222-004",
                "TEC-20261222-002"):
        assert lo <= estimate_seconds(_script(cid)["script"]) <= hi, cid


def test_lint_stops_a_script_that_cannot_fit_from_the_rule_date():
    from cimos_control.growth import lint_job
    figures = " ".join(["The range rises to between $158,000 and $173,000 for singles."] * 13)
    job = {"content_id": "FIN-20261224-001", "title": "t", "script": figures}
    assert any(w.startswith("NARRATION_TOO_LONG") for w in lint_job(job))
    assert any(w.startswith("NARRATION_TOO_SHORT") for w in lint_job({**job, "script": "It is a tip. " * 34}))
    assert not any("NARRATION" in w for w in lint_job({**job, "content_id": "FIN-20261222-001"}))
    assert not any("NARRATION" in w for w in lint_job({**job, "format": "short_30_45", "script": "It is a tip. " * 20}))
