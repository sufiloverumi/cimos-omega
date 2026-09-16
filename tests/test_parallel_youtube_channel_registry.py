import json
from pathlib import Path


def load(name):
    return json.loads(Path('config/channels', name).read_text())


def test_signal_files_registry_is_isolated():
    c = load('signal-files.json')
    assert c['channel_key'] == 'SIGNAL-FILES'
    assert c['provider'] == 'youtube'
    assert c['expected_channel_id_env'] == 'YT_CHANNEL_SIGNAL_FILES'
    assert c['refresh_token_secret'] == 'YT_REFRESH_SIGNAL_FILES'
    assert c['provider_ledger'] == '.cimos-provider-ledger-signal-files'
    assert c['state_file'] == 'ops/signal_files_autopilot_state.json'


def test_money_systems_registry_is_isolated():
    c = load('money-systems.json')
    assert c['channel_key'] == 'MONEY-SYSTEMS'
    assert c['provider'] == 'youtube'
    assert c['expected_channel_id_env'] == 'YT_CHANNEL_MONEY_SYSTEMS'
    assert c['refresh_token_secret'] == 'YT_REFRESH_MONEY_SYSTEMS'
    assert c['provider_ledger'] == '.cimos-provider-ledger-money-systems'
    assert c['state_file'] == 'ops/money_systems_autopilot_state.json'


def test_channels_do_not_reuse_daas_facts_credentials_or_state():
    s = load('signal-files.json')
    m = load('money-systems.json')
    assert s['refresh_token_secret'] != 'YT_REFRESH_DAAS_FACTS'
    assert m['refresh_token_secret'] != 'YT_REFRESH_DAAS_FACTS'
    assert s['expected_channel_id_env'] != m['expected_channel_id_env']
    assert s['refresh_token_secret'] != m['refresh_token_secret']
    assert s['state_file'] != m['state_file']
    assert s['provider_ledger'] != m['provider_ledger']
