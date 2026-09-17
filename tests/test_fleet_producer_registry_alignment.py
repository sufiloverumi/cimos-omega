import json
from pathlib import Path

from cimos_control.producer_profiles import resolve_producer_profile


def test_every_registered_youtube_fleet_channel_has_a_producer_profile():
    configs = sorted(Path("config/channels").glob("*.json"))
    assert configs, "expected registered channel configs"

    missing = []
    for path in configs:
        channel_key = json.loads(path.read_text(encoding="utf-8"))["channel_key"]
        try:
            resolve_producer_profile(channel_key)
        except ValueError:
            missing.append(channel_key)

    assert missing == [], f"registered fleet channels missing producer profiles: {missing}"
