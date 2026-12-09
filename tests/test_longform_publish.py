import json
from datetime import UTC, datetime

from cimos_control import longform_publish as lp
from cimos_control.cinema import review_assist as ra

REG = json.load(open("omega-one/recovery-2026-11-27/channels/six_channel_registry.json"))


def test_five_simulations_pass_and_shorts_ledger_untouched():
    res = lp.simulate(REG, b'{"items": {}}')
    assert [r["result"] for r in res] == ["PASS"] * 5, res


def test_longform_slots_never_collide_with_shorts_slots_across_dst():
    for month in (1, 3, 6, 11):
        now = datetime(2026 if month > 6 else 2027, month, 2, 12, tzinfo=UTC)
        for ck in lp.SLOTS:
            assert not lp.is_shorts_slot(REG, ck, lp.next_slot(ck, now))


def test_refuses_without_any_approval_and_makes_no_call():
    t = lp.Transport(*(lambda *a: (_ for _ in ()).throw(AssertionError("called")),) * 6)
    req = {"channel_key": "MONEY-SYSTEMS", "content_id": "X", "media_sha256": "a", "approvals": {}}
    try:
        lp.publish(req, REG, {}, t, lambda l: None)
        raise AssertionError("not refused")
    except lp.Refused as e:
        assert "OWNER_ROUTE_APPROVAL_MISSING" in str(e) and t.calls == []


def test_ledger_file_is_separate_from_shorts():
    assert lp.LEDGER_FILE == "longform_publish_ledger.json"


def test_review_assist_compare_aligns_words_and_numbers():
    script = "The loan was $806,250 and the DSCR was about 1.09."
    heard = [{"w": w, "t": i * 0.5} for i, w in enumerate("The loan was $806,250 and the DS CR was about 1.09.".split())]
    r = ra.compare(script, heard)
    assert r["numbers_matched"] == 2 and r["script_numbers"] == 2
    assert any(e["script"] == "dscr" and e["heard"] == "ds cr" for e in r["word_edits"])
    assert ra.compare(script, [{"w": w, "t": 0} for w in script.split()])["word_error_rate"] == 0
