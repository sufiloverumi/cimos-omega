"""Risk-based autonomous editorial review (policy editorial-v1). Deterministic, offline, no paid API calls.

Decision per item:
  AUTO_PASS     every mandatory check passes AND the item's risk tier is inside the owner-authorized scope.
  AUTO_CORRECT  only metadata defects that can be repaired deterministically before rendering; repaired, then re-checked.
  ESCALATE      any material, uncertain or uncorrectable finding; quarantined for exceptional human review.

Media-dependent checks read the render record.json (QA results) when available (in CI); locally they use the
production ledger, whose entries exist only for renders that passed the hard technical, final-AV and audio gates.
Authorization: the policy file's SHA-256 prefix must equal repository variable OMEGA_AUTO_EDITORIAL (set by the owner,
admin-only). Changing the policy file therefore revokes authorization until the owner re-authorizes the new version.
"""
from __future__ import annotations

import ast
import hashlib
import os
import json
import operator
import re
from pathlib import Path
from urllib.parse import urlparse

from . import content_dedupe as cd
from . import content_intel as ci
from . import duration_profile
from . import job_spec as js

POLICY_PATH = Path("omega-one/policy/editorial_policy_v1.json")
EVIDENCE_PATH = Path("omega-one/policy/editorial_evidence.json")

TIER = {"DAAS-FACTS": "A", "DAAS-TECH": "A", "DAAS-LUXURY": "A", "DAAS-BUSINESS": "B", "DAAS-FINANCE": "C", "MONEY-SYSTEMS": "C"}
CTA_NAME = {"DAAS-FACTS": "DAAS Facts", "DAAS-TECH": "DAAS Tech", "DAAS-LUXURY": "DAAS Luxury", "DAAS-BUSINESS": "DAAS Business",
            "DAAS-FINANCE": "DAAS Finance", "MONEY-SYSTEMS": "The Money Systems"}

# ---- source reliability ---------------------------------------------------------------------------------------------
OFFICIAL = re.compile(r"(\.gov$|\.mil$|^usgs\.gov|investor\.gov|consumerfinance\.gov|finra\.org$|naic\.org$|sec\.gov$|noaa\.gov|nasa\.gov|"
                      r"nist\.gov|loc\.gov|usb\.org$|fidoalliance\.org$|gia\.edu$|openstax\.org$|ige\.ch$|fhs\.swiss$|"
                      r"\.edu$|ecfr\.gov|federalregister\.gov|govinfo\.gov)")
REGULATOR = re.compile(r"(investor\.gov|sec\.gov|finra\.org|consumerfinance\.gov|naic\.org|ftc\.gov|federalreserve\.gov|fdic\.gov|irs\.gov)$")
WEAK = re.compile(r"(wikipedia\.|reddit\.|quora\.|forums?\.|medium\.com|blogspot\.|tiktok\.|youtube\.)")


def domain(url: str) -> str:
    h = (urlparse(url).hostname or "").lower()
    return h[4:] if h.startswith("www.") else h


def source_tier(url: str) -> str:
    d = domain(url)
    if OFFICIAL.search(d):
        return "official"
    if WEAK.search(d) or d.startswith("webarchive."):
        return "weak" if WEAK.search(d) else "archive"
    return "publisher"


# ---- language and compliance lexicons -------------------------------------------------------------------------------
FIN_PROHIBITED = re.compile(r"\b(guaranteed? (returns?|profits?|income)|risk[- ]free|can't lose|cannot lose|you will (make|earn|get rich)|"
                            r"get rich|double your money (fast|quickly)|best investment|buy now|sure thing|financial freedom in)\b", re.I)
CLICKBAIT = re.compile(r"\b(you won'?t believe|shocking|insane|mind[- ]blowing|this one trick|doctors hate|secret they don'?t want)\b", re.I)
HEALTH = re.compile(r"\b(cures?|treats?|prevents?) (cancer|disease|covid|diabetes|anxiety|depression)\b", re.I)
FIN_DISCLAIMER = re.compile(r"education, not (investment )?advice", re.I)
MON_DISCLAIMER = re.compile(r"education only", re.I)

# ---- figure extraction and verification -----------------------------------------------------------------------------
UNITS = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
         "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
         "nineteen": 19}
TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
SCALES = {"hundred": 100, "thousand": 1_000, "million": 1_000_000}
UNIT_WORDS = re.compile(r"^(percent|percentage|hours?|years?|months?|days?|seconds?|minutes?|meters?|metres?|microns?|miles?|"
                        r"dollars?|watts?|gigabits?|megabits?|standards?|codewords?|units?|customers?|times?)$")


