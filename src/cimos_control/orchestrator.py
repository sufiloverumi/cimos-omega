from __future__ import annotations
from dataclasses import replace
from uuid import uuid4
from .domain import *
from .state_machine import StateMachine
from .retry import RetryPolicy
from .verification import PublicVerificationService
from .analytics import AnalyticsService
from .optimizer import Optimizer
from .adapters import AdapterResult

class Orchestrator:
    def __init__(self,repo,production,render,publish,verify,analytics,qa_gate,retry_policy=None):
        self.repo=repo; self.production=production; self.render=render; self.publish=publish; self.verify_adapter=verify; self.analytics_adapter=analytics; self.qa_gate=qa_gate
        self.retry=retry_policy or RetryPolicy(); self.sm=StateMachine(); self.verifier=PublicVerificationService(); self.analytics=AnalyticsService(); self.optimizer=Optimizer()

    def next_action(self,job):
        return {
            ContentState.IDEA:'produce', ContentState.PRODUCING:'produce', ContentState.PRODUCED:'qa', ContentState.QA_PENDING:'qa',
            ContentState.QA_PASS:'render', ContentState.RENDERING:'render', ContentState.RENDERED:'publish_request', ContentState.PUBLISH_REQUESTED:'publish',
            ContentState.PUBLISHING:'verify', ContentState.PUBLIC_VERIFIED:'analytics_prepare', ContentState.ANALYTICS_PENDING:'analytics', ContentState.MEASURED:'optimize',
            ContentState.RETRY_WAIT:job.current_operation or 'retry_unknown', ContentState.QA_FAIL:'qa', ContentState.OPTIMIZED:'done', ContentState.FAILED_TERMINAL:'done'
        }[job.state]

    def _transition(self,job,to,evidence,actor='orchestrator'):
        updated,t=self.sm.transition(job,to,actor,evidence,str(uuid4())); self.repo.save_job(updated); self.repo.append_transition(t); self.repo.append_audit(AuditEvent.new('state_transition',job.content_id,actor,{'from':job.state.value,'to':to.value,'evidence_ref':evidence})); return updated

    def _failure(self,job,operation,result):
        attempt=job.retry_count+1
        if self.retry.should_retry(result.error_kind or ErrorKind.PERMANENT,attempt):
            job=replace(job,retry_count=attempt,current_operation=operation,last_error_code=result.error_code,last_error_message=result.error_message,updated_at=utc_now()); self.repo.save_job(job)
            if job.state is not ContentState.RETRY_WAIT: job=self._transition(job,ContentState.RETRY_WAIT,result.evidence_ref)
        else:
            job=replace(job,retry_count=attempt,last_error_code=result.error_code,last_error_message=result.error_message,updated_at=utc_now()); self.repo.save_job(job); job=self._transition(job,ContentState.FAILED_TERMINAL,result.evidence_ref)
        return job

    def _external_once(self,job,operation,func):
        key=f'{job.content_id}:{operation}:v1'; prior=self.repo.get_idempotency(key)
        if prior: return AdapterResult(True,prior[0],prior[1])
        r=func(key)
        if r.ok: self.repo.record_idempotency(key,r.provider_ref,r.evidence_ref)
        return r

    def run_once(self,content_id):
        job=self.repo.get_job(content_id); action=self.next_action(job)
        if action=='done': return job
        if action=='produce':
            if job.state in {ContentState.IDEA,ContentState.RETRY_WAIT}: job=self._transition(job,ContentState.PRODUCING,'produce-start')
            r=self._external_once(job,'produce',lambda k:self.production.produce(job.content_id,k))
            return self._transition(job,ContentState.PRODUCED,r.evidence_ref) if r.ok else self._failure(job,'produce',r)
        if action=='qa':
            if job.state in {ContentState.PRODUCED,ContentState.QA_FAIL,ContentState.RETRY_WAIT}: job=self._transition(job,ContentState.QA_PENDING,'qa-start')
            asset=self.production.asset(job.content_id); qr=self.qa_gate.evaluate(asset); self.repo.save_qa_result(qr); job=replace(job,qa_result_id=qr.result_id,updated_at=utc_now()); self.repo.save_job(job)
            return self._transition(job,ContentState.QA_PASS if qr.passed else ContentState.QA_FAIL, qr.result_id)
        if action=='render':
            if job.state in {ContentState.QA_PASS,ContentState.RETRY_WAIT}: job=self._transition(job,ContentState.RENDERING,'render-start')
            r=self._external_once(job,'render',lambda k:self.render.render(job.content_id,k))
            if not r.ok: return self._failure(job,'render',r)
            job=replace(job,render_ref=r.provider_ref or r.evidence_ref,updated_at=utc_now()); self.repo.save_job(job); return self._transition(job,ContentState.RENDERED,r.evidence_ref)
        if action=='publish_request': return self._transition(job,ContentState.PUBLISH_REQUESTED,'publish-request')
        if action=='publish':
            if job.state in {ContentState.PUBLISH_REQUESTED,ContentState.RETRY_WAIT}: job=self._transition(job,ContentState.PUBLISHING,'publish-start')
            r=self._external_once(job,'publish',lambda k:self.publish.publish(job.content_id,k))
            if not r.ok:return self._failure(job,'publish',r)
            job=replace(job,provider_post_id=r.provider_ref,updated_at=utc_now()); self.repo.save_job(job); return job
        if action=='verify':
            if job.state is ContentState.RETRY_WAIT: job=self._transition(job,ContentState.PUBLISHING,'verify-retry')
            vr=self.verifier.verify(job,self.verify_adapter); self.repo.save_verification(vr)
            if not vr.verified:
                return self._failure(job,'verify',AdapterResult(False,evidence_ref=vr.evidence_ref,error_kind=ErrorKind.TRANSIENT,error_code='NOT_PUBLIC',error_message='public verification failed'))
            job=replace(job,public_url=vr.public_url,updated_at=utc_now()); self.repo.save_job(job); return self._transition(job,ContentState.PUBLIC_VERIFIED,vr.evidence_ref)
        if action=='analytics_prepare': return self._transition(job,ContentState.ANALYTICS_PENDING,'analytics-start')
        if action=='analytics':
            if job.state is ContentState.RETRY_WAIT: job=self._transition(job,ContentState.ANALYTICS_PENDING,'analytics-retry')
            try:s=self.analytics.ingest(job,self.analytics_adapter)
            except Exception as e:
                return self._failure(job,'analytics',AdapterResult(False,error_kind=ErrorKind.TRANSIENT,error_code='ANALYTICS_ERROR',error_message=str(e)))
            self.repo.save_analytics(s); job=replace(job,latest_analytics_id=s.analytics_id,updated_at=utc_now()); self.repo.save_job(job); return self._transition(job,ContentState.MEASURED,s.evidence_ref)
        if action=='optimize':
            s=self.analytics_adapter.latest_snapshot(job.content_id) if hasattr(self.analytics_adapter,'latest_snapshot') else None
            if s is None: raise RuntimeError('latest analytics snapshot unavailable')
            d=self.optimizer.decide(job,s); self.repo.save_optimization(d); job=replace(job,optimization_id=d.optimization_id,updated_at=utc_now()); self.repo.save_job(job); return self._transition(job,ContentState.OPTIMIZED,d.optimization_id)
        raise RuntimeError(action)
