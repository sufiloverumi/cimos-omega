#!/usr/bin/env python3
"""validate_ledger.py - OMEGA ONE TASK_LEDGER.json (schema v2) validator.

Python standard library only.

Usage:
  python validate_ledger.py LEDGER.json
      Static validation of one ledger.
  python validate_ledger.py NEW.json --previous OLD.json --actor CLAUDE
      Static validation of NEW plus transition validation OLD -> NEW as ACTOR.

Exit codes: 0 valid, 1 invalid, 2 usage or I/O error.

IMPORTANT - VALID DATA IS NOT ENFORCED PERMISSION.
This tool checks that the CONTENT of a proposed ledger is internally consistent
and obeys the rules. Everything in the ledger (owners, reviewers, approvals,
identities, authorizations, gate results, even the word HOLD) is data that the
writer typed. A principal holding a write token can ignore this tool, edit the
ledger by hand, or push to an unprotected branch, and nothing here stops them.
The --actor value is asserted by the caller and is not authenticated. Real
enforcement must come from the repository (branch protection or rulesets), the
token scopes, a gateway that refuses to write unless this validator passes, and
distinct authenticated identities. The ledger's `enforcement` and
`identity_mode` fields record the status of those controls honestly; none of
them is VERIFIED today. See COORDINATION.md, "Data versus enforcement".
"""
import argparse
import json
import re
import sys

SCHEMA_VERSION = 2
ACTORS = ("CLAUDE", "CHATGPT", "HUMAN")
TASK_STATES = ("OPEN", "CLAIMED", "IN_PROGRESS", "IN_REVIEW", "APPROVED",
               "DONE", "BLOCKED", "QUARANTINED", "CANCELLED")
TERMINAL = ("DONE", "CANCELLED")
CLAIM_REQUIRED = ("CLAIMED", "IN_PROGRESS", "IN_REVIEW", "APPROVED", "DONE")
REVIEWER_REQUIRED = ("IN_REVIEW", "APPROVED", "DONE")
REVIEW_REQUIRED = ("APPROVED", "DONE")
EVIDENCE_REQUIRED = ("IN_REVIEW", "APPROVED", "DONE")
PRODUCTION_APPROVAL_STATES = ("IN_PROGRESS", "IN_REVIEW", "APPROVED", "DONE")
NAMESPACES = ("design", "staging_tests", "production")
GATE_IDS = tuple("S%d" % n for n in range(1, 14))
# Only these gates may be satisfied by a human-signed ACCEPTED_RISK. Every other gate
# (access, safe write, lock, budget, isolation, recovery, cross-review, approval,
# trigger audit, identity, kill switch, test-suite verification) must truly PASS.
WAIVABLE_GATES = ("S4",)
GATE_STATUSES = ("UNKNOWN", "PENDING", "PASS", "FAIL", "ACCEPTED_RISK")
SATISFIED = ("PASS", "ACCEPTED_RISK")
EVIDENCE_TYPES = ("COMMIT_SHA", "BLOB_SHA", "RUN_ID", "ARTIFACT_ID",
                  "PROVIDER_ID", "TEST_OUTPUT", "HUMAN_STATEMENT")
HASH_TYPES = ("COMMIT_SHA", "BLOB_SHA")
RESERVATION_STATUSES = ("RESERVED", "RECONCILED", "RELEASED")
EFFECT_STATES = ("INTENT", "SUBMITTED", "CONFIRMED", "QUARANTINED")
AUTH_NAMES = ("STAGING_TEST_AUTH", "ACTIVATION")
AUTH_STATUSES = ("NOT_GRANTED", "GRANTED", "REVOKED")
STAGING_TEST_SCOPES = ("TEST_READ", "TEST_WRITE")
AGENTS = ("CLAUDE", "CHATGPT")
IDENTITY_MODES = ("L2_DISTINCT", "L1_SHARED", "UNKNOWN")
ENFORCEMENT_KEYS = ("branch_protection", "token_least_privilege",
                    "execution_gateway", "workflow_edit_restriction")
ENFORCEMENT_STATUSES = ("UNKNOWN", "UNAVAILABLE", "NOT_BUILT", "VERIFIED")
MAX_CEILING_CENTS = 1000  # USD 10.00 hard ceiling
MAX_TEXT = 1000

