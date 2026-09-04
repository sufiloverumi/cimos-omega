import json

from cimos_control.producer_cli import run_producer
from tests.test_autonomous_producer import base_payload


def test_cli_writes_valid_render_job_and_telemetry(tmp_path):
    source=tmp_path/'input.json'; output=tmp_path/'producer-job.json'; telemetry=tmp_path/'telemetry.json'
    source.write_text(json.dumps(base_payload()), encoding='utf-8')
    result=run_producer(source, output, telemetry)
    payload=json.loads(output.read_text())
    meta=json.loads(telemetry.read_text())
    assert result==0
    assert payload['producer_state']=='RENDER_PENDING'
    assert meta['status']=='PRODUCER_READY'
    assert meta['demand_id']=='DEM-001'
    assert meta['content_id']==payload['content_id']


def test_cli_is_idempotent_for_same_demand(tmp_path):
    source=tmp_path/'input.json'; source.write_text(json.dumps(base_payload()), encoding='utf-8')
    out1=tmp_path/'one.json'; out2=tmp_path/'two.json'
    run_producer(source,out1,tmp_path/'t1.json'); run_producer(source,out2,tmp_path/'t2.json')
    assert json.loads(out1.read_text())['content_id']==json.loads(out2.read_text())['content_id']
