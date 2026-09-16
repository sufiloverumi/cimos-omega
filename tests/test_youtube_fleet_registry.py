import json
from pathlib import Path

CHANNELS = {
    "daas-business.json": ("DAAS Business", "UCRL1MlHlx1OfecFS914N7hQ", "YT_CHANNEL_DAAS_BUSINESS", "YT_REFRESH_DAAS_BUSINESS"),
    "daas-finance.json": ("DAAS Finance", "UCCb-9QMFOAqTRKA5fT70mYg", "YT_CHANNEL_DAAS_FINANCE", "YT_REFRESH_DAAS_FINANCE"),
    "daas-side-hustles.json": ("DAAS Side Hustles", "UClecgMkZd8gcZwwMfD3fphQ", "YT_CHANNEL_DAAS_SIDE_HUSTLES", "YT_REFRESH_DAAS_SIDE_HUSTLES"),
    "daas-reviews.json": ("DAAS Reviews", "UCRkdD6Ah_1QkHUV2FyZwYBA", "YT_CHANNEL_DAAS_REVIEWS", "YT_REFRESH_DAAS_REVIEWS"),
    "daas-live.json": ("DAAS-Live", "UCi6vMs_BPw7mexa3x4wLItQ", "YT_CHANNEL_DAAS_LIVE", "YT_REFRESH_DAAS_LIVE"),
    "daas-reacts.json": ("DAAS-Reacts", "UC0Av1A8yGO1kbuC0FIsEpdg", "YT_CHANNEL_DAAS_REACTS", "YT_REFRESH_DAAS_REACTS"),
    "daas-podcast.json": ("DAAS-Podcast", "UCpsYMVvufjF0TxMYxxMMmmA", "YT_CHANNEL_DAAS_PODCAST", "YT_REFRESH_DAAS_PODCAST"),
    "daas-live-media-group.json": ("DAAS LIVE Media Group LLC", "UCeGXroNr7OPtCgjrFjIq7wg", "YT_CHANNEL_DAAS_LIVE_MEDIA_GROUP", "YT_REFRESH_DAAS_LIVE_MEDIA_GROUP"),
}


def test_all_remaining_youtube_channels_have_isolated_bindings():
    root = Path("config/channels")
    ledgers = set()
    states = set()
    for filename, (name, channel_id, channel_env, refresh_secret) in CHANNELS.items():
        path = root / filename
        assert path.exists(), f"missing registry: {path}"
        cfg = json.loads(path.read_text())
        assert cfg["provider"] == "youtube"
        assert cfg["channel_name"] == name
        assert cfg["expected_channel_id"] == channel_id
        assert cfg["expected_channel_id_env"] == channel_env
        assert cfg["refresh_token_secret"] == refresh_secret
        assert cfg["activation_state"] == "AUTH_PENDING_PROVIDER_VALIDATION"
        assert cfg["provider_ledger"] not in ledgers
        assert cfg["state_file"] not in states
        ledgers.add(cfg["provider_ledger"])
        states.add(cfg["state_file"])