ALLOWED_TOP = {"schema_version", "revision", "activation", "identity_mode",
               "enforcement", "budget", "gates", "authorizations", "tasks"}
TASK_KEYS = {"id", "namespace", "title", "owner", "reviewer", "state",
             "depends_on", "generation_counter", "claim", "evidence", "review",
             "budget_reservation", "external_effect", "approval_ref", "scope",
             "next"}

HASH40 = re.compile(r"^[0-9a-f]{40}$")
TASK_ID = re.compile(r"^[A-Z][A-Z0-9]*-[0-9]{3,}$")
MONTH = re.compile(r"^[0-9]{4}-(0[1-9]|1[0-2])$")

# (from_state, to_state) -> roles allowed to perform it
TRANSITIONS = {
    ("OPEN", "CLAIMED"): ("owner",),
    ("CLAIMED", "IN_PROGRESS"): ("owner",),
    ("CLAIMED", "OPEN"): ("human",),
    ("IN_PROGRESS", "IN_REVIEW"): ("owner",),
    ("IN_PROGRESS", "BLOCKED"): ("owner", "human"),
    ("IN_PROGRESS", "QUARANTINED"): ("owner", "human"),
    ("IN_REVIEW", "APPROVED"): ("reviewer",),
    ("IN_REVIEW", "IN_PROGRESS"): ("reviewer",),
    ("APPROVED", "DONE"): ("owner", "human"),
    ("BLOCKED", "OPEN"): ("human",),
    ("QUARANTINED", "OPEN"): ("human",),
}


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _is_str(v):
    return isinstance(v, str) and v.strip() != ""


# ----------------------------------------------------------------- static --

def _check_evidence(items, where, errors):
    refs = []
    if not isinstance(items, list):
        errors.append("%s: evidence must be a list" % where)
        return refs
    for i, item in enumerate(items):
        w = "%s evidence[%d]" % (where, i)
        if not isinstance(item, dict):
            errors.append(w + ": must be an object")
            continue
        etype, ref = item.get("type"), item.get("ref")
        if etype not in EVIDENCE_TYPES:
            errors.append("%s: invalid type %r" % (w, etype))
        if not _is_str(ref):
            errors.append(w + ": missing ref")
            continue
        if etype in HASH_TYPES and not HASH40.match(ref):
            errors.append("%s: %s must be a 40-char lowercase hex SHA" % (w, etype))
        refs.append(ref)
    return refs


def _check_budget(b, errors):
    if not isinstance(b, dict):
        errors.append("budget must be an object")
        return None, None
    ceiling, avail, month = (b.get("ceiling_cents"),
                             b.get("verified_available_cents"), b.get("month"))
    if not (isinstance(month, str) and MONTH.match(month)):
        errors.append("budget.month must look like YYYY-MM (Pacific calendar month)")
    if not _is_int(ceiling) or ceiling <= 0 or ceiling > MAX_CEILING_CENTS:
        errors.append("budget.ceiling_cents must be an integer 1..%d" % MAX_CEILING_CENTS)
        ceiling = None
    if avail is not None:
        if not _is_int(avail) or avail < 0:
            errors.append("budget.verified_available_cents must be null or an integer >= 0")
            avail = None
        elif ceiling is not None and avail > ceiling:
            errors.append("budget.verified_available_cents exceeds the ceiling")
        if not (b.get("verified_by") in ACTORS and _is_str(b.get("verified_evidence_ref"))):
            errors.append("budget: a verified figure needs verified_by and verified_evidence_ref")
    return ceiling, avail


