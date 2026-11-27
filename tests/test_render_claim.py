import io
import urllib.error
import pytest
from cimos_control.render_claim import ClaimError, claim

JOB = '{"content_id":"C1","claim_token":"T1"}'
J = "application/json"
nosleep = lambda s: None


def seq(*items):
    it = iter(items)
    def f():
        v = next(it)
        if isinstance(v, Exception):
            raise v
        return v
    return f


def http(code):
    return urllib.error.HTTPError("u", code, "x", {}, io.BytesIO(b""))


def test_204_is_empty_queue():
    assert claim(seq((204, "", "")), sleep=nosleep) == ""

def test_explicit_null_job_is_empty_queue():
    assert claim(seq((200, J, '{"job":null}')), sleep=nosleep) == ""

def test_valid_job_returned():
    assert claim(seq((200, J, JOB)), sleep=nosleep) == JOB

def test_html_200_is_failure_not_empty():
    with pytest.raises(ClaimError):
        claim(seq(*[(200, "text/html", "<html>")] * 3), sleep=nosleep)

def test_invalid_json_is_failure_not_empty():
    with pytest.raises(ClaimError):
        claim(seq(*[(200, J, "{oops")] * 3), sleep=nosleep)

def test_200_empty_body_is_failure_not_empty():
    with pytest.raises(ClaimError):
        claim(seq(*[(200, J, "")] * 3), sleep=nosleep)

@pytest.mark.parametrize("code", [401, 403, 404])
def test_auth_or_wrong_url_is_failure_not_empty(code):
    with pytest.raises(ClaimError, match=str(code)):
        claim(seq(http(code)), sleep=nosleep)

def test_transient_then_success():
    assert claim(seq(http(503), (200, J, JOB)), sleep=nosleep) == JOB

def test_transient_exhausted_fails():
    with pytest.raises(ClaimError):
        claim(seq(http(502), http(502), http(502)), sleep=nosleep)

def test_job_without_identity_rejected():
    with pytest.raises(ClaimError):
        claim(seq((200, J, '{"title":"x"}')), sleep=nosleep)

def test_network_error_retried_then_fails():
    with pytest.raises(ClaimError):
        claim(seq(*[urllib.error.URLError("dns")] * 3), sleep=nosleep)
