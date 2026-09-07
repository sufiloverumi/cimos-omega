#!/usr/bin/env python3
import json
import sys
from pathlib import Path


def fail(msg):
    print(f"CONTROL_PLANE_FAIL: {msg}")
    sys.exit(1)


registry_path = Path(sys.argv[1] if len(sys.argv) > 1 else 'control-plane/CIMOS_CHANNEL_REGISTRY_CANONICAL_v1.2.json')
governance_path = Path(sys.argv[2] if len(sys.argv) > 2 else 'config/ace-omega-cimos-governance-v1.json')

reg = json.loads(registry_path.read_text(encoding='utf-8'))
chs = reg.get('channels', [])
ids = [c.get('channel_id') for c in chs]
expected = [f'CH-{i:03d}' for i in range(1, 16)]
if len(chs) != 15:
    fail(f'expected 15 master channels, got {len(chs)}')
if len(set(ids)) != 15:
    fail('duplicate Channel_ID')
if ids != expected:
    fail(f'Channel_ID sequence mismatch: {ids}')
for c in chs:
    for k in ('name', 'platform', 'platform_channel_id', 'url', 'control_state', 'route_state'):
        if not c.get(k):
            fail(f"{c['channel_id']} missing {k}")
    if c['platform'] != 'YOUTUBE':
        fail(f"{c['channel_id']} master platform must be YOUTUBE")
    if c['route_state'] != 'CONNECTED':
        fail(f"{c['channel_id']} is not connected: {c['route_state']}")
    if c.get('publisher', {}).get('type') != 'MAKE_YOUTUBE_API':
        fail(f"{c['channel_id']} publisher is not MAKE_YOUTUBE_API")
    if not c.get('publisher', {}).get('connection_id'):
        fail(f"{c['channel_id']} missing YouTube connection id")

facts = next(c for c in chs if c['channel_id'] == 'CH-012')
if facts.get('project2_buffer_route', {}).get('buffer_channel_id') != '6a8c9882ccaf649a670b673c':
    fail('CH-012 DAAS Facts Buffer route mismatch')
sats = reg.get('project2_satellite_routes', [])
if {(s.get('platform'), s.get('name')) for s in sats} != {('FACEBOOK', 'Royal7'), ('TIKTOK', 'millionluxury9')}:
    fail('Project2 satellite route mismatch')

if not governance_path.exists():
    fail('ACE governance contract missing')
gov = json.loads(governance_path.read_text(encoding='utf-8'))
if gov.get('status') != 'ACTIVE_GOVERNANCE_CONTRACT':
    fail('ACE governance contract is not active')
required_roles = {'ACE', 'OMEGA_PRIME', 'CIMOS', 'CRPRA', 'SI'}
if not required_roles.issubset(set(gov.get('roles', {}))):
    fail('ACE governance required roles missing')
truth = gov.get('truth_substrate', {})
if truth.get('name') != 'RTC_FACTS':
    fail('RTC_FACTS truth substrate missing')
precedence = truth.get('evidence_precedence', [])
if not precedence or precedence[0] != 'PROVIDER_API':
    fail('PROVIDER_API must be highest evidence precedence')
required_manifest = {
    'MISSION_ID', 'JOB_ID', 'CONTENT_ID', 'AGENT_RUN_ID', 'ATTEMPT_ID',
    'STATE', 'NEXT_ACTION', 'PROVIDER_ID', 'EVIDENCE_REF', 'LAST_VERIFIED_AT'
}
if not required_manifest.issubset(set(gov.get('execution_manifest_required', []))):
    fail('ACE execution manifest contract incomplete')
if 'PUBLISHED_VERIFIED' not in set(gov.get('terminal_states', [])):
    fail('PUBLISHED_VERIFIED terminal state missing')
if 'BLOCKED_ROOT_CAUSE_VERIFIED' not in set(gov.get('terminal_states', [])):
    fail('BLOCKED_ROOT_CAUSE_VERIFIED terminal state missing')
if 'FAKE_SUCCESS' not in set(gov.get('forbidden_terminal_states', [])):
    fail('FAKE_SUCCESS must be forbidden')
if not gov.get('idempotency', {}).get('rule'):
    fail('idempotency rule missing')

print('CONTROL_PLANE_PASS: 15 canonical YouTube routes connected; Project2 bindings valid; ACE/RTC governance contract enforced')