def _check_gates(gates, identity_mode, errors):
    satisfied = {}
    if not isinstance(gates, dict):
        errors.append("gates must be an object")
        return satisfied
    for gid in GATE_IDS:
        if gid not in gates:
            errors.append("gates: missing %s" % gid)
    for gid, g in gates.items():
        if gid not in GATE_IDS:
            errors.append("gates: unknown gate %r" % gid)
            continue
        w = "gate %s" % gid
        if not isinstance(g, dict):
            errors.append(w + ": must be an object")
            continue
        status = g.get("status")
        if status not in GATE_STATUSES:
            errors.append("%s: invalid status %r" % (w, status))
            continue
        ex, rv = g.get("executor"), g.get("reviewer")
        for role, val in (("executor", ex), ("reviewer", rv)):
            if val is not None and val not in ACTORS:
                errors.append("%s: invalid %s %r" % (w, role, val))
        refs = _check_evidence(g.get("evidence", []), w, errors)
        if status == "PASS":
            if ex is None or rv is None:
                errors.append(w + ": PASS requires executor and reviewer")
            elif ex == rv:
                errors.append(w + ": reviewer must differ from executor")
            if not refs:
                errors.append(w + ": PASS requires evidence")
            if identity_mode != "L2_DISTINCT":
                if rv != "HUMAN":
                    errors.append("%s: identity_mode %s requires HUMAN review "
                                  "(agents share one GitHub identity)" % (w, identity_mode))
                if ex not in AGENTS:
                    errors.append(w + ": executor must be an agent whose evidence the HUMAN reviews")
        if status == "ACCEPTED_RISK":
            if gid not in WAIVABLE_GATES:
                errors.append("%s: cannot be waived by ACCEPTED_RISK (waivable gates: %s)"
                              % (w, ", ".join(WAIVABLE_GATES)))
            if rv != "HUMAN":
                errors.append(w + ": ACCEPTED_RISK requires HUMAN reviewer")
            if not _is_str(g.get("approval_ref")):
                errors.append(w + ": ACCEPTED_RISK requires approval_ref")
            cc = g.get("compensating_controls")
            if not (isinstance(cc, list) and cc and all(_is_str(x) for x in cc)):
                errors.append(w + ": ACCEPTED_RISK requires compensating_controls")
        if gid == "S9" and status in SATISFIED and rv != "HUMAN":
            errors.append("gate S9: explicit HUMAN approval required")
        if status == "PASS" or (status == "ACCEPTED_RISK" and gid in WAIVABLE_GATES):
            satisfied[gid] = status
    return satisfied


def _check_auths(auths, errors):
    granted = {}
    if not isinstance(auths, dict):
        errors.append("authorizations must be an object")
        return granted
    for name in AUTH_NAMES:
        if name not in auths:
            errors.append("authorizations: missing %s" % name)
    for name, a in auths.items():
        if name not in AUTH_NAMES:
            errors.append("authorizations: unknown entry %r" % name)
            continue
        if not isinstance(a, dict):
            errors.append("authorization %s: must be an object" % name)
            continue
        status = a.get("status")
        if status not in AUTH_STATUSES:
            errors.append("authorization %s: invalid status %r" % (name, status))
            continue
        if status == "GRANTED":
            if a.get("granted_by") != "HUMAN":
                errors.append("authorization %s: must be granted by HUMAN" % name)
            if not _is_str(a.get("approval_ref")):
                errors.append("authorization %s: GRANTED requires approval_ref" % name)
            granted[name] = True
        scope = a.get("scope", [])
        if not isinstance(scope, list):
            errors.append("authorization %s: scope must be a list" % name)
        elif name == "STAGING_TEST_AUTH":
            bad = [s for s in scope if s not in STAGING_TEST_SCOPES]
            if bad:
                errors.append("authorization STAGING_TEST_AUTH: scope outside "
                              "TEST_READ/TEST_WRITE: %r" % (bad,))
            if status == "GRANTED" and not scope:
                errors.append("authorization STAGING_TEST_AUTH: GRANTED needs explicit scope")
    return granted


