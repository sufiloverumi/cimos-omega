from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from .autonomous_producer import ProducerBuildError, build_autonomous_render_payload


def run_producer(input_path: Path, output_path: Path, telemetry_path: Path) -> int:
    try:
        raw=json.loads(input_path.read_text(encoding='utf-8'))
        payload=build_autonomous_render_payload(raw)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding='utf-8')
        telemetry={
            'status':'PRODUCER_READY',
            'demand_id':str(raw['demand']['demand_id']),
            'channel_key':payload['channel_key'],
            'content_id':payload['content_id'],
            'producer_state':payload['producer_state'],
            'attempt':payload['attempt'],
        }
        telemetry_path.parent.mkdir(parents=True, exist_ok=True)
        telemetry_path.write_text(json.dumps(telemetry, indent=2, sort_keys=True), encoding='utf-8')
        return 0
    except (KeyError, ValueError, json.JSONDecodeError, ProducerBuildError) as exc:
        telemetry_path.parent.mkdir(parents=True, exist_ok=True)
        telemetry_path.write_text(json.dumps({'status':'BLOCKED','blocked_reason':str(exc)}, indent=2), encoding='utf-8')
        return 2


def _input_from_env(destination: Path) -> Path:
    raw=os.getenv('CIMOS_PRODUCER_INPUT_JSON','').strip()
    if not raw:
        raise SystemExit('CIMOS_PRODUCER_INPUT_JSON is required when --input is omitted')
    destination.write_text(raw, encoding='utf-8')
    return destination


def main() -> None:
    parser=argparse.ArgumentParser(description='Build one fail-closed CIMOS Producer v1 render job')
    parser.add_argument('--input', type=Path)
    parser.add_argument('--output', type=Path, default=Path('producer-job.json'))
    parser.add_argument('--telemetry', type=Path, default=Path('producer-telemetry.json'))
    args=parser.parse_args()
    source=args.input or _input_from_env(Path('.producer-input.json'))
    raise SystemExit(run_producer(source,args.output,args.telemetry))


if __name__=='__main__':
    main()
