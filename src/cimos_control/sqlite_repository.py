from __future__ import annotations
import json, sqlite3
from dataclasses import asdict
from datetime import datetime
from .domain import *

class SQLiteControlRepository:
    def __init__(self, path: str):
        self.path = path
        self._init_schema()

    def _conn(self):
        c = sqlite3.connect(self.path)
        c.row_factory = sqlite3.Row
        return c

    def _init_schema(self):
        with self._conn() as c:
            c.executescript('''
            CREATE TABLE IF NOT EXISTS content_jobs (
              content_id TEXT PRIMARY KEY, pilot_id TEXT NOT NULL, channel_id TEXT NOT NULL,
              state TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
              current_operation TEXT, retry_count INTEGER NOT NULL,
              last_error_code TEXT, last_error_message TEXT, render_ref TEXT,
              provider_post_id TEXT, public_url TEXT, qa_result_id TEXT,
              latest_analytics_id TEXT, optimization_id TEXT);
            CREATE TABLE IF NOT EXISTS state_transitions (transition_id TEXT PRIMARY KEY, content_id TEXT NOT NULL, payload TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS qa_results (result_id TEXT PRIMARY KEY, content_id TEXT NOT NULL, payload TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS verification_records (verification_id TEXT PRIMARY KEY, content_id TEXT NOT NULL, payload TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS analytics_snapshots (analytics_id TEXT PRIMARY KEY, content_id TEXT NOT NULL, payload TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS optimization_decisions (optimization_id TEXT PRIMARY KEY, content_id TEXT NOT NULL, payload TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS audit_events (event_id TEXT PRIMARY KEY, content_id TEXT, payload TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS idempotency (idem_key TEXT PRIMARY KEY, provider_ref TEXT, evidence_ref TEXT);
            ''')

    def _job_values(self, j):
        return (j.content_id,j.pilot_id,j.channel_id,j.state.value,j.created_at.isoformat(),j.updated_at.isoformat(),j.current_operation,j.retry_count,j.last_error_code,j.last_error_message,j.render_ref,j.provider_post_id,j.public_url,j.qa_result_id,j.latest_analytics_id,j.optimization_id)

    def create_job(self, job: ContentJob):
        try:
            with self._conn() as c:
                c.execute('INSERT INTO content_jobs VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', self._job_values(job))
        except sqlite3.IntegrityError as e:
            raise ValueError(f"duplicate content_id: {job.content_id}") from e

    def get_job(self, content_id: str):
        with self._conn() as c:
            r = c.execute('SELECT * FROM content_jobs WHERE content_id=?',(content_id,)).fetchone()
        if not r: raise KeyError(content_id)
        return ContentJob(content_id=r['content_id'],pilot_id=r['pilot_id'],channel_id=r['channel_id'],state=ContentState(r['state']),created_at=datetime.fromisoformat(r['created_at']),updated_at=datetime.fromisoformat(r['updated_at']),current_operation=r['current_operation'],retry_count=r['retry_count'],last_error_code=r['last_error_code'],last_error_message=r['last_error_message'],render_ref=r['render_ref'],provider_post_id=r['provider_post_id'],public_url=r['public_url'],qa_result_id=r['qa_result_id'],latest_analytics_id=r['latest_analytics_id'],optimization_id=r['optimization_id'])

    def save_job(self, job: ContentJob):
        with self._conn() as c:
            c.execute('UPDATE content_jobs SET pilot_id=?,channel_id=?,state=?,created_at=?,updated_at=?,current_operation=?,retry_count=?,last_error_code=?,last_error_message=?,render_ref=?,provider_post_id=?,public_url=?,qa_result_id=?,latest_analytics_id=?,optimization_id=? WHERE content_id=?', (*self._job_values(job)[1:], job.content_id))

    def _dump(self, obj):
        def default(v):
            if hasattr(v,'value'): return v.value
            if isinstance(v,datetime): return v.isoformat()
            raise TypeError(type(v))
        return json.dumps(asdict(obj), default=default, sort_keys=True)

    def append_transition(self,t):
        with self._conn() as c: c.execute('INSERT INTO state_transitions VALUES (?,?,?)',(t.transition_id,t.content_id,self._dump(t)))
    def append_audit(self,e):
        with self._conn() as c: c.execute('INSERT INTO audit_events VALUES (?,?,?)',(e.event_id,e.content_id,self._dump(e)))
    def save_qa_result(self,r):
        with self._conn() as c: c.execute('INSERT OR REPLACE INTO qa_results VALUES (?,?,?)',(r.result_id,r.content_id,self._dump(r)))
    def save_verification(self,r):
        with self._conn() as c: c.execute('INSERT OR REPLACE INTO verification_records VALUES (?,?,?)',(r.verification_id,r.content_id,self._dump(r)))
    def save_analytics(self,r):
        with self._conn() as c: c.execute('INSERT OR REPLACE INTO analytics_snapshots VALUES (?,?,?)',(r.analytics_id,r.content_id,self._dump(r)))
    def save_optimization(self,r):
        with self._conn() as c: c.execute('INSERT OR REPLACE INTO optimization_decisions VALUES (?,?,?)',(r.optimization_id,r.source_content_id,self._dump(r)))
    def list_jobs(self):
        with self._conn() as c: ids=[r[0] for r in c.execute('SELECT content_id FROM content_jobs ORDER BY created_at').fetchall()]
        return tuple(self.get_job(i) for i in ids)
    def record_idempotency(self,key,provider_ref,evidence_ref):
        with self._conn() as c: c.execute('INSERT OR IGNORE INTO idempotency VALUES (?,?,?)',(key,provider_ref,evidence_ref))
    def get_idempotency(self,key):
        with self._conn() as c: r=c.execute('SELECT provider_ref,evidence_ref FROM idempotency WHERE idem_key=?',(key,)).fetchone()
        return None if not r else (r['provider_ref'],r['evidence_ref'])
