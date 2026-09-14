from pathlib import Path

from cimos_control.queue_producer import (
    build_next_job,
    queue_depth,
    select_unused_source,
    used_topic_ids,
)


def test_queue_depth_counts_only_unrendered_approved_jobs(tmp_path: Path):
    (tmp_path / 'a.json').write_text('{"qa_approved": true, "output_key": "a.mp4"}')
    (tmp_path / 'b.json').write_text('{"qa_approved": false, "output_key": "b.mp4"}')
    assert queue_depth(tmp_path, rendered_keys={'old.mp4'}) == 1


def test_build_next_job_is_unique_vnext_and_not_self_approved():
    job = build_next_job(
        sequence=4,
        source={
            'topic_id': 'sba-size-standards-2026',
            'title': 'SBA Size Standards 2026 — Verify Before You Bid',
            'script': 'word ' * 135,
            'description': 'Evidence-backed small-business update.',
            'post_text': 'Verify current SBA rules before acting.',
            'voice_url': 'https://example.invalid/voice.wav',
            'hook': 'A proposed SBA rule could change eligibility.'
        },
    )
    assert job['content_id'] == 'VN-004-AUTO'
    assert job['output_key'].endswith('VN-004-AUTO.mp4')
    assert job['quality_standard'] == 'CIMOS-QUALITY-VNEXT-1.0'
    assert job['qa_approved'] is False
    assert job['producer_evidence']['source'] == 'deterministic_source_catalog'


def test_build_next_job_rejects_script_outside_locked_word_range():
    try:
        build_next_job(sequence=5, source={
            'topic_id':'bad','title':'Bad','script':'too short',
            'description':'x','post_text':'x','voice_url':'https://example.invalid/v.wav','hook':'x'
        })
    except ValueError as exc:
        assert '130-150 words' in str(exc)
    else:
        raise AssertionError('expected word-count gate')


def test_used_topic_ids_reads_staged_and_approved_jobs(tmp_path: Path):
    (tmp_path / 'a.json').write_text('{"producer_evidence":{"topic_id":"topic-a"}}')
    (tmp_path / 'b.staged.json').write_text('{"producer_evidence":{"topic_id":"topic-b"}}')
    assert used_topic_ids(tmp_path) == {'topic-a', 'topic-b'}


def test_select_unused_source_never_reuses_consumed_topic():
    catalog = [
        {'topic_id': 'topic-a', 'active': True},
        {'topic_id': 'topic-b', 'active': True},
    ]
    assert select_unused_source(catalog, {'topic-a'})['topic_id'] == 'topic-b'
    assert select_unused_source(catalog, {'topic-a', 'topic-b'}) is None


def test_select_unused_source_skips_active_source_that_cannot_build():
    invalid = {
        'topic_id': 'too-long',
        'active': True,
        'title': 'Too long',
        'script': 'word ' * 170,
        'description': 'Evidence-backed update.',
        'post_text': 'Post text.',
        'voice_url': 'https://example.invalid/voice.wav',
        'hook': 'Hook.'
    }
    valid = {
        'topic_id': 'valid',
        'active': True,
        'title': 'Valid',
        'script': 'word ' * 135,
        'description': 'Evidence-backed update.',
        'post_text': 'Post text.',
        'voice_url': 'https://example.invalid/voice.wav',
        'hook': 'Hook.'
    }
    assert select_unused_source([invalid, valid], set())['topic_id'] == 'valid'


def test_existing_waiting_job_blocks_replenishment(tmp_path: Path):
    (tmp_path / 'waiting.json').write_text(
        '{"qa_approved":true,"output_key":"vnext/VN-010-AUTO.mp4"}'
    )
    assert queue_depth(tmp_path) == 1
