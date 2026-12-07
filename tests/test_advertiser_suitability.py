import glob
import json

from cimos_control import advertiser_suitability as a
from cimos_control import growth as g

BASE = {"title": "Honey Never Spoils: The 3,000-Year Jar", "description": "Food science.", "script": "Honey from a tomb was edible. Why?"}


def test_block_terms_fail_the_batch_lint_and_review_terms_are_advice():
    assert any(w.startswith("AD_SUITABILITY_BLOCK inappropriate_language") for w in g.lint_job({**BASE, "script": "This is damn useful."}))
    assert any(w.startswith("AD_SUITABILITY_BLOCK graphic_violence") for w in g.lint_job({**BASE, "description": "A gory massacre."}))
    rv = a.lint({**BASE, "script": "Scammers steal a code to hack into accounts."})
    assert rv and all(x.startswith("AD_SUITABILITY_REVIEW") for x in rv)
    assert not any(w.startswith("AD_SUITABILITY") for w in g.lint_job({**BASE, "script": "Scammers steal a code."}))


def test_common_educational_phrases_are_not_flagged():
    for s in ("Visible to the naked eye on a clear night.", "Demographic details such as sex, age and income.",
              "The bank pays interest monthly.", "Ancient Egyptians sealed honey in tombs."):
        assert a.screen({**BASE, "script": s}) == {"block": {}, "review": {}}, s


def test_every_existing_job_passes_the_block_screen():
    jobs = sorted(glob.glob("omega-one/batch-*/jobs/*.json"))
    assert jobs and not [f for f in jobs if a.screen(json.loads(open(f).read()))["block"]]