def _words_to_number(ws: list[str]) -> float | None:
    total, cur, frac, in_frac, seen = 0, 0, "", False, False
    for w in ws:
        if w == "point":
            in_frac = True
            continue
        if in_frac:
            if w in UNITS and UNITS[w] < 10:
                frac += str(UNITS[w]); continue
            return None
        if w in UNITS:
            cur += UNITS[w]
        elif w in TENS:
            cur += TENS[w]
        elif w == "hundred":
            cur = (cur or 1) * 100
        elif w in ("thousand", "million"):
            total += (cur or 1) * SCALES[w]; cur = 0
        else:
            return None
        seen = True
    if not seen:
        return None
    v = total + cur
    return float(f"{v}.{frac}") if frac else float(v)


def script_figures(script: str, every: bool = False) -> list[dict]:
    """Material figures: multi-word spelled numbers, or any number followed by a unit word. Small counts in prose are ignored."""
    toks = re.findall(r"[a-z]+|\d+(?:,\d{3})*(?:\.\d+)?|[.,;:?!]", script.lower().replace("-", " "))
    out, i = [], 0
    numwords = set(UNITS) | set(TENS) | set(SCALES) | {"point"}
    while i < len(toks):
        t = toks[i]
        if t[0].isdigit():
            val, span = float(t.replace(",", "")), [t]
            j = i + 1
        elif t in numwords and t != "point":
            j = i
            while j < len(toks) and (toks[j] in numwords or (toks[j] == "and" and j + 1 < len(toks) and toks[j + 1] in numwords)):
                j += 1
            span = [w for w in toks[i:j] if w != "and"]
            val = _words_to_number(span)
            if val is None:
                i += 1; continue
        else:
            i += 1; continue
        unit = toks[j] if j < len(toks) else ""
        vague = i > 0 and toks[i - 1] in ("few", "several", "couple", "many")     # "a few hundred dollars" is not a figure
        if every or (not vague and (len(span) >= 2 or UNIT_WORDS.match(unit) or val > 19)):
            out.append({"text": " ".join(span + ([unit] if UNIT_WORDS.match(unit) else [])), "value": val,
                        "percent": unit in ("percent", "percentage")})
        i = max(j, i + 1)
    return out


def text_numbers(text: str) -> list[float]:
    nums = [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*(?:\.\d+)?", text)]
    nums += [f["value"] for f in script_figures(text, every=True)]
    return nums


_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Pow: operator.pow,
        ast.USub: operator.neg}


def safe_eval(expr: str) -> float:
    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.operand))
        raise ValueError("ONLY_ARITHMETIC_ALLOWED")
    return float(ev(ast.parse(expr, mode="eval")))


def _close(a: float, b: float, tol: float) -> bool:
    return abs(a - b) <= max(tol * max(abs(a), abs(b)), 1e-9)


def figure_coverage(job: dict, evidence: dict) -> tuple[list[str], list[str]]:
    """Every material figure must be stated in a source's 'supports' note, or be the result of a recorded computation
    (arithmetic re-run here), or appear in the title of a cited source. Returns (verified, unverified)."""
    pool = []
    for s in job.get("sources", []):
        pool += text_numbers(str(s.get("supports", ""))) + text_numbers(str(s.get("title", "")))
    pool += [n for e in evidence.get("supports", []) for n in text_numbers(e.get("note", ""))]
    computed, operands = [], []
    for c in evidence.get("computed", []):
        v = safe_eval(c["expr"])
        if "states" in c and not _close(v, float(c["states"]), 0.02):
            raise ValueError(f"COMPUTATION_DISAGREES {c['expr']}={v} vs stated {c['states']}")
        computed.append(v)
        operands += [float(x) for x in re.findall(r"\d+(?:\.\d+)?", c["expr"])]
    pool += operands          # inputs of a re-verified worked example (hypothetical values, arithmetic checked)
    ok, bad = [], []
    for f in script_figures(job.get("script", "")):
        v = f["value"]
        cands = [v, v / 1000, v * 1000] if v >= 1000 else [v]
        hit = any(_close(x, p, 0.02) for x in cands for p in pool) or any(_close(v, c, 0.02) for c in computed)
        (ok if hit else bad).append(f["text"])
    return ok, bad


