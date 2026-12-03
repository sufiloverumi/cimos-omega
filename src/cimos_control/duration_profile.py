"""Duration profiles: one place for the length gates of each video format.

"standard" is the production format: 50-60 s video, 50-59 s narration, channel word bounds (config/channels).
"short_30_45" exists only for growth experiment E4 (omega-one/experiments/E4_SHORT_FORMAT.md).

Authorization is fail-closed and stays with the owner: a non-standard format passes editorial screening only when
the ACTIVE editorial policy (the file the owner's OMEGA_AUTO_EDITORIAL token signs) lists it in "allowed_formats".
Rendering a short job proves nothing and publishes nothing; without that policy entry it can never be released.
Batch manifests never contain short jobs, so automatic replenishment cannot pick them up.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Profile:
    name: str
    min_s: float
    max_s: float
    voice_min_s: float
    voice_max_s: float
    voice_target_s: float
    words: tuple[int, int] | None      # None = channel bounds from config/channels


PROFILES = {
    "standard": Profile("standard", 50.0, 60.0, 50.0, 59.0, 54.5, None),
    # Kokoro at speed 0.92 measured about 2.45 words/s on batches 18-30 (135 words -> about 55 s): 78-100 words -> 32-41 s.
    "short_30_45": Profile("short_30_45", 30.0, 45.0, 30.0, 44.0, 38.0, (78, 100)),
}


class FormatUnknown(ValueError):
    pass


def profile_for(job: dict) -> Profile:
    fmt = job.get("format") or "standard"
    if fmt not in PROFILES:
        raise FormatUnknown(f"FORMAT_UNKNOWN {fmt}")
    return PROFILES[fmt]


def policy_allows(policy: dict, fmt: str | None) -> bool:
    fmt = fmt or "standard"
    return fmt == "standard" or fmt in (policy.get("allowed_formats") or [])