def _check_task(t, idx, ids, activation, auth, identity_mode, errors):
    """Validate one task. Returns cents currently RESERVED by this task."""
    if not isinstance(t, dict):
        errors.append("tasks[%d]: must be an object" % idx)
        return 0
    tid = t.get("id")
    w = "task %s" % (tid if _is_str(tid) else "#%d" % idx)
    missing = sorted(TASK_KEYS - set(t))
    extra = sorted(set(t) - TASK_KEYS)
    if missing:
        errors.append("%s: missing fields %s" % (w, ", ".join(missing)))
    if extra:
        errors.append("%s: unknown fields %s" % (w, ", ".join(extra)))
    if not (_is_str(tid) and TASK_ID.match(tid)):
        errors.append(w + ": invalid id (expected e.g. COLLAB-001)")
    elif tid in ids:
        errors.append(w + ": duplicate task id")
    else:
        ids.add(tid)
    for key in ("title", "scope", "next"):
        v = t.get(key)
        if not isinstance(v, str) or len(v) > MAX_TEXT or (key == "title" and not v.strip()):
            errors.append("%s: %s must be a string up to %d chars" % (w, key, MAX_TEXT))

    ns, owner, state = t.get("namespace"), t.get("owner"), t.get("state")
    if ns not in NAMESPACES:
        errors.append("%s: invalid namespace %r" % (w, ns))
    if owner not in ACTORS:
        errors.append(w + ": missing or invalid owner")
    if state not in TASK_STATES:
        errors.append("%s: invalid state %r" % (w, state))
        state = None
    gc = t.get("generation_counter")
    if not _is_int(gc) or gc < 0:
        errors.append(w + ": generation_counter must be an integer >= 0")

    claim = t.get("claim")
    if state == "OPEN" and claim is not None:
        errors.append(w + ": OPEN task must not carry a claim")
    if state in CLAIM_REQUIRED and claim is None:
        errors.append("%s: state %s requires a claim" % (w, state))
    if claim is not None:
        if not isinstance(claim, dict):
            errors.append(w + ": claim must be an object")
            claim = None
        else:
            if not _is_str(claim.get("token")):
                errors.append(w + ": claim.token missing")
            g = claim.get("generation")
            if not _is_int(g) or g < 1:
                errors.append(w + ": claim.generation must be an integer >= 1")
            elif _is_int(gc) and g != gc:
                errors.append("%s: claim generation %d does not match generation_counter %d"
                              % (w, g, gc))
            if claim.get("claimed_by") != owner:
                errors.append(w + ": claim.claimed_by must equal the assigned owner")
            if not _is_str(claim.get("principal")):
                errors.append(w + ": claim.principal missing")

    reviewer = t.get("reviewer")
    if reviewer is not None and reviewer not in ACTORS:
        errors.append("%s: invalid reviewer %r" % (w, reviewer))
    if reviewer is not None and reviewer == owner:
        errors.append(w + ": reviewer must differ from owner")
    if state in REVIEWER_REQUIRED and reviewer is None:
        errors.append("%s: state %s requires an assigned reviewer" % (w, state))
    if identity_mode != "L2_DISTINCT" and reviewer is not None and reviewer != "HUMAN":
        errors.append("%s: identity_mode %s requires the assigned reviewer to be HUMAN"
                      % (w, identity_mode))

    refs = _check_evidence(t.get("evidence", []), w, errors)
    if state in EVIDENCE_REQUIRED and not refs:
        errors.append("%s: state %s requires evidence" % (w, state))

    review = t.get("review")
    if state in REVIEW_REQUIRED and review is None:
        errors.append("%s: state %s requires a review record" % (w, state))
    if review is not None:
        if not isinstance(review, dict):
            errors.append(w + ": review must be an object")
        else:
            rv = review.get("reviewer")
            if rv not in ACTORS:
                errors.append(w + ": review.reviewer invalid")
            if identity_mode != "L2_DISTINCT" and rv != "HUMAN":
                errors.append("%s: identity_mode %s requires a HUMAN review record" % (w, identity_mode))
            if rv is not None and (rv == owner or
                                   (isinstance(claim, dict) and rv == claim.get("claimed_by"))):
                errors.append(w + ": self-approval is not allowed")
            if reviewer is not None and rv != reviewer:
                errors.append(w + ": review.reviewer differs from the assigned reviewer")
            if review.get("decision") not in ("PASS", "FAIL"):
                errors.append(w + ": review.decision must be PASS or FAIL")
            elif state in REVIEW_REQUIRED and review.get("decision") != "PASS":
                errors.append("%s: state %s requires a PASS review" % (w, state))
            rp = review.get("principal")
            if not _is_str(rp):
                errors.append(w + ": review.principal missing")
            elif rv != "HUMAN" and isinstance(claim, dict) and rp == claim.get("principal"):
                errors.append(w + ": review principal equals executor principal (not independent)")
            vr = review.get("verified_refs")
            if not (isinstance(vr, list) and vr and all(_is_str(x) for x in vr)):
                errors.append(w + ": review.verified_refs must list evidence the reviewer re-retrieved")
            else:
                gone = [x for x in vr if x not in refs]
                if gone:
                    errors.append("%s: review.verified_refs not in task evidence: %r" % (w, gone))

    reserved = 0
    res = t.get("budget_reservation")
    if res is not None:
        if not isinstance(res, dict):
            errors.append(w + ": budget_reservation must be an object")
        else:
            amt, rst = res.get("amount_cents"), res.get("status")
            if not _is_int(amt):
                errors.append(w + ": reservation amount_cents must be an integer (cents)")
            elif amt < 0:
                errors.append(w + ": negative budget reservation")
            elif ns != "production" and amt != 0:
                errors.append(w + ": non-production tasks must have zero cost")
            if rst not in RESERVATION_STATUSES:
                errors.append("%s: invalid reservation status %r" % (w, rst))
            if rst == "RESERVED" and _is_int(amt) and amt > 0:
                reserved = amt
            if rst == "RECONCILED":
                act = res.get("actual_cents")
                if not _is_int(act) or act < 0:
                    errors.append(w + ": RECONCILED needs integer actual_cents >= 0")
                elif _is_int(amt) and act > amt:
                    errors.append(w + ": actual cost exceeds the reservation")
                if not _is_str(res.get("evidence_ref")):
                    errors.append(w + ": RECONCILED needs evidence_ref")
            if rst == "RELEASED" and not _is_str(res.get("evidence_ref")):
                errors.append(w + ": RELEASED needs evidence_ref")

    ee = t.get("external_effect")
    if ee is not None:
        if ns != "production":
            errors.append(w + ": only production tasks may record an external effect")
        if not isinstance(ee, dict):
            errors.append(w + ": external_effect must be an object")
        else:
            if not _is_str(ee.get("intent_id")):
                errors.append(w + ": external_effect.intent_id missing")
            es = ee.get("state")
            if es not in EFFECT_STATES:
                errors.append("%s: invalid external_effect.state %r" % (w, es))
            if es == "QUARANTINED" and state != "QUARANTINED":
                errors.append(w + ": a QUARANTINED effect requires a QUARANTINED task")
            if es == "CONFIRMED" and not _is_str(ee.get("provider_id")):
                errors.append(w + ": CONFIRMED effect requires provider_id")

    if ns == "production" and state in PRODUCTION_APPROVAL_STATES \
            and not _is_str(t.get("approval_ref")):
        errors.append(w + ": production work requires a recorded human approval_ref")
    if state not in (None, "OPEN", "CANCELLED"):
        if ns == "production" and activation != "ACTIVE":
            errors.append(w + ": production task past OPEN while activation is not ACTIVE")
        if ns == "staging_tests" and not auth.get("STAGING_TEST_AUTH"):
            errors.append(w + ": staging_tests task past OPEN without STAGING_TEST_AUTH")
    return reserved


