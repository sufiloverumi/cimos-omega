from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ALLOWED_PROVIDERS = {"youtube", "facebook", "tiktok"}
ALLOWED_TRANSPORTS = {"YOUTUBE_NATIVE", "META_NATIVE", "TIKTOK_CONTENT_POSTING_API"}
PASS_VALUES = {
    "final_av_qa_status": {"FINAL_AV_QA_PASS"},
    "typography_status": {"TYPOGRAPHY_QA_PASS"},
    "source_status": {"PASS"},
    "rights_status": {"PASS", "PASS_ORIGINAL_GENERATED_VISUALS_AND_MUSIC"},
}


@dataclass(frozen=True)
class RouteEligibility:
    passed: bool
    status: str
    reasons: tuple[str, ...]


def _required_string(obj: dict[str, Any], field: str) -> str:
    value = str(obj.get(field, "")).strip()
    if not value:
        raise ValueError(f"{field} is required")
    return value


def _validate_route(route: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(route, dict):
        raise ValueError("route must be an object")
    for field in ("content_id", "channel_key", "provider", "transport", "expected_provider_id", "route_fit"):
        _required_string(route, field)
    provider = str(route["provider"]).strip().lower()
    if provider not in ALLOWED_PROVIDERS:
        raise ValueError(f"unsupported provider: {provider}")
    transport = str(route["transport"]).strip()
    if transport not in ALLOWED_TRANSPORTS:
        raise ValueError(f"unsupported transport: {transport}")
    gates = route.get("required_gates")
    if not isinstance(gates, list) or not gates or any(not str(x).strip() for x in gates):
        raise ValueError("required_gates must be a non-empty list")
    return route


def load_route_manifest(path: str | Path) -> dict[str, Any]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    routes = payload.get("routes")
    if not isinstance(routes, list):
        raise ValueError("manifest routes must be a list")
    seen: set[str] = set()
    for route in routes:
        _validate_route(route)
        content_id = str(route["content_id"]).strip()
        if content_id in seen:
            raise ValueError(f"duplicate content_id: {content_id}")
        seen.add(content_id)
    return payload


def get_route_for_content(manifest: dict[str, Any], content_id: str) -> dict[str, Any] | None:
    cid = str(content_id or "").strip()
    matches = [route for route in manifest.get("routes", []) if str(route.get("content_id", "")).strip() == cid]
    if len(matches) > 1:
        raise ValueError(f"duplicate content_id: {cid}")
    return matches[0] if matches else None


def evaluate_route_eligibility(route: dict[str, Any], evidence: dict[str, Any]) -> RouteEligibility:
    _validate_route(route)
    reasons: list[str] = []
    if route.get("enabled") is not True:
        reasons.append("ROUTE_DISABLED")
    if str(route.get("route_fit", "")).strip() != "PASS":
        reasons.append("ROUTE_FIT_NOT_PASS")
    for gate in route["required_gates"]:
        gate = str(gate).strip()
        if gate not in evidence:
            reasons.append(f"GATE_MISSING:{gate}")
            continue
        value = str(evidence.get(gate, "")).strip()
        allowed = PASS_VALUES.get(gate, {"PASS"})
        if value not in allowed:
            reasons.append(f"GATE_FAILED:{gate}")
    return RouteEligibility(
        passed=not reasons,
        status="ROUTE_ELIGIBLE" if not reasons else "ROUTE_HOLD",
        reasons=tuple(reasons),
    )


def verify_provider_identity(route: dict[str, Any], observed_provider_id: str) -> bool:
    _validate_route(route)
    expected = str(route["expected_provider_id"]).strip()
    observed = str(observed_provider_id or "").strip()
    if observed != expected:
        raise RuntimeError(f"provider identity mismatch: expected {expected}, observed {observed or '<none>'}")
    return True
