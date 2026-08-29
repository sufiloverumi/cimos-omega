import pytest
from dataclasses import replace
from cimos_control.adapters import AdapterResult
from cimos_control.analytics import AnalyticsService, AnalyticsNotAllowed
from cimos_control.domain import ContentJob, ContentState
from cimos_control.qa import MediaAsset, QAGate
from cimos_control.verification import PublicVerificationService

class Verify:
    def __init__(self,visible): self.visible=visible
    def verify_public(self,pid,cid): return AdapterResult(True,evidence_ref='verify',payload={'public_url':'https://example.com/p','channel_match':True,'visible_publicly':self.visible})
class Analytics:
    def fetch_metrics(self,pid): return AdapterResult(True,evidence_ref='metrics',payload={'views':200,'likes':20,'retention_rate':0.65})

def test_blank_media_fails_qa():
    a=MediaAsset('file:///v.mp4',1080,1920,30,True,True,10,0.95,True,True,False,'c1'); r=QAGate().evaluate(a); assert not r.passed

def test_publish_claim_alone_does_not_verify():
    j=replace(ContentJob.new('p','c'),provider_post_id='post1'); assert not PublicVerificationService().verify(j,Verify(False)).verified

def test_unverified_job_cannot_ingest_analytics():
    with pytest.raises(AnalyticsNotAllowed): AnalyticsService().ingest(ContentJob.new('p','c'),Analytics())

def test_verified_job_ingests_metrics():
    j=replace(ContentJob.new('p','c'),state=ContentState.PUBLIC_VERIFIED,provider_post_id='post1'); assert AnalyticsService().ingest(j,Analytics()).metrics['views']==200
