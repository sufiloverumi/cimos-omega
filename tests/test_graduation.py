from dataclasses import replace
from cimos_control.domain import ContentJob,ContentState,GraduationConfig
from cimos_control.graduation import GraduationEvaluator

def jobs(n): return [replace(ContentJob.new('p','c'),state=ContentState.OPTIMIZED,provider_post_id=f'post{i}',public_url=f'https://x/{i}',latest_analytics_id=f'a{i}',optimization_id=f'o{i}') for i in range(n)]

def test_graduation_fails_below_minimum_attempts():
    r=GraduationEvaluator().evaluate(jobs(19),GraduationConfig(),0,0,0,0); assert not r.passed; assert 'minimum_attempts' in r.failed_criteria

def test_graduation_passes_when_all_v1_criteria_pass():
    assert GraduationEvaluator().evaluate(jobs(20),GraduationConfig(),0,0,0,0).passed