# ---- the review -----------------------------------------------------------------------------------------------------
def _token_for(path: Path) -> str:
    m = re.search(r"_v(\d+)\.json$", path.name)
    return f"v{m.group(1) if m else 1}:" + hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def active_policy_path() -> Path:
    """The policy file the owner's authorization token signs. The workflow exports the repository variable
    OMEGA_AUTO_EDITORIAL as AUTH. If no policy file matches, v1 is returned, whose token then fails the workflow's
    equality check (fail closed). An edit to any policy file changes its token and revokes its authorization."""
    auth = os.environ.get("AUTH") or os.environ.get("OMEGA_AUTO_EDITORIAL") or ""
    for f in sorted(POLICY_PATH.parent.glob("editorial_policy_v*.json")):
        if auth and _token_for(f) == auth:
            return f
    return POLICY_PATH


def load_policy(path: Path | None = None) -> dict:
    return json.loads((path or active_policy_path()).read_text(encoding="utf-8"))


def policy_token(path: Path | None = None) -> str:
    return _token_for(path or active_policy_path())


def review(job: dict, *, policy: dict, all_jobs: list[dict], evidence: dict, produced: dict | None = None,
           record: dict | None = None, legacy: bool = False) -> dict:
    """One item. `produced` = ledger entry if rendered; `record` = render record.json (CI only)."""
    cid, key = job["content_id"], job["channel_key"]
    tier = TIER.get(key, "C")
    block, warn, fix = [], [], []
    ev = evidence.get(cid, {})
    if not duration_profile.policy_allows(policy, job.get("format")):
        block.append(f"FORMAT_NOT_AUTHORIZED_BY_POLICY {job.get('format')}")   # experiment formats need the owner's policy

    # identity and spec
    prefix = {"DAAS-FACTS": "FAC", "DAAS-TECH": "TEC", "DAAS-LUXURY": "LUX", "DAAS-BUSINESS": "BIZ", "DAAS-FINANCE": "FIN",
              "MONEY-SYSTEMS": "MON"}.get(key)
    if prefix is None or not cid.startswith(prefix + "-"):
        block.append(f"CHANNEL_IDENTITY content_id {cid} vs channel {key}")
    name = CTA_NAME.get(key, "")
    if name and f"Follow {name}" not in job.get("script", ""):
        block.append(f"CTA_NAMES_WRONG_CHANNEL want 'Follow {name}'")
    for other, nm in CTA_NAME.items():
        if other != key and f"Follow {nm} " in job.get("script", "") + " ":
            block.append(f"SCRIPT_NAMES_OTHER_CHANNEL {nm}")
    if job.get("ai_disclosure") != "REQUIRED":
        block.append("AI_DISCLOSURE_NOT_REQUIRED")  # synthetic voice + generated visuals: YouTube altered/synthetic label applies

    # originality
    dups = [p for p in cd.find_duplicates(job, [j for j in all_jobs if j.get("content_id") != cid])]
    block += [f"DUPLICATE {d}" for d in dups]

    # sources
    srcs = job.get("sources", []) + [{"url": e["url"], "title": e.get("title", ""), "supports": e.get("note", "")}
                                     for e in ev.get("supports", [])]
    tiers = [source_tier(s.get("url", "")) for s in srcs]
    if len({s.get("url") for s in srcs}) < 2:
        block.append("SOURCES_LT_2")
    if tiers and all(t in ("weak", "archive") for t in tiers):
        block.append("NO_RELIABLE_SOURCE")
    if "official" not in tiers and "publisher" not in tiers:
        warn.append("NO_PRIMARY_SOURCE")
    if tier == "C" and not any(REGULATOR.search(domain(s.get("url", ""))) or domain(s.get("url", "")).endswith(".gov") for s in srcs):
        block.append("TIER_C_NEEDS_REGULATOR_OR_GOV_SOURCE")
    if any(t == "weak" for t in tiers):
        warn.append("WEAK_SOURCE_PRESENT")

    # factual figures
    try:
        verified, unverified = figure_coverage(job, ev)
    except (ValueError, SyntaxError, ZeroDivisionError) as e:
        verified, unverified = [], [f"EVIDENCE_EXPR_INVALID {e}"]
    for u in unverified:
        (block if tier == "C" else warn).append(f"FIGURE_UNVERIFIED '{u}'")

    # compliance language
    text = " ".join([job.get("title", ""), job.get("description", ""), job.get("script", "")])
    for rx, tag in ((CLICKBAIT, "CLICKBAIT"), (HEALTH, "HEALTH_CLAIM")):
        if rx.search(text):
            block.append(f"{tag} '{rx.search(text).group(0)}'")
    if tier == "C" and FIN_PROHIBITED.search(text):
        block.append(f"FINANCE_PROHIBITED '{FIN_PROHIBITED.search(text).group(0)}'")
    if key == "DAAS-FINANCE":
        if not FIN_DISCLAIMER.search(job.get("script", "")):
            block.append("FIN_SCRIPT_DISCLAIMER_MISSING")  # spoken disclaimer: a script change, never auto-corrected
        if not re.search(r"not investment advice|education only", job.get("description", ""), re.I):
            fix.append(("description", "append", " Education only, not investment advice."))
    if key == "MONEY-SYSTEMS" and not MON_DISCLAIMER.search(job.get("description", "")):
        fix.append(("description", "append", " Education only."))

    # metadata / SEO
    title = job.get("title", "")
    if not 1 <= len(title) <= 100:
        block.append("TITLE_LENGTH")
    elif len(title) > 70:
        warn.append("TITLE_OVER_70_CHARS")
    tags = job.get("hashtags", [])
    brand = {"DAAS-FACTS": "#DAASFacts", "DAAS-TECH": "#DAASTech", "DAAS-LUXURY": "#DAASLuxury", "DAAS-BUSINESS": "#DAASBusiness",
             "DAAS-FINANCE": "#DAASFinance", "MONEY-SYSTEMS": "#TheMoneySystems"}[key]
    if brand not in tags:
        fix.append(("hashtags", "add", brand))
    if len(tags) > 5:
        fix.append(("hashtags", "trim", 5))
    if len(job.get("tags", [])) < 3:
        warn.append("TAGS_LT_3")
    q = set(re.findall(r"[a-z0-9]+", job.get("seo", {}).get("primary_query", "").lower())) - cd.STOP
    if q and not q & set(re.findall(r"[a-z0-9]+", (title + " " + " ".join(job.get("tags", []))).lower())):
        warn.append("PRIMARY_QUERY_NOT_IN_TITLE_OR_TAGS")
    if "Source" not in job.get("description", ""):
        warn.append("DESCRIPTION_LACKS_SOURCES")

    # package and retention
    if not legacy:
        block += ci.package_problems(job)
        hook = (job.get("intelligence") or {}).get("hook", "")
        if len(hook.split()) > 22:
            warn.append("HOOK_OVER_22_WORDS")

    # captions and visuals (rights: in-house diagram kinds only)
    for i, s in enumerate(job.get("scenes", [])):
        if len(str(s.get("text", "")).split()) > 12:
            warn.append(f"SCENE_{i}_CAPTION_OVER_12_WORDS")
        if (s.get("visual") or {}).get("kind") not in (None, "number", "bars", "formula", "flow", "compare", "timeline", "checklist"):
            block.append(f"SCENE_{i}_VISUAL_NOT_IN_HOUSE")

    # media (only when rendered)
    media = "NOT_RENDERED"
    if produced:
        media = "LEDGER_GATES_PASSED"
        if produced.get("script_sha256") and produced["script_sha256"] != js.script_hash(job.get("script", "")):
            block.append("RENDER_SCRIPT_HASH_MISMATCH (script changed after render)")
        d = produced.get("duration_s")
        try:
            prof = duration_profile.profile_for(job)
        except duration_profile.FormatUnknown as e:
            block.append(str(e)); prof = duration_profile.PROFILES["standard"]
        if d is None or not prof.min_s <= d <= prof.max_s:
            block.append(f"DURATION_OUT_OF_GATE {d}")
        if record:
            qa = record.get("qa") or {}
            media = "RECORD_QA_CHECKED"
            if qa.get("verdict") != "ELIGIBLE_FOR_EDITORIAL_REVIEW":
                block.append(f"MEDIA_QA_VERDICT {qa.get('verdict')}")
            if record.get("sha256") != produced.get("media_sha256"):
                block.append("RECORD_HASH_NOT_LEDGER_HASH")
            aq = qa.get("audio_qa") or {}
            benign = all(w.startswith(("LEADING_SILENCE", "TRAILING_SILENCE")) for w in aq.get("warnings", []))
            if aq.get("status") == "WARN" and (tier == "C" or not benign):
                block.append(f"AUDIO_WARN {aq.get('warnings')}")
            elif aq.get("status") == "WARN":
                warn.append(f"AUDIO_WARN_BENIGN {aq.get('warnings')}")

    # decision
    scope = set(policy.get("auto_pass_tiers", []))
    if block:
        decision = "ESCALATE"
    elif fix and not produced:
        decision = "AUTO_CORRECT"
    elif fix and produced:
        decision = "ESCALATE"; block.append("METADATA_FIX_NEEDS_RERENDER_RECORD " + str(fix))
    elif tier not in scope:
        decision = "ESCALATE"; block.append(f"TIER_{tier}_OUTSIDE_AUTHORIZED_SCOPE")
    elif tier == "C" and warn:
        decision = "ESCALATE"; block.append("TIER_C_ALLOWS_NO_WARNINGS")
    else:
        decision = "AUTO_PASS"
    sample = None
    if decision == "AUTO_PASS":
        n = policy.get("sample_one_in", {}).get(tier, 10)
        if int(hashlib.sha256(f"{policy.get('version')}:{cid}".encode()).hexdigest(), 16) % n == 0:
            sample = policy.get("sample_mode", {}).get(tier, "post_publication")
    return {"content_id": cid, "channel_key": key, "tier": tier, "decision": decision, "blocking": block, "warnings": warn,
            "corrections": [list(f) for f in fix], "figures_verified": verified, "media": media, "sample": sample}