def _check_dependencies(tasks, ids, errors):
    graph = {}
    for t in tasks:
        if not isinstance(t, dict) or not _is_str(t.get("id")):
            continue
        deps = t.get("depends_on", [])
        if not isinstance(deps, list) or not all(_is_str(d) for d in deps):
            errors.append("task %s: depends_on must be a list of task ids" % t["id"])
            continue
        for d in deps:
            if d == t["id"]:
                errors.append("task %s: depends on itself" % t["id"])
            elif d not in ids:
                errors.append("task %s: unknown dependency %s" % (t["id"], d))
        graph[t["id"]] = [d for d in deps if d in ids and d != t["id"]]
    color = dict((k, 0) for k in graph)

    def visit(n):
        color[n] = 1
        for m in graph.get(n, []):
            if color.get(m, 0) == 1:
                return True
            if color.get(m, 0) == 0 and visit(m):
                return True
        color[n] = 2
        return False

    for n in list(graph):
        if color[n] == 0 and visit(n):
            errors.append("dependency cycle detected")
            break


def _check_enforcement(enf, errors):
    verified = {}
    if not isinstance(enf, dict):
        errors.append("enforcement must be an object")
        return verified
    for key in ENFORCEMENT_KEYS:
        if key not in enf:
            errors.append("enforcement: missing %s" % key)
    for key, e in enf.items():
        if key not in ENFORCEMENT_KEYS:
            errors.append("enforcement: unknown control %r" % key)
            continue
        if not isinstance(e, dict):
            errors.append("enforcement %s: must be an object" % key)
            continue
        status = e.get("status")
        if status not in ENFORCEMENT_STATUSES:
            errors.append("enforcement %s: invalid status %r" % (key, status))
            continue
        refs = _check_evidence(e.get("evidence", []), "enforcement " + key, errors)
        if status == "VERIFIED":
            if not refs:
                errors.append("enforcement %s: VERIFIED requires evidence" % key)
            verified[key] = True
    return verified


