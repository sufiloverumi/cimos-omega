from dataclasses import replace
from cimos_control.adapters import AdapterResult, healthy
from cimos_control.domain import ContentJob, ContentState
from cimos_control.orchestrator import Orchestrator
from cimos_control.qa import MediaAsset, QAGate
from cimos_control.sqlite_repository import SQLiteControlRepository

class Production:
    def __init__(self): self.calls=0
    def health(self): return healthy()
    def produce(self,cid,idempotency_key): self.calls+=1; return AdapterResult(True,'production-ref','production-evidence')
    def asset(self,cid): return MediaAsset('file:///asset.mp4',1080,1920,30,True,True,10,0.01,True,True,False,cid)
class Render:
    def render(self,cid,idempotency_key): return AdapterResult(True,'render-ref','render-evidence')
class Publish:
    def __init__(self): self.publish_call_count=0
    def publish(self,cid,idempotency_key): self.publish_call_count+=1; return AdapterResult(True,'post-1','publish-evidence')
class Verify:
    def verify_public(self,pid,cid): return AdapterResult(True,evidence_ref='verify-evidence',payload={'public_url':'https://example.com/post-1','channel_match':True,'visible_publicly':True})
class Analytics:
    def __init__(self): self.snapshots={}
    def fetch_metrics(self,pid): return AdapterResult(True,evidence_ref='analytics-evidence',payload={'views':500,'likes':50,'comments':5,'shares':3,'retention_rate':0.62})
    def latest_snapshot(self,cid): return self.snapshots.get(cid)
class Repo(SQLiteControlRepository):
    def __init__(self,path,analytics): super().__init__(path); self.analytics_adapter=analytics
    def save_analytics(self,s): super().save_analytics(s); self.analytics_adapter.snapshots[s.content_id]=s

def harness(tmp_path):
    a=Analytics(); repo=Repo(str(tmp_path/'c.db'),a); p=Production(); pub=Publish(); o=Orchestrator(repo,p,Render(),pub,Verify(),a,QAGate()); return repo,p,pub,o

def test_full_pilot_reaches_optimized_without_manual_state_edits(tmp_path):
    repo,p,pub,o=harness(tmp_path); job=ContentJob.new('pilot-1','channel-1'); repo.create_job(job)
    for _ in range(20):
        job=o.run_once(job.content_id)
        if job.state is ContentState.OPTIMIZED: break
    assert job.state is ContentState.OPTIMIZED
    assert job.public_url and job.provider_post_id and job.latest_analytics_id and job.optimization_id
    assert pub.publish_call_count==1

def test_idempotency_prevents_duplicate_publish(tmp_path):
    repo,p,pub,o=harness(tmp_path); job=replace(ContentJob.new('p','c'),state=ContentState.RENDERED,render_ref='r'); repo.create_job(job)
    o.run_once(job.content_id); o.run_once(job.content_id); o.run_once(job.content_id)
    assert pub.publish_call_count==1
