#!/usr/bin/env python3
import json, sys

def fail(msg):
    print(f"CONTROL_PLANE_FAIL: {msg}")
    sys.exit(1)

reg=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'control-plane/CIMOS_CHANNEL_REGISTRY_CANONICAL_v1.2.json'))
chs=reg.get('channels',[])
ids=[c.get('channel_id') for c in chs]
expected=[f'CH-{i:03d}' for i in range(1,16)]
if len(chs)!=15: fail(f'expected 15 master channels, got {len(chs)}')
if len(set(ids))!=15: fail('duplicate Channel_ID')
if ids!=expected: fail(f'Channel_ID sequence mismatch: {ids}')
for c in chs:
    for k in ('name','platform','platform_channel_id','url','control_state','route_state'):
        if not c.get(k): fail(f"{c['channel_id']} missing {k}")
    if c['platform']!='YOUTUBE': fail(f"{c['channel_id']} master platform must be YOUTUBE")
    if c['route_state']!='CONNECTED': fail(f"{c['channel_id']} is not connected: {c['route_state']}")
    if c.get('publisher',{}).get('type')!='MAKE_YOUTUBE_API': fail(f"{c['channel_id']} publisher is not MAKE_YOUTUBE_API")
    if not c.get('publisher',{}).get('connection_id'): fail(f"{c['channel_id']} missing YouTube connection id")
facts=next(c for c in chs if c['channel_id']=='CH-012')
if facts.get('project2_buffer_route',{}).get('buffer_channel_id')!='6a8c9882ccaf649a670b673c': fail('CH-012 DAAS Facts Buffer route mismatch')
sats=reg.get('project2_satellite_routes',[])
if {(s.get('platform'),s.get('name')) for s in sats}!={('FACEBOOK','Royal7'),('TIKTOK','millionluxury9')}: fail('Project2 satellite route mismatch')
print('CONTROL_PLANE_PASS: 15 canonical YouTube routes connected; Project2 route bindings structurally valid')