def validate_ledger(ledger):
    """Return a list of error strings; an empty list means statically valid."""
    errors = []
    if not isinstance(ledger, dict):
        return ["ledger must be a JSON object"]
    extra = sorted(set(ledger) - ALLOWED_TOP)
    if extra:
        errors.append("unknown top-level fields: %s" % ", ".join(extra))
    if ledger.get("schema_version") != SCHEMA_VERSION:
        errors.append("schema_version must be %d" % SCHEMA_VERSION)
    rev = ledger.get("revision")
    if not _is_int(rev) or rev < 1:
        errors.append("revision must be an integer >= 1")
    activation = ledger.get("activation")
    if activation not in ("HOLD", "ACTIVE"):
        errors.append("activation must be HOLD or ACTIVE")
    identity_mode = ledger.get("identity_mode")
    if identity_mode not in IDENTITY_MODES:
        errors.append("identity_mode must be one of %s" % ", ".join(IDENTITY_MODES))
        identity_mode = "UNKNOWN"  # fail closed: treat as shared identity
    enforced = _check_enforcement(ledger.get("enforcement"), errors)
    ceiling, available = _check_budget(ledger.get("budget"), errors)
    gates_ok = _check_gates(ledger.get("gates"), identity_mode, errors)
    auth = _check_auths(ledger.get("authorizations"), errors)
    tasks = ledger.get("tasks")
    if not isinstance(tasks, list):
        errors.append("tasks must be a list")
        tasks = []
    ids, reserved_total = set(), 0
    for i, t in enumerate(tasks):
        reserved_total += _check_task(t, i, ids, activation, auth, identity_mode, errors)
    _check_dependencies(tasks, ids, errors)

    if reserved_total > 0:
        if available is None:
            errors.append("reservations exist but the verified available budget is unknown")
        elif reserved_total > available:
            errors.append("reservations (%d cents) exceed verified available budget (%d cents)"
                          % (reserved_total, available))
    if ceiling is not None and reserved_total > ceiling:
        errors.append("reservations exceed the monthly ceiling")

    incomplete = [g for g in GATE_IDS if g not in gates_ok]
    if activation == "ACTIVE" or auth.get("ACTIVATION"):
        if incomplete:
            errors.append("production authorization while mandatory gates are incomplete: %s"
                          % ", ".join(incomplete))
        if available is None:
            errors.append("production authorization requires a verified available budget")
    if identity_mode == "L2_DISTINCT" and "S11" not in gates_ok:
        errors.append("identity_mode L2_DISTINCT requires gate S11 to PASS")
    if activation == "ACTIVE" or auth.get("ACTIVATION"):
        for key in ("token_least_privilege", "execution_gateway", "workflow_edit_restriction"):
            if key not in enforced:
                errors.append("production authorization requires enforcement %s to be VERIFIED" % key)
        if "branch_protection" not in enforced and gates_ok.get("S4") != "ACCEPTED_RISK":
            errors.append("production authorization requires enforcement branch_protection "
                          "VERIFIED or a human ACCEPTED_RISK on gate S4")
        if identity_mode != "L2_DISTINCT":
            errors.append("production authorization is not allowed while identity_mode is %s"
                          % identity_mode)
    if activation == "ACTIVE" and not auth.get("ACTIVATION"):
        errors.append("activation ACTIVE requires a GRANTED ACTIVATION authorization")
    if auth.get("STAGING_TEST_AUTH") and "S10" not in gates_ok:
        errors.append("STAGING_TEST_AUTH cannot be granted before gate S10 (workflow trigger audit)")
    return errors


# ------------------------------------------------------------- transition --

def _actor_allowed(roles, actor, task):
    for role in roles:
        if role == "owner" and actor == task["owner"]:
            return True
        if role == "reviewer" and task.get("reviewer") is not None \
                and actor == task["reviewer"]:
            return True
        if role == "human" and actor == "HUMAN":
            return True
    return False


