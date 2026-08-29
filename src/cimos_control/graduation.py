from __future__ import annotations
from .domain import ContentState, GraduationResult

class GraduationEvaluator:
    def evaluate(self, jobs, config, critical_defects, avoidable_policy_violations, retry_duplicates, reconciliation_discrepancies):
        total = len(jobs)
        verified = sum(j.state in {ContentState.PUBLIC_VERIFIED, ContentState.ANALYTICS_PENDING, ContentState.MEASURED, ContentState.OPTIMIZED} for j in jobs)
        rate = verified / total if total else 0.0
        claimed = [j for j in jobs if j.provider_post_id]
        claimed_verified = all(j.public_url for j in claimed)
        failed = []
        if total < config.minimum_attempts: failed.append('minimum_attempts')
        if rate < config.minimum_verified_rate: failed.append('minimum_verified_rate')
        if config.require_all_claimed_published_verified and not claimed_verified: failed.append('claimed_published_verification')
        if config.require_no_critical_defects and critical_defects: failed.append('critical_defects')
        if config.require_no_avoidable_policy_violations and avoidable_policy_violations: failed.append('policy_violations')
        if config.require_no_retry_duplicates and retry_duplicates: failed.append('retry_duplicates')
        if config.require_clean_reconciliation and reconciliation_discrepancies: failed.append('reconciliation')
        metrics = {'attempts': total, 'verified_rate': rate, 'claimed_verified': claimed_verified}
        return GraduationResult(not failed, metrics, tuple(failed))
