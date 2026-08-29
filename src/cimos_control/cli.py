from __future__ import annotations

def status_dict(job, next_action):
    return {'content_id': job.content_id, 'state': job.state.value, 'next_action': next_action, 'retry_count': job.retry_count, 'last_error': job.last_error_message, 'provider_post_id': job.provider_post_id, 'public_url': job.public_url, 'analytics_id': job.latest_analytics_id}