def apply_corrections(job: dict, corrections: list) -> dict:
    j = json.loads(json.dumps(job))
    for field, op, val in corrections:
        if field == "description" and op == "append" and val.strip() not in j["description"]:
            j["description"] = j["description"].rstrip() + val
        elif field == "hashtags" and op == "add" and val not in j["hashtags"]:
            j["hashtags"] = (j["hashtags"][:4] + [val]) if len(j["hashtags"]) >= 5 else j["hashtags"] + [val]
        elif field == "hashtags" and op == "trim":
            j["hashtags"] = j["hashtags"][:val]
    return j


def review_all(jobs: list[dict], produced: dict, policy: dict, evidence: dict, records: dict | None = None,
               only: set | None = None) -> list[dict]:
    out = []
    for j in jobs:
        if only is not None and j["content_id"] not in only:
            continue
        legacy = "intelligence" not in j
        r = review(j, policy=policy, all_jobs=jobs, evidence=evidence, produced=produced.get(j["content_id"]),
                   record=(records or {}).get(j["content_id"]), legacy=legacy)
        if r["decision"] == "AUTO_CORRECT":           # repair, then re-validate the affected item only
            fixed = apply_corrections(j, r["corrections"])
            r2 = review(fixed, policy=policy, all_jobs=jobs, evidence=evidence, produced=None, legacy=legacy)
            r2["corrected_from"] = r["corrections"]
            r2["decision"] = r2["decision"] if r2["decision"] != "AUTO_CORRECT" else "ESCALATE"
            r2["_fixed_job"] = fixed
            r = r2
        out.append(r)
    return out