def _check_task_change(ot, nt, actor, old_tasks):
    w = "task %s" % nt["id"]
    errs = []
    if nt["namespace"] != ot["namespace"]:
        errs.append(w + ": namespace is immutable")
    for field in ("owner", "reviewer", "depends_on", "approval_ref"):
        if nt.get(field) != ot.get(field) and actor != "HUMAN":
            errs.append("%s: only HUMAN may change %s" % (w, field))
    os_, ns_ = ot["state"], nt["state"]
    ogc, ngc = ot["generation_counter"], nt["generation_counter"]

    if os_ != ns_:
        if ns_ == "CANCELLED" and os_ not in TERMINAL:
            roles = ("human",)
        else:
            roles = TRANSITIONS.get((os_, ns_))
        if roles is None:
            errs.append("%s: invalid transition %s -> %s" % (w, os_, ns_))
        elif not _actor_allowed(roles, actor, nt):
            errs.append("%s: actor %s may not move %s -> %s" % (w, actor, os_, ns_))
        if (os_, ns_) == ("OPEN", "CLAIMED"):
            if ngc != ogc + 1:
                errs.append(w + ": claim generation must increase by exactly 1")
            for d in nt.get("depends_on", []):
                if old_tasks.get(d, {}).get("state") != "DONE":
                    errs.append("%s: dependency %s is not DONE" % (w, d))
        else:
            if ngc != ogc:
                errs.append(w + ": generation_counter may only change on OPEN -> CLAIMED")
            if ns_ != "OPEN" and nt["claim"] != ot["claim"]:
                errs.append(w + ": an existing claim may not be altered")
        if ns_ == "IN_REVIEW" and nt["review"] is not None:
            errs.append(w + ": review must be cleared when submitting for review")
        if (os_, ns_) == ("IN_REVIEW", "IN_PROGRESS"):
            r = nt["review"]
            if not (isinstance(r, dict) and r.get("decision") == "FAIL"):
                errs.append(w + ": sending work back requires a FAIL review record")
    else:
        if ngc != ogc:
            errs.append(w + ": generation_counter changed without a claim transition")
        if nt["claim"] != ot["claim"]:
            errs.append(w + ": claim changed without a state transition")

    oe, ne = ot["evidence"], nt["evidence"]
    if ne[:len(oe)] != oe:
        errs.append(w + ": evidence is append-only")
    elif ne != oe:
        if actor not in (nt["owner"], "HUMAN"):
            errs.append(w + ": only the owner (or HUMAN) may add evidence")
        if os_ == "IN_REVIEW":
            errs.append(w + ": evidence is frozen while in review")

    if nt["review"] != ot["review"]:
        r = nt["review"]
        if isinstance(r, dict) and actor != r.get("reviewer"):
            errs.append(w + ": only the reviewing party may write a review")

    if nt["budget_reservation"] != ot["budget_reservation"]:
        o = ot["budget_reservation"]
        if isinstance(o, dict) and o.get("status") in ("RECONCILED", "RELEASED"):
            errs.append(w + ": a RECONCILED or RELEASED reservation is final")
        if actor not in (nt["owner"], "HUMAN"):
            errs.append(w + ": only the owner (or HUMAN) may change a reservation")

    if nt["external_effect"] != ot["external_effect"]:
        if actor not in (nt["owner"], "HUMAN"):
            errs.append(w + ": only the owner (or HUMAN) may change external_effect")
        o, n = ot["external_effect"], nt["external_effect"]
        if isinstance(o, dict) and (not isinstance(n, dict)
                                    or n.get("intent_id") != o.get("intent_id")):
            errs.append(w + ": external_effect.intent_id is immutable once set")
    return errs


