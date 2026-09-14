from __future__ import annotations

from dataclasses import dataclass
from typing import Any


_ALLOWED_PRIMARY = {"YOUTUBE_NATIVE", "META_NATIVE", "TIKTOK_CONTENT_POSTING_API"}
_ALLOWED_FALLBACK = {"BUFFER", "NONE"}


@dataclass(frozen=True)
class RouteEligibilityResult:
    eligible: bool
    status: str
    reasons: tuple[str, ...]
    route_id: str | None
    channel_key: str | None
    platform: str | None
    primary_transport: str | None


def load_route_manifest(data: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("route manifest version must be 1")
    routes = data.get("routes")
    if not isinstance(routes, list):
        raise ValueError("routes must be a list")

    seen: set[str] = set()
    normalized: list[dict[str, Any]] = []
    required = {
        "route_id",
        "channel_key",
        "platform",
        "expected_provider_identity",
        "content_domains",
        "primary_transport",
        "fallback_transport",
        "required_credentials",
        "provider_verified",
        "enabled",
    }
    for raw in routes:
        if not isinstance(raw, dict):
            raise ValueError("route must be an object")
        missing = required - set(raw)
        if missing:
            raise ValueError("route missing fields: " + ",".join(sorted(missing)))
        route_id = str(raw["route_id"]).strip()
        if not route_id:
            raise ValueError("route_id is required")
        if route_id in seen:
            raise ValueError(f"duplicate route_id: {route_id}")
        seen.add(route_id)
        primary = str(raw["primary_transport"]).strip()
        fallback = str(raw["fallback_transport"]).strip()
        if primary not in _ALLOWED_PRIMARY:
            raise ValueError(f"unsupported primary_transport: {primary}")
        if fallback not in _ALLOWED_FALLBACK:
            raise ValueError(f"unsupported fallback_transport: {fallback}")
        domains = raw["content_domains"]
        credentials = raw["required_credentials"]
        if not isinstance(domains, list) or not all(isinstance(x, str) and x.strip() for x in domains):
            raise ValueError("content_domains must be non-empty strings")
        if not isinstance(credentials, list) or not all(isinstance(x, str) and x.strip() for x in credentials):
            raise ValueError("required_credentials must be strings")
        normalized.append(dict(raw, route_id=route_id, primary_transport=primary, fallback_transport=fallback))
    return {"version": 1, "routes": normalized}


def evaluate_publish_eligibility(
    job: dict[str, Any],
    render_evidence: dict[str, Any],
    route_manifest: dict[str, Any],
    route_decision: dict[str, Any],
    auth_state: dict[str, Any],
) -> RouteEligibilityResult:
    reasons: list[str] = []
    content_id = str(job.get("content_id") or "").strip()
    if not content_id:
        reasons.append("CONTENT_ID_MISSING")

    decision_content_id = str(route_decision.get("content_id") or "").strip()
    if content_id and decision_content_id != content_id:
        reasons.append("ROUTE_DECISION_CONTENT_ID_MISMATCH")

    route_id = str(route_decision.get("route_id") or "").strip()
    route = next((r for r in route_manifest.get("routes", []) if r.get("route_id") == route_id), None)
    if route is None:
        reasons.append("ROUTE_NOT_FOUND")
        return RouteEligibilityResult(False, "PUBLISH_HOLD", tuple(reasons), route_id or None, None, None, None)

    if route_decision.get("route_fit_status") != "PASS":
        reasons.append("ROUTE_FIT_NOT_PASS")
    if route.get("enabled") is not True:
        reasons.append("ROUTE_DISABLED")
    if route.get("provider_verified") is not True:
        reasons.append("ROUTE_PROVIDER_NOT_VERIFIED")

    domain = str(route_decision.get("content_domain") or "").strip()
    if domain not in set(route.get("content_domains") or []):
        reasons.append("CONTENT_DOMAIN_NOT_ALLOWED")

    if render_evidence.get("final_av_qa_status") != "FINAL_AV_QA_PASS":
        reasons.append("FINAL_AV_QA_NOT_PASS")
    typography = render_evidence.get("typography_evidence") or {}
    if typography.get("status") != "TYPOGRAPHY_QA_PASS" or typography.get("passed") is not True:
        reasons.append("TYPOGRAPHY_NOT_PASS")
    if not str(render_evidence.get("rights_status") or "").startswith("PASS"):
        reasons.append("RIGHTS_NOT_PASS")
    if (render_evidence.get("source_evidence") or {}).get("status") != "PASS":
        reasons.append("SOURCE_EVIDENCE_NOT_PASS")

    if str(auth_state.get("route_id") or "") != route_id:
        reasons.append("AUTH_ROUTE_MISMATCH")
    expected_identity = str(route.get("expected_provider_identity") or "")
    if str(auth_state.get("provider_identity") or "") != expected_identity:
        reasons.append("PROVIDER_IDENTITY_MISMATCH")
    required_credentials = set(route.get("required_credentials") or [])
    authorized_credentials = set(auth_state.get("authorized_credentials") or [])
    if not required_credentials.issubset(authorized_credentials):
        reasons.append("REQUIRED_CREDENTIALS_NOT_AUTHORIZED")
    if auth_state.get("provider_verified") is not True:
        reasons.append("AUTH_PROVIDER_NOT_VERIFIED")

    eligible = not reasons
    return RouteEligibilityResult(
        eligible=eligible,
        status="PUBLISH_ELIGIBLE" if eligible else "PUBLISH_HOLD",
        reasons=tuple(reasons),
        route_id=route_id,
        channel_key=str(route.get("channel_key") or "") or None,
        platform=str(route.get("platform") or "") or None,
        primary_transport=str(route.get("primary_transport") or "") or None,
    )
