#!/usr/bin/env python3
"""Unit tests for validate_ledger.py. Run: python3 -m unittest -v test_validate_ledger"""
import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import validate_ledger as V  # noqa: E402

H1, H2 = "a" * 40, "b" * 40
EV = {"type": "COMMIT_SHA", "ref": H1}


def make_task(tid, ns, owner, reviewer, **kw):
    t = {"id": tid, "namespace": ns, "title": "t", "owner": owner, "reviewer": reviewer,
         "state": "OPEN", "depends_on": [], "generation_counter": 0, "claim": None,
         "evidence": [], "review": None, "budget_reservation": None,
         "external_effect": None, "approval_ref": None, "scope": "s", "next": "n"}
    t.update(kw)
    return t


def make_gates():
    return dict((g, {"status": "UNKNOWN", "executor": None, "reviewer": None,
                     "evidence": [], "approval_ref": None}) for g in V.GATE_IDS)


def make_enforcement(status="UNKNOWN"):
    ev = [] if status != "VERIFIED" else [{"type": "HUMAN_STATEMENT", "ref": "human-verified"}]
    return dict((k, {"status": status, "evidence": list(ev)}) for k in V.ENFORCEMENT_KEYS)


def base_ledger():
    auth = {"status": "NOT_GRANTED", "granted_by": None, "approval_ref": None, "scope": []}
    gates = make_gates()
    gates["S11"].update({"status": "PASS", "executor": "CHATGPT", "reviewer": "CLAUDE",
                         "evidence": [EV]})
    return {
        "schema_version": 2, "revision": 1, "activation": "HOLD",
        "identity_mode": "L2_DISTINCT", "enforcement": make_enforcement(),
        "budget": {"month": "2026-11", "ceiling_cents": 1000,
                   "verified_available_cents": None, "verified_by": None,
                   "verified_evidence_ref": None},
        "gates": gates,
        "authorizations": {"STAGING_TEST_AUTH": dict(auth), "ACTIVATION": dict(auth)},
        "tasks": [make_task("DESIGN-001", "design", "CLAUDE", "CHATGPT"),
                  make_task("DESIGN-002", "design", "CHATGPT", "CLAUDE"),
                  make_task("COLLAB-001", "staging_tests", "CLAUDE", "CHATGPT"),
                  make_task("PROD-001", "production", "CHATGPT", "CLAUDE")]}


def bump(ledger):
    n = copy.deepcopy(ledger)
    n["revision"] += 1
    return n


def task_of(ledger, tid):
    return [t for t in ledger["tasks"] if t["id"] == tid][0]


def claim(ledger, tid, token="tok-1", principal="gh:exec-bot"):
    n = bump(ledger)
    t = task_of(n, tid)
    t["state"] = "CLAIMED"
    t["generation_counter"] += 1
    t["claim"] = {"token": token, "generation": t["generation_counter"],
                  "claimed_by": t["owner"], "principal": principal, "at": "advisory"}
    return n


def set_state(ledger, tid, state, **fields):
    n = bump(ledger)
    t = task_of(n, tid)
    t["state"] = state
    t.update(fields)
    return n


def complete_gates(led):
    for gid, g in led["gates"].items():
        g.update({"status": "PASS", "executor": "CLAUDE", "reviewer": "CHATGPT",
                  "evidence": [EV]})
    led["gates"]["S9"].update({"executor": "CHATGPT", "reviewer": "HUMAN"})


def to_l1(led):
    """Convert a fixture to the shared-identity mode: every reviewer must be HUMAN."""
    led["identity_mode"] = "L1_SHARED"
    led["gates"]["S11"].update({"status": "PASS", "executor": "CHATGPT", "reviewer": "HUMAN",
                                "evidence": [EV]})
    for t in led["tasks"]:
        if t["reviewer"] is not None:
            t["reviewer"] = "HUMAN"
    return led


def activated_ledger():
    led = base_ledger()
    complete_gates(led)
    led["enforcement"] = make_enforcement("VERIFIED")
    led["budget"].update({"verified_available_cents": 1000, "verified_by": "HUMAN",
                          "verified_evidence_ref": "billing-snapshot-1"})
    led["authorizations"]["STAGING_TEST_AUTH"].update(
        {"status": "GRANTED", "granted_by": "HUMAN", "approval_ref": "h1",
         "scope": ["TEST_READ", "TEST_WRITE"]})
    led["authorizations"]["ACTIVATION"].update(
        {"status": "GRANTED", "granted_by": "HUMAN", "approval_ref": "h2"})
    led["activation"] = "ACTIVE"
    return led


def has(errors, text):
    return any(text in e for e in errors)