def validate_transition(old, new, actor):
    """Validate old -> new when `actor` writes. Returns a list of error strings."""
    if actor not in ACTORS:
        return ["unknown actor %r" % (actor,)]
    old_errors = validate_ledger(old)
    if old_errors:
        return ["previous ledger invalid: " + e for e in old_errors]
    static = validate_ledger(new)
    if static:
        return static
    errors = []
    expected = old["revision"] + 1
    if new["revision"] != expected:
        errors.append("stale or non-sequential revision: expected %d, got %d"
                      % (expected, new["revision"]))
    if new["activation"] != old["activation"] and actor != "HUMAN":
        errors.append("only HUMAN may change activation")
    if new["authorizations"] != old["authorizations"] and actor != "HUMAN":
        errors.append("only HUMAN may change authorizations")
    if new["identity_mode"] != old["identity_mode"] and actor != "HUMAN":
        errors.append("only HUMAN may change identity_mode")
    for key in ENFORCEMENT_KEYS:
        oe, ne = old["enforcement"][key], new["enforcement"][key]
        if oe == ne:
            continue
        if ne["evidence"][:len(oe["evidence"])] != oe["evidence"]:
            errors.append("enforcement %s: evidence is append-only" % key)
        if ne["status"] == "VERIFIED" and oe["status"] != "VERIFIED" and actor != "HUMAN":
            errors.append("enforcement %s: only HUMAN may mark a control VERIFIED" % key)
    ob, nb = old["budget"], new["budget"]
    if (nb["ceiling_cents"], nb["month"]) != (ob["ceiling_cents"], ob["month"]) \
            and actor != "HUMAN":
        errors.append("only HUMAN may change the budget ceiling or month")
    if nb["verified_available_cents"] != ob["verified_available_cents"]:
        if nb.get("verified_by") != actor:
            errors.append("budget figure must be recorded by the actor who verified it")
        if nb.get("verified_evidence_ref") == ob.get("verified_evidence_ref"):
            errors.append("budget figure changed without a new evidence reference")

    for gid in GATE_IDS:
        og, ng = old["gates"][gid], new["gates"][gid]
        if og == ng:
            continue
        oev, nev = og.get("evidence", []), ng.get("evidence", [])
        if nev[:len(oev)] != oev:
            errors.append("gate %s: evidence is append-only" % gid)
        if ng["status"] in SATISFIED and og["status"] != ng["status"] \
                and actor != ng.get("reviewer"):
            errors.append("gate %s: only its reviewer may mark it %s" % (gid, ng["status"]))
        if og["status"] == ng["status"] and ng["status"] in SATISFIED and actor != "HUMAN":
            strip = lambda g: dict((k, v) for k, v in g.items() if k != "evidence")
            if strip(og) != strip(ng):
                errors.append("gate %s: a satisfied gate may only gain evidence" % gid)

    old_tasks = dict((t["id"], t) for t in old["tasks"])
    new_tasks = dict((t["id"], t) for t in new["tasks"])
    for tid in old_tasks:
        if tid not in new_tasks:
            errors.append("task %s was removed (tasks may only be cancelled)" % tid)
    for tid, nt in new_tasks.items():
        ot = old_tasks.get(tid)
        if ot is None:
            if nt["state"] != "OPEN" or nt["generation_counter"] != 0 or nt["claim"] is not None:
                errors.append("task %s: new tasks must start OPEN with generation 0" % tid)
            continue
        errors.extend(_check_task_change(ot, nt, actor, old_tasks))
    return errors


# -------------------------------------------------------------------- CLI --

def _reject_dupes(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError("duplicate JSON key %r" % k)
        d[k] = v
    return d


def _reject_constant(name):
    raise ValueError("non-standard JSON constant %s" % name)


def load_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.loads(fh.read(), object_pairs_hook=_reject_dupes,
                          parse_constant=_reject_constant)


def main(argv=None):
    p = argparse.ArgumentParser(description="Validate an OMEGA ONE ledger (schema v2).")
    p.add_argument("ledger")
    p.add_argument("--previous")
    p.add_argument("--actor", choices=ACTORS)
    a = p.parse_args(argv)
    if a.previous and not a.actor:
        p.error("--actor is required with --previous")
    try:
        new = load_json(a.ledger)
        old = load_json(a.previous) if a.previous else None
    except (OSError, ValueError) as exc:
        print("ERROR: cannot read ledger: %s" % exc)
        return 2
    errors = validate_transition(old, new, a.actor) if a.previous else validate_ledger(new)
    if errors:
        print("INVALID (%d problem%s):" % (len(errors), "" if len(errors) == 1 else "s"))
        for e in errors:
            print("  - " + e)
        return 1
    print("VALID" + (" (transition by %s)" % a.actor if a.previous else ""))
    print("NOTE: valid means the ledger DATA is consistent. It does not prove who wrote it "
          "and does not prevent bypass; see enforcement status in the ledger.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
