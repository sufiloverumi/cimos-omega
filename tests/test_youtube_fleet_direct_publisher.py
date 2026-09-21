from pathlib import Path


WORKFLOW = Path('.github/workflows/direct-youtube-publish.yml')

CHANNELS = {
    'DAAS-FACTS': ('YT_CHANNEL_DAAS_FACTS', 'YT_REFRESH_DAAS_FACTS'),
    'SIGNAL-FILES': ('YT_CHANNEL_SIGNAL_FILES', 'YT_REFRESH_SIGNAL_FILES'),
    'MONEY-SYSTEMS': ('YT_CHANNEL_MONEY_SYSTEMS', 'YT_REFRESH_MONEY_SYSTEMS'),
    'DAAS-BUSINESS': ('YT_CHANNEL_DAAS_BUSINESS', 'YT_REFRESH_DAAS_BUSINESS'),
    'DAAS-FINANCE': ('YT_CHANNEL_DAAS_FINANCE', 'YT_REFRESH_DAAS_FINANCE'),
    'DAAS-SIDE-HUSTLES': ('YT_CHANNEL_DAAS_SIDE_HUSTLES', 'YT_REFRESH_DAAS_SIDE_HUSTLES'),
    'DAAS-REVIEWS': ('YT_CHANNEL_DAAS_REVIEWS', 'YT_REFRESH_DAAS_REVIEWS'),
    'DAAS-LIVE': ('YT_CHANNEL_DAAS_LIVE', 'YT_REFRESH_DAAS_LIVE'),
    'DAAS-REACTS': ('YT_CHANNEL_DAAS_REACTS', 'YT_REFRESH_DAAS_REACTS'),
    'DAAS-PODCAST': ('YT_CHANNEL_DAAS_PODCAST', 'YT_REFRESH_DAAS_PODCAST'),
    'DAAS-LIVE-MEDIA-GROUP': ('YT_CHANNEL_DAAS_LIVE_MEDIA_GROUP', 'YT_REFRESH_DAAS_LIVE_MEDIA_GROUP'),
}


def test_direct_publisher_is_fleet_aware_and_fail_closed():
    text = WORKFLOW.read_text()
    assert 'channel_key:' in text, 'workflow_dispatch must require an explicit channel_key'
    assert 'Validate OAuth channel identity before upload' in text
    assert 'channels?part=id&mine=true' in text
    assert "final_av_qa_status')!='FINAL_AV_QA_PASS" in text
    assert "vnext_certified') is not True" in text
    assert 'Provider readback channel mismatch' in text
    assert 'processingStatus' in text
    for channel_key, (channel_var, refresh_secret) in CHANNELS.items():
        assert channel_key in text
        assert channel_var in text
        assert refresh_secret in text


def test_provider_verified_publish_replenishes_durable_demand():
    workflow = Path(".github/workflows/direct-youtube-publish.yml").read_text(encoding="utf-8")
    assert "ensure_successor" in workflow
    assert "ops/production_demand_ledger.json" in workflow
    assert "Replenish successor demand after provider verification" in workflow


def test_successor_ledger_is_staged_before_checkout_to_main():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    stage = 'cp ops/production_demand_ledger.json "$stage/production_demand_ledger.json"'
    checkout = 'git checkout -B cimos-provider-ledger-writeback origin/main'
    assert stage in workflow
    assert checkout in workflow
    assert workflow.index(stage) < workflow.index(checkout), (
        "provider-verified successor ledger must be staged before checkout/rebase can replace the working tree"
    )


def test_workflow_run_no_job_is_a_clean_noop_not_a_publish_failure():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert 'PUBLISH_SKIPPED_NO_JOB' in workflow
    assert 'has_publish_job=false' in workflow
    assert "steps.rendered.outputs.has_publish_job == 'true'" in workflow
    assert 'branches: [main]' in workflow


def test_publisher_uses_registry_channel_id_fallback_and_oauth_preflight():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert "config/channels" in workflow
    assert "registry fallback" in workflow
    assert "OAUTH_REFRESH_REAUTH_REQUIRED" in workflow
