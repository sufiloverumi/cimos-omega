import pytest
from cimos_control.domain import ContentJob
from cimos_control.sqlite_repository import SQLiteControlRepository

def test_job_round_trip(tmp_path):
    repo=SQLiteControlRepository(str(tmp_path/'control.db')); job=ContentJob.new('p','c'); repo.create_job(job); assert repo.get_job(job.content_id)==job

def test_duplicate_content_id_is_rejected(tmp_path):
    repo=SQLiteControlRepository(str(tmp_path/'control.db')); job=ContentJob.new('p','c'); repo.create_job(job)
    with pytest.raises(ValueError): repo.create_job(job)

def test_audit_api_is_append_only(tmp_path):
    repo=SQLiteControlRepository(str(tmp_path/'control.db')); assert not hasattr(repo,'update_audit'); assert not hasattr(repo,'delete_audit')
