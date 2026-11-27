"""Six-channel registry validation. Read-only; the registry is data, this module checks it."""
from __future__ import annotations

import json
import re
from pathlib import Path
from zoneinfo import ZoneInfo

from .channel_dna import CHANNEL_DNA

REQUIRED = ("DAAS-LUXURY", "DAAS-TECH", "DAAS-FINANCE", "DAAS-BUSINESS", "MONEY-SYSTEMS", "DAAS-FACTS")
SLOT_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
YT_ID_RE = re.compile(r"^UC[A-Za-z0-9_-]{22}$")
LEGACY_FILES = {"DAAS-FINANCE": "daas-finance.json", "DAAS-BUSINESS": "daas-business.json", "MONEY-SYSTEMS": "money-systems.json", "DAAS-FACTS": "daas-facts.json"}
MIN_GAP_MINUTES = 180
DNA_ALIAS = {"MONEY-SYSTEMS": "DAAS-FINANCE"}  # same alias generator_router.py uses for creative profile


def load_registry(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _minutes(slot: str) -> int:
    h, m = slot.split(":")
    return int(h) * 60 + int(m)


def validate_registry(reg: dict, *, legacy_dir: Path = Path("config/channels")) -> list[str]:
    problems: list[str] = []
    chans = {c["channel_key"]: c for c in reg.get("channels", [])}
    if set(chans) != set(REQUIRED) or len(reg.get("channels", [])) != 6:
        problems.append(f"CHANNEL_SET_MISMATCH have={sorted(chans)}")
    try:
        ZoneInfo(reg.get("timezone", ""))
    except Exception:
        problems.append("BAD_TIMEZONE")
    if reg.get("slots_per_channel") != 2 or reg.get("daily_videos_target") != 12:
        problems.append("TARGET_NOT_2_SLOTS_12_DAILY")
    prefixes, ids = set(), {}
    for key, c in chans.items():
        slots = c.get("slots_local", [])
        if len(slots) != 2 or len(set(slots)) != 2 or not all(SLOT_RE.match(s) for s in slots):
            problems.append(f"{key}: NEED_TWO_DISTINCT_VALID_SLOTS {slots}")
        elif abs(_minutes(slots[1]) - _minutes(slots[0])) < MIN_GAP_MINUTES:
            problems.append(f"{key}: SLOTS_LESS_THAN_{MIN_GAP_MINUTES}_MIN_APART")
        if DNA_ALIAS.get(key, key) not in CHANNEL_DNA:
            problems.append(f"{key}: NO_CHANNEL_DNA")
        p = c.get("id_prefix", "")
        if not re.fullmatch(r"[A-Z]{3}", p) or p in prefixes:
            problems.append(f"{key}: BAD_OR_DUPLICATE_ID_PREFIX")
        prefixes.add(p)
        y = c.get("youtube_channel_id")
        if y is not None and not YT_ID_RE.match(y):
            problems.append(f"{key}: BAD_YOUTUBE_ID_FORMAT")
        if y is not None:
            if y in ids:
                problems.append(f"{key}: YOUTUBE_ID_SHARED_WITH {ids[y]}")
            ids[y] = key
        b = c.get("buffer_channel_id")
        if b is not None and not re.fullmatch(r"[0-9a-f]{24}", b):
            problems.append(f"{key}: BAD_BUFFER_CHANNEL_ID_FORMAT")
        if c.get("publish_ready") != (y is not None):
            problems.append(f"{key}: PUBLISH_READY_INCONSISTENT_WITH_ID")
        if key in LEGACY_FILES and (legacy_dir / LEGACY_FILES[key]).is_file():
            legacy = json.loads((legacy_dir / LEGACY_FILES[key]).read_text())
            if legacy.get("expected_channel_id") != y:
                problems.append(f"{key}: YOUTUBE_ID_DIFFERS_FROM_LEGACY_CONFIG")
    return problems


def legacy_slot_report(legacy_dir: Path = Path("config/channels")) -> dict:
    out = {}
    for key, f in LEGACY_FILES.items():
        out[key] = len(json.loads((legacy_dir / f).read_text()).get("cadence_local", []))
    return out


def channel(reg: dict, key: str) -> dict:
    return next(c for c in reg["channels"] if c["channel_key"] == key)