def main(argv=None) -> int:
    import argparse
    import sys
    a = argparse.ArgumentParser(description="editorial-v1 review")
    a.add_argument("cmd", choices=["evaluate", "token"])
    a.add_argument("--production", default="")
    a.add_argument("--records", default="", help="dir with produced-*/record.json (CI)")
    a.add_argument("--only", default="", help="comma-separated content ids")
    a.add_argument("--out", default="")
    a.add_argument("--apply-corrections", action="store_true", help="write AUTO_CORRECT fixes into unrendered job files")
    n = a.parse_args(argv)
    if n.cmd == "token":
        print(policy_token()); return 0
    jobs = cd.load_jobs()
    produced = json.loads(Path(n.production).read_text())["produced"] if n.production else {}
    records = {}
    if n.records:
        for p in Path(n.records).glob("**/record.json"):
            r = json.loads(p.read_text()); records[r.get("content_id")] = r
    evidence = json.loads(EVIDENCE_PATH.read_text()) if EVIDENCE_PATH.is_file() else {}
    res = review_all(jobs, produced, load_policy(), evidence, records, set(n.only.split(",")) if n.only else None)
    if n.apply_corrections:
        for r in res:
            fj = r.get("_fixed_job")
            if fj and r["decision"] == "AUTO_PASS" and r["content_id"] not in produced:
                Path(fj["_path"]).write_text(json.dumps({k: v for k, v in fj.items() if k != "_path"}, indent=2, ensure_ascii=False) + "\n")
    clean = [{k: v for k, v in r.items() if not k.startswith("_")} for r in res]
    s = json.dumps({"policy": load_policy().get("version"), "token": policy_token(), "results": clean}, indent=2, ensure_ascii=False)
    (Path(n.out).write_text(s + "\n") if n.out else sys.stdout.write(s + "\n"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