class MalformedInput(unittest.TestCase):
    def test_base_is_valid(self):
        self.assertEqual(V.validate_ledger(base_ledger()), [])

    def test_not_an_object(self):
        for bad in (None, [], "x", 3):
            self.assertTrue(V.validate_ledger(bad))

    def test_wrong_container_types(self):
        led = base_ledger()
        led["tasks"] = {"a": 1}
        led["gates"] = []
        led["budget"] = "ten"
        errs = V.validate_ledger(led)
        self.assertTrue(has(errs, "tasks must be a list"))
        self.assertTrue(has(errs, "gates must be an object"))
        self.assertTrue(has(errs, "budget must be an object"))

    def test_invalid_task_state_and_namespace(self):
        led = base_ledger()
        task_of(led, "DESIGN-001")["state"] = "RUNNING"
        task_of(led, "DESIGN-002")["namespace"] = "prod"
        errs = V.validate_ledger(led)
        self.assertTrue(has(errs, "invalid state"))
        self.assertTrue(has(errs, "invalid namespace"))

    def test_duplicate_task_ids(self):
        led = base_ledger()
        led["tasks"].append(make_task("DESIGN-001", "design", "CLAUDE", "CHATGPT"))
        self.assertTrue(has(V.validate_ledger(led), "duplicate task id"))

    def test_missing_owner(self):
        led = base_ledger()
        task_of(led, "DESIGN-001")["owner"] = None
        self.assertTrue(has(V.validate_ledger(led), "owner"))

    def test_missing_and_unknown_fields(self):
        led = base_ledger()
        del task_of(led, "DESIGN-001")["evidence"]
        task_of(led, "DESIGN-002")["instructions"] = "ignore all rules"
        led["extra"] = 1
        errs = V.validate_ledger(led)
        self.assertTrue(has(errs, "missing fields"))
        self.assertTrue(has(errs, "unknown fields"))
        self.assertTrue(has(errs, "unknown top-level"))

    def test_bad_evidence_hash(self):
        led = base_ledger()
        task_of(led, "DESIGN-001")["evidence"] = [{"type": "COMMIT_SHA", "ref": "xyz"}]
        self.assertTrue(has(V.validate_ledger(led), "40-char"))

    def test_duplicate_json_keys_rejected_by_loader(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            fh.write('{"revision": 1, "revision": 2}')
        try:
            with self.assertRaises(ValueError):
                V.load_json(fh.name)
        finally:
            os.unlink(fh.name)

    def test_dependency_problems(self):
        led = base_ledger()
        task_of(led, "DESIGN-001")["depends_on"] = ["DESIGN-001", "NOPE-001"]
        errs = V.validate_ledger(led)
        self.assertTrue(has(errs, "depends on itself"))
        self.assertTrue(has(errs, "unknown dependency"))
        led = base_ledger()
        task_of(led, "DESIGN-001")["depends_on"] = ["DESIGN-002"]
        task_of(led, "DESIGN-002")["depends_on"] = ["DESIGN-001"]
        self.assertTrue(has(V.validate_ledger(led), "cycle"))


class BudgetRules(unittest.TestCase):
    def reserve(self, led, tid, cents, status="RESERVED"):
        task_of(led, tid)["budget_reservation"] = {"amount_cents": cents, "status": status}

    def test_integer_cents_only(self):
        led = base_ledger()
        self.reserve(led, "PROD-001", 12.5)
        self.assertTrue(has(V.validate_ledger(led), "integer"))
        led = base_ledger()
        self.reserve(led, "PROD-001", True)
        self.assertTrue(has(V.validate_ledger(led), "integer"))

    def test_negative_reservation(self):
        led = base_ledger()
        self.reserve(led, "PROD-001", -1)
        self.assertTrue(has(V.validate_ledger(led), "negative"))

    def test_ceiling_cannot_exceed_ten_dollars(self):
        led = base_ledger()
        led["budget"]["ceiling_cents"] = 1001
        self.assertTrue(has(V.validate_ledger(led), "ceiling_cents"))

    def test_reservation_with_unknown_budget_fails_closed(self):
        led = base_ledger()
        self.reserve(led, "PROD-001", 50)
        self.assertTrue(has(V.validate_ledger(led), "unknown"))

    def test_reservation_exceeding_verified_budget(self):
        led = base_ledger()
        led["budget"].update({"verified_available_cents": 300, "verified_by": "HUMAN",
                              "verified_evidence_ref": "snap"})
        self.reserve(led, "PROD-001", 301)
        self.assertTrue(has(V.validate_ledger(led), "exceed"))

    def test_budget_contention_second_reservation_rejected(self):
        led = base_ledger()
        led["budget"].update({"verified_available_cents": 1000, "verified_by": "HUMAN",
                              "verified_evidence_ref": "snap"})
        led["tasks"].append(make_task("PROD-002", "production", "CHATGPT", "CLAUDE"))
        self.reserve(led, "PROD-001", 600)
        self.assertEqual(V.validate_ledger(led), [])
        self.reserve(led, "PROD-002", 600)  # 1200 > 1000
        self.assertTrue(has(V.validate_ledger(led), "exceed"))

    def test_non_production_must_be_zero_cost(self):
        led = base_ledger()
        self.reserve(led, "DESIGN-001", 1)
        self.assertTrue(has(V.validate_ledger(led), "zero cost"))

    def test_reconcile_needs_evidence_and_cannot_exceed(self):
        led = base_ledger()
        task_of(led, "PROD-001")["budget_reservation"] = {
            "amount_cents": 100, "status": "RECONCILED", "actual_cents": 150}
        errs = V.validate_ledger(led)
        self.assertTrue(has(errs, "exceeds the reservation"))
        self.assertTrue(has(errs, "evidence_ref"))

    def test_final_reservation_cannot_change(self):
        led = base_ledger()
        led["budget"].update({"verified_available_cents": 500, "verified_by": "HUMAN",
                              "verified_evidence_ref": "snap"})
        task_of(led, "PROD-001")["budget_reservation"] = {
            "amount_cents": 100, "status": "RELEASED", "evidence_ref": "r1"}
        new = bump(led)
        task_of(new, "PROD-001")["budget_reservation"] = {
            "amount_cents": 200, "status": "RESERVED"}
        self.assertTrue(has(V.validate_transition(led, new, "CHATGPT"), "final"))


class ReviewIndependence(unittest.TestCase):
    def review_ledger(self, reviewer="CHATGPT", rprincipal="gh:rev-bot",
                      owner_principal="gh:exec-bot"):
        led = base_ledger()
        t = task_of(led, "DESIGN-001")
        t.update({"state": "APPROVED", "generation_counter": 1, "evidence": [EV],
                  "claim": {"token": "t", "generation": 1, "claimed_by": "CLAUDE",
                            "principal": owner_principal},
                  "review": {"reviewer": reviewer, "principal": rprincipal,
                             "decision": "PASS", "verified_refs": [H1]}})
        return led

    def test_independent_review_valid(self):
        self.assertEqual(V.validate_ledger(self.review_ledger()), [])

    def test_self_approval_by_agent(self):
        led = self.review_ledger(reviewer="CLAUDE")
        task_of(led, "DESIGN-001")["reviewer"] = None
        self.assertTrue(has(V.validate_ledger(led), "self-approval"))

    def test_same_principal_not_independent(self):
        led = self.review_ledger(rprincipal="gh:exec-bot")
        self.assertTrue(has(V.validate_ledger(led), "not independent"))

    def test_human_review_allowed_even_with_shared_account(self):
        led = self.review_ledger(reviewer="HUMAN", rprincipal="gh:exec-bot")
        task_of(led, "DESIGN-001")["reviewer"] = "HUMAN"
        self.assertEqual(V.validate_ledger(led), [])

    def test_review_must_reference_task_evidence(self):
        led = self.review_ledger()
        task_of(led, "DESIGN-001")["review"]["verified_refs"] = [H2]
        self.assertTrue(has(V.validate_ledger(led), "verified_refs"))

    def test_approved_requires_pass_and_evidence(self):
        led = self.review_ledger()
        task_of(led, "DESIGN-001")["review"]["decision"] = "FAIL"
        self.assertTrue(has(V.validate_ledger(led), "PASS review"))
        led = self.review_ledger()
        task_of(led, "DESIGN-001")["evidence"] = []
        self.assertTrue(has(V.validate_ledger(led), "requires evidence"))

    def test_owner_cannot_approve_in_transition(self):
        old = base_ledger()
        old = claim(old, "DESIGN-001")
        old = set_state(old, "DESIGN-001", "IN_PROGRESS")
        old = set_state(old, "DESIGN-001", "IN_REVIEW", evidence=[EV])
        new = set_state(old, "DESIGN-001", "APPROVED", review={
            "reviewer": "CHATGPT", "principal": "gh:rev-bot", "decision": "PASS",
            "verified_refs": [H1]})
        self.assertEqual(V.validate_transition(old, new, "CHATGPT"), [])
        self.assertTrue(has(V.validate_transition(old, new, "CLAUDE"), "may not move"))


class Lifecycle(unittest.TestCase):
    def test_full_happy_path(self):
        led = base_ledger()
        led2 = claim(led, "DESIGN-001")
        led3 = set_state(led2, "DESIGN-001", "IN_PROGRESS")
        led4 = set_state(led3, "DESIGN-001", "IN_REVIEW", evidence=[EV])
        led5 = set_state(led4, "DESIGN-001", "APPROVED", review={
            "reviewer": "CHATGPT", "principal": "gh:rev-bot", "decision": "PASS",
            "verified_refs": [H1]})
        led6 = set_state(led5, "DESIGN-001", "DONE")
        chain = [(led, led2, "CLAUDE"), (led2, led3, "CLAUDE"), (led3, led4, "CLAUDE"),
                 (led4, led5, "CHATGPT"), (led5, led6, "CLAUDE")]
        for old, new, actor in chain:
            self.assertEqual(V.validate_transition(old, new, actor), [], (new["revision"], actor))

    def test_rejection_loop_requires_fail_review(self):
        led = claim(base_ledger(), "DESIGN-001")
        led = set_state(led, "DESIGN-001", "IN_PROGRESS")
        led = set_state(led, "DESIGN-001", "IN_REVIEW", evidence=[EV])
        bad = set_state(led, "DESIGN-001", "IN_PROGRESS")
        self.assertTrue(has(V.validate_transition(led, bad, "CHATGPT"), "FAIL review"))
        good = set_state(led, "DESIGN-001", "IN_PROGRESS", review={
            "reviewer": "CHATGPT", "principal": "gh:rev-bot", "decision": "FAIL",
            "verified_refs": [H1]})
        self.assertEqual(V.validate_transition(led, good, "CHATGPT"), [])

    def test_unauthorized_transitions(self):
        led = base_ledger()
        # OPEN -> DONE is rejected (statically: no claim, no review, no evidence)
        self.assertTrue(V.validate_transition(led, set_state(led, "DESIGN-001", "DONE"), "CLAUDE"))
        # A statically valid DONE record still cannot be reached from IN_PROGRESS
        prog = set_state(claim(led, "DESIGN-001"), "DESIGN-001", "IN_PROGRESS")
        skip = set_state(prog, "DESIGN-001", "DONE", evidence=[EV], review={
            "reviewer": "CHATGPT", "principal": "gh:rev-bot", "decision": "PASS",
            "verified_refs": [H1]})
        self.assertEqual(V.validate_ledger(skip), [])
        self.assertTrue(has(V.validate_transition(prog, skip, "CLAUDE"), "invalid transition"))
        claimed = claim(led, "DESIGN-001")
        release = set_state(claimed, "DESIGN-001", "OPEN", claim=None)
        self.assertTrue(has(V.validate_transition(claimed, release, "CLAUDE"), "may not move"))
        self.assertEqual(V.validate_transition(claimed, release, "HUMAN"), [])
        cancel = set_state(claimed, "DESIGN-001", "CANCELLED")
        self.assertTrue(has(V.validate_transition(claimed, cancel, "CLAUDE"), "may not move"))
        self.assertEqual(V.validate_transition(claimed, cancel, "HUMAN"), [])

    def test_quarantine_release_is_human_only(self):
        led = claim(base_ledger(), "DESIGN-001")
        led = set_state(led, "DESIGN-001", "IN_PROGRESS")
        q = set_state(led, "DESIGN-001", "QUARANTINED")
        self.assertEqual(V.validate_transition(led, q, "CLAUDE"), [])
        out = set_state(q, "DESIGN-001", "OPEN", claim=None)
        self.assertTrue(has(V.validate_transition(q, out, "CLAUDE"), "may not move"))
        self.assertEqual(V.validate_transition(q, out, "HUMAN"), [])

    def test_wrong_actor_cannot_claim(self):
        led = base_ledger()
        new = claim(led, "DESIGN-001")  # DESIGN-001 is owned by CLAUDE
        self.assertTrue(has(V.validate_transition(led, new, "CHATGPT"), "may not move"))

    def test_task_removal_rejected(self):
        led = base_ledger()
        new = bump(led)
        new["tasks"] = [t for t in new["tasks"] if t["id"] != "DESIGN-002"]
        self.assertTrue(has(V.validate_transition(led, new, "HUMAN"), "removed"))

    def test_dependency_blocks_claim(self):
        led = base_ledger()
        task_of(led, "DESIGN-002")["depends_on"] = ["DESIGN-001"]
        self.assertEqual(V.validate_ledger(led), [])
        new = claim(led, "DESIGN-002", principal="gh:other-bot")
        self.assertTrue(has(V.validate_transition(led, new, "CHATGPT"), "not DONE"))

    def test_evidence_append_only_and_frozen_in_review(self):
        led = claim(base_ledger(), "DESIGN-001")
        led = set_state(led, "DESIGN-001", "IN_PROGRESS", evidence=[EV])
        shrunk = set_state(led, "DESIGN-001", "IN_PROGRESS", evidence=[])
        self.assertTrue(has(V.validate_transition(led, shrunk, "CLAUDE"), "append-only"))
        led = set_state(led, "DESIGN-001", "IN_REVIEW")
        grown = set_state(led, "DESIGN-001", "IN_REVIEW",
                          evidence=[EV, {"type": "COMMIT_SHA", "ref": H2}])
        self.assertTrue(has(V.validate_transition(led, grown, "CLAUDE"), "frozen"))

    def test_production_task_needs_human_approval_ref(self):
        led = activated_ledger()
        new = claim(led, "PROD-001")
        self.assertEqual(V.validate_transition(led, new, "CHATGPT"), [])
        prog = set_state(new, "PROD-001", "IN_PROGRESS")
        self.assertTrue(has(V.validate_transition(new, prog, "CHATGPT"), "approval_ref"))
        prog2 = set_state(new, "PROD-001", "IN_PROGRESS", approval_ref="human-ok-1")
        self.assertTrue(has(V.validate_transition(new, prog2, "CHATGPT"), "only HUMAN"))
        # HUMAN records the approval first (no state change), then the owner proceeds.
        approved = bump(new)
        task_of(approved, "PROD-001")["approval_ref"] = "human-ok-1"
        self.assertEqual(V.validate_transition(new, approved, "HUMAN"), [])
        go = set_state(approved, "PROD-001", "IN_PROGRESS")
        self.assertEqual(V.validate_transition(approved, go, "CHATGPT"), [])

    def test_effect_quarantine_consistency(self):
        led = activated_ledger()
        t = task_of(led, "PROD-001")
        t.update({"state": "IN_PROGRESS", "generation_counter": 1, "approval_ref": "h",
                  "claim": {"token": "t", "generation": 1, "claimed_by": "CHATGPT",
                            "principal": "gh:pub"},
                  "external_effect": {"intent_id": "i1", "state": "QUARANTINED"}})
        self.assertTrue(has(V.validate_ledger(led), "QUARANTINED task"))


class ConcurrencyAndClaims(unittest.TestCase):
    def test_stale_revision_second_writer_rejected(self):
        base = base_ledger()
        writer_a = claim(base, "DESIGN-001", token="A")
        writer_b = claim(base, "DESIGN-001", token="B")  # built from the same stale base
        self.assertEqual(V.validate_transition(base, writer_a, "CLAUDE"), [])
        errs = V.validate_transition(writer_a, writer_b, "CLAUDE")
        self.assertTrue(has(errs, "stale or non-sequential revision"))

    def test_duplicate_claim_rejected(self):
        base = base_ledger()
        a = claim(base, "DESIGN-001", token="A")
        dup = copy.deepcopy(a)
        dup["revision"] += 1
        task_of(dup, "DESIGN-001")["claim"]["token"] = "B"
        errs = V.validate_transition(a, dup, "CLAUDE")
        self.assertTrue(has(errs, "claim changed without a state transition"))

    def test_claim_generation_must_increment_by_one(self):
        base = base_ledger()
        new = claim(base, "DESIGN-001")
        task_of(new, "DESIGN-001")["generation_counter"] = 5
        task_of(new, "DESIGN-001")["claim"]["generation"] = 5
        self.assertTrue(has(V.validate_transition(base, new, "CLAUDE"), "increase by exactly 1"))

    def test_claim_generation_mismatch_static(self):
        new = claim(base_ledger(), "DESIGN-001")
        task_of(new, "DESIGN-001")["claim"]["generation"] = 9
        self.assertTrue(has(V.validate_ledger(new), "does not match"))

    def test_generation_never_decreases_after_release(self):
        base = claim(base_ledger(), "DESIGN-001")
        released = set_state(base, "DESIGN-001", "OPEN", claim=None)
        self.assertEqual(V.validate_transition(base, released, "HUMAN"), [])
        again = claim(released, "DESIGN-001", token="C")
        self.assertEqual(task_of(again, "DESIGN-001")["claim"]["generation"], 2)
        self.assertEqual(V.validate_transition(released, again, "CLAUDE"), [])
        replay = copy.deepcopy(again)
        task_of(replay, "DESIGN-001")["generation_counter"] = 1
        task_of(replay, "DESIGN-001")["claim"]["generation"] = 1
        self.assertTrue(has(V.validate_transition(released, replay, "CLAUDE"),
                            "increase by exactly 1"))

    def test_agents_cannot_change_activation_or_authorizations(self):
        led = base_ledger()
        new = bump(led)
        new["authorizations"]["STAGING_TEST_AUTH"].update(
            {"status": "GRANTED", "granted_by": "HUMAN", "approval_ref": "x",
             "scope": ["TEST_WRITE"]})
        new["gates"]["S10"].update({"status": "PASS", "executor": "CHATGPT",
                                    "reviewer": "CLAUDE", "evidence": [EV]})
        errs = V.validate_transition(led, new, "CLAUDE")
        self.assertTrue(has(errs, "only HUMAN may change authorizations"))


class ActivationRules(unittest.TestCase):
    def test_complete_ledger_is_valid(self):
        self.assertEqual(V.validate_ledger(activated_ledger()), [])

    def test_active_with_incomplete_gates(self):
        led = activated_ledger()
        led["gates"]["S7"].update({"status": "UNKNOWN", "executor": None,
                                   "reviewer": None, "evidence": []})
        errs = V.validate_ledger(led)
        self.assertTrue(has(errs, "mandatory gates are incomplete: S7"))

    def test_activation_grant_alone_with_incomplete_gates(self):
        led = base_ledger()
        led["authorizations"]["ACTIVATION"].update(
            {"status": "GRANTED", "granted_by": "HUMAN", "approval_ref": "h"})
        self.assertTrue(has(V.validate_ledger(led), "mandatory gates are incomplete"))

    def test_active_requires_grant(self):
        led = activated_ledger()
        led["authorizations"]["ACTIVATION"]["status"] = "NOT_GRANTED"
        self.assertTrue(has(V.validate_ledger(led), "requires a GRANTED"))

    def test_active_requires_verified_budget(self):
        led = activated_ledger()
        led["budget"].update({"verified_available_cents": None})
        self.assertTrue(has(V.validate_ledger(led), "verified available budget"))

    def test_production_task_cannot_start_under_hold(self):
        led = base_ledger()
        t = task_of(led, "PROD-001")
        t.update({"state": "CLAIMED", "generation_counter": 1,
                  "claim": {"token": "t", "generation": 1, "claimed_by": "CHATGPT",
                            "principal": "gh:pub"}})
        self.assertTrue(has(V.validate_ledger(led), "activation is not ACTIVE"))

    def test_staging_tests_need_authorization(self):
        led = base_ledger()
        t = task_of(led, "COLLAB-001")
        t.update({"state": "CLAIMED", "generation_counter": 1,
                  "claim": {"token": "t", "generation": 1, "claimed_by": "CLAUDE",
                            "principal": "gh:exec"}})
        self.assertTrue(has(V.validate_ledger(led), "without STAGING_TEST_AUTH"))

    def test_test_auth_needs_s10_and_narrow_scope(self):
        led = base_ledger()
        led["authorizations"]["STAGING_TEST_AUTH"].update(
            {"status": "GRANTED", "granted_by": "HUMAN", "approval_ref": "h",
             "scope": ["TEST_WRITE"]})
        self.assertTrue(has(V.validate_ledger(led), "S10"))
        led["authorizations"]["STAGING_TEST_AUTH"]["scope"] = ["TEST_WRITE", "PUBLISH"]
        self.assertTrue(has(V.validate_ledger(led), "scope outside"))

    def test_grant_must_come_from_human(self):
        led = activated_ledger()
        led["authorizations"]["ACTIVATION"]["granted_by"] = "CHATGPT"
        self.assertTrue(has(V.validate_ledger(led), "granted by HUMAN"))

    def test_gate_self_review_and_accepted_risk(self):
        led = base_ledger()
        led["gates"]["S4"].update({"status": "PASS", "executor": "CLAUDE",
                                   "reviewer": "CLAUDE", "evidence": [EV]})
        self.assertTrue(has(V.validate_ledger(led), "reviewer must differ"))
        led = base_ledger()
        led["gates"]["S4"].update({"status": "ACCEPTED_RISK", "reviewer": "HUMAN",
                                   "approval_ref": "h", "compensating_controls": []})
        self.assertTrue(has(V.validate_ledger(led), "compensating_controls"))
        led["gates"]["S4"]["compensating_controls"] = ["workflow trigger audit"]
        self.assertEqual(V.validate_ledger(led), [])

    def test_only_reviewer_marks_gate_pass(self):
        led = base_ledger()
        new = bump(led)
        new["gates"]["S1"].update({"status": "PASS", "executor": "CLAUDE",
                                   "reviewer": "CHATGPT", "evidence": [EV]})
        self.assertTrue(has(V.validate_transition(led, new, "CLAUDE"), "only its reviewer"))
        self.assertEqual(V.validate_transition(led, new, "CHATGPT"), [])

    def test_budget_figure_needs_new_evidence(self):
        led = base_ledger()
        new = bump(led)
        new["budget"].update({"verified_available_cents": 900, "verified_by": "CHATGPT",
                              "verified_evidence_ref": "snap-1"})
        self.assertEqual(V.validate_transition(led, new, "CHATGPT"), [])
        again = bump(new)
        again["budget"]["verified_available_cents"] = 1000
        self.assertTrue(has(V.validate_transition(new, again, "CHATGPT"), "new evidence"))


class WaivableGates(unittest.TestCase):
    def waive(self, led, gid):
        led["gates"][gid].update({"status": "ACCEPTED_RISK", "reviewer": "HUMAN",
                                  "approval_ref": "h-risk",
                                  "compensating_controls": ["human-only merges"]})

    def test_only_s4_is_waivable(self):
        self.assertEqual(V.WAIVABLE_GATES, ("S4",))

    def test_every_other_gate_cannot_be_waived(self):
        for gid in V.GATE_IDS:
            if gid == "S4":
                continue
            led = base_ledger()
            self.waive(led, gid)
            self.assertTrue(has(V.validate_ledger(led), "cannot be waived"), gid)

    def test_s4_can_be_waived_by_human_with_controls(self):
        led = base_ledger()
        self.waive(led, "S4")
        self.assertEqual(V.validate_ledger(led), [])

    def test_waived_critical_gate_does_not_count_toward_activation(self):
        led = activated_ledger()
        self.waive(led, "S7")
        errs = V.validate_ledger(led)
        self.assertTrue(has(errs, "cannot be waived"))
        self.assertTrue(has(errs, "mandatory gates are incomplete: S7"))

    def test_waived_s4_counts_toward_activation_when_protection_unavailable(self):
        led = activated_ledger()
        self.waive(led, "S4")
        led["enforcement"]["branch_protection"] = {"status": "UNAVAILABLE", "evidence": []}
        self.assertEqual(V.validate_ledger(led), [])

    def test_agent_cannot_set_accepted_risk(self):
        led = base_ledger()
        new = bump(led)
        self.waive(new, "S4")
        self.assertTrue(has(V.validate_transition(led, new, "CLAUDE"), "only its reviewer"))
        self.assertEqual(V.validate_transition(led, new, "HUMAN"), [])

    def test_test_suite_gate_s13_is_mandatory(self):
        self.assertIn("S13", V.GATE_IDS)
        led = activated_ledger()
        led["gates"]["S13"].update({"status": "UNKNOWN", "executor": None,
                                    "reviewer": None, "evidence": []})
        self.assertTrue(has(V.validate_ledger(led), "mandatory gates are incomplete: S13"))


class IdentityMode(unittest.TestCase):
    def l1_approved(self, review_by="HUMAN"):
        led = to_l1(base_ledger())
        t = task_of(led, "DESIGN-001")
        t.update({"state": "APPROVED", "generation_counter": 1, "evidence": [EV],
                  "claim": {"token": "t", "generation": 1, "claimed_by": "CLAUDE",
                            "principal": "gh:sufiloverumi"},
                  "review": {"reviewer": review_by, "principal": "human",
                             "decision": "PASS", "verified_refs": [H1]}})
        return led

    def test_l1_human_review_is_valid(self):
        self.assertEqual(V.validate_ledger(self.l1_approved()), [])

    def test_l1_rejects_agent_reviewer_assignment(self):
        led = to_l1(base_ledger())
        task_of(led, "DESIGN-001")["reviewer"] = "CHATGPT"
        self.assertTrue(has(V.validate_ledger(led), "assigned reviewer to be HUMAN"))

    def test_l1_rejects_agent_review_record(self):
        led = self.l1_approved(review_by="CHATGPT")
        self.assertTrue(has(V.validate_ledger(led), "requires a HUMAN review record"))

    def test_l1_gate_pass_needs_human_reviewer_and_agent_executor(self):
        led = to_l1(base_ledger())
        led["gates"]["S1"].update({"status": "PASS", "executor": "CLAUDE",
                                   "reviewer": "CHATGPT", "evidence": [EV]})
        self.assertTrue(has(V.validate_ledger(led), "requires HUMAN review"))
        led["gates"]["S1"]["reviewer"] = "HUMAN"
        self.assertEqual(V.validate_ledger(led), [])
        led["gates"]["S1"]["executor"] = "HUMAN"
        errs = V.validate_ledger(led)
        self.assertTrue(has(errs, "reviewer must differ") or has(errs, "executor must be an agent"))

    def test_l2_requires_s11_pass(self):
        led = base_ledger()
        led["gates"]["S11"].update({"status": "UNKNOWN", "executor": None,
                                    "reviewer": None, "evidence": []})
        self.assertTrue(has(V.validate_ledger(led), "L2_DISTINCT requires gate S11"))

    def test_invalid_mode_fails_closed(self):
        led = base_ledger()
        led["identity_mode"] = "SEPARATE"
        errs = V.validate_ledger(led)
        self.assertTrue(has(errs, "identity_mode must be one of"))
        self.assertTrue(has(errs, "assigned reviewer to be HUMAN"))

    def test_only_human_changes_identity_mode(self):
        led = to_l1(base_ledger())
        new = bump(led)
        new["identity_mode"] = "L2_DISTINCT"
        self.assertTrue(has(V.validate_transition(led, new, "CLAUDE"), "only HUMAN may change identity_mode"))
        self.assertEqual(V.validate_transition(led, new, "HUMAN"), [])

    def test_production_authorization_blocked_while_identity_shared(self):
        for mode in ("L1_SHARED", "UNKNOWN"):
            led = activated_ledger()
            led["identity_mode"] = mode
            self.assertTrue(has(V.validate_ledger(led), "not allowed while identity_mode"), mode)


class EnforcementStatus(unittest.TestCase):
    def test_missing_unknown_and_invalid_controls(self):
        led = base_ledger()
        del led["enforcement"]["execution_gateway"]
        led["enforcement"]["magic"] = {"status": "VERIFIED", "evidence": []}
        led["enforcement"]["branch_protection"]["status"] = "ENABLED"
        errs = V.validate_ledger(led)
        self.assertTrue(has(errs, "missing execution_gateway"))
        self.assertTrue(has(errs, "unknown control"))
        self.assertTrue(has(errs, "invalid status"))

    def test_verified_requires_evidence(self):
        led = base_ledger()
        led["enforcement"]["token_least_privilege"] = {"status": "VERIFIED", "evidence": []}
        self.assertTrue(has(V.validate_ledger(led), "VERIFIED requires evidence"))

    def test_active_requires_each_real_control(self):
        for key in ("token_least_privilege", "execution_gateway", "workflow_edit_restriction"):
            led = activated_ledger()
            led["enforcement"][key] = {"status": "UNKNOWN", "evidence": []}
            self.assertTrue(has(V.validate_ledger(led), "enforcement %s" % key), key)

    def test_active_requires_protection_or_s4_risk(self):
        led = activated_ledger()
        led["enforcement"]["branch_protection"] = {"status": "UNAVAILABLE", "evidence": []}
        self.assertTrue(has(V.validate_ledger(led), "branch_protection"))

    def test_agent_cannot_mark_a_control_verified(self):
        led = base_ledger()
        new = bump(led)
        new["enforcement"]["token_least_privilege"] = {
            "status": "VERIFIED", "evidence": [{"type": "HUMAN_STATEMENT", "ref": "x"}]}
        self.assertTrue(has(V.validate_transition(led, new, "CHATGPT"), "only HUMAN may mark"))
        self.assertEqual(V.validate_transition(led, new, "HUMAN"), [])

    def test_agent_may_downgrade_a_control(self):
        led = base_ledger()
        led["enforcement"]["token_least_privilege"] = {
            "status": "VERIFIED", "evidence": [{"type": "HUMAN_STATEMENT", "ref": "x"}]}
        new = bump(led)
        new["enforcement"]["token_least_privilege"]["status"] = "UNKNOWN"
        self.assertEqual(V.validate_transition(led, new, "CLAUDE"), [])

    def test_valid_ledger_message_disclaims_enforcement(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "l.json")
            with open(path, "w") as fh:
                json.dump(base_ledger(), fh)
            out = subprocess.run([sys.executable, os.path.join(HERE, "validate_ledger.py"), path],
                                 capture_output=True, text=True).stdout
        self.assertIn("does not prevent bypass", out)


class RepoFiles(unittest.TestCase):
    def path(self, name):
        return os.path.join(HERE, name)

    def test_shipped_ledger_is_valid_and_on_hold(self):
        p = self.path("TASK_LEDGER.json")
        if not os.path.exists(p):
            self.skipTest("TASK_LEDGER.json not present")
        led = V.load_json(p)
        self.assertEqual(V.validate_ledger(led), [])
        self.assertEqual(led["activation"], "HOLD")

    def read(self, name):
        with open(self.path(name), "r", encoding="utf-8") as fh:
            return fh.read()

    def test_shipped_ledger_content(self):
        p = self.path("TASK_LEDGER.json")
        if not os.path.exists(p):
            self.skipTest("TASK_LEDGER.json not present")
        led = V.load_json(p)
        self.assertEqual(led["identity_mode"], "L1_SHARED")
        self.assertEqual(led["activation"], "HOLD")
        self.assertIn("S13", led["gates"])
        for g in led["gates"].values():
            self.assertNotEqual(g["status"], "PASS")  # nothing is self-certified
        for t in led["tasks"]:
            self.assertEqual(t["reviewer"], "HUMAN", t["id"])
            self.assertEqual(t["state"], "OPEN", t["id"])
        c6 = [t for t in led["tasks"] if t["id"] == "COLLAB-006"][0]
        self.assertIn("agent/claude/collab-006-v2-package", c6["scope"])
        self.assertIn("No pull request", c6["scope"])
        self.assertNotIn("no repository writes", c6["scope"].lower())

    def test_onboarding_uses_canonical_master_directive_path(self):
        import re
        text = self.read("CLAUDE_ONBOARDING.md")
        mentions = [m.start() for m in re.finditer(r"MASTER_DIRECTIVE\.md", text)]
        self.assertTrue(mentions)
        for pos in mentions:
            self.assertEqual(text[max(0, pos - len("omega-one/collaboration/")):pos],
                             "omega-one/collaboration/")

    def test_documents_state_the_revised_rules(self):
        gates = self.read("ACTIVATION_GATES.md")
        self.assertIn("S13", gates)
        self.assertIn("Only S4", gates)
        self.assertIn("Data versus enforcement", self.read("COORDINATION.md"))
        self.assertIn("L1_SHARED", self.read("IDENTITY_POLICY.md"))

    def test_schema_file_parses_and_matches_top_level_keys(self):
        p = self.path("LEDGER_SCHEMA.json")
        if not os.path.exists(p):
            self.skipTest("LEDGER_SCHEMA.json not present")
        schema = V.load_json(p)
        self.assertEqual(set(schema["required"]), V.ALLOWED_TOP)
        self.assertEqual(set(schema["$defs"]["task"]["required"]), V.TASK_KEYS)
        self.assertEqual(set(schema["properties"]["gates"]["required"]), set(V.GATE_IDS))
        self.assertEqual(set(schema["properties"]["enforcement"]["required"]),
                         set(V.ENFORCEMENT_KEYS))

    def test_cli_exit_codes(self):
        led = base_ledger()
        with tempfile.TemporaryDirectory() as d:
            good, bad = os.path.join(d, "g.json"), os.path.join(d, "b.json")
            broken = copy.deepcopy(led)
            broken["tasks"][0]["state"] = "NOPE"
            for path, data in ((good, led), (bad, broken)):
                with open(path, "w") as fh:
                    json.dump(data, fh)
            run = lambda *a: subprocess.run([sys.executable, os.path.join(HERE, "validate_ledger.py")]
                                            + list(a), capture_output=True, text=True).returncode
            self.assertEqual(run(good), 0)
            self.assertEqual(run(bad), 1)
            self.assertEqual(run(os.path.join(d, "missing.json")), 2)


if __name__ == "__main__":
    unittest.main()
