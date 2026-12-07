"""Site compliance (API Developer Policies III.A) and Community API docs watch: offline, fake fetcher only."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cimos_control import site_compliance as sc  # noqa: E402

GOOD_PRIVACY = """<h1>Privacy</h1><p>DAAS uses YouTube API Services. Information we collect: channel analytics.
We do not sell data; we share it with no third parties. Analytics are retained for 90 days, then deleted.
See the <a href="https://policies.google.com/privacy">Google Privacy Policy</a>. Revoke access at
<a href="https://security.google.com/settings/security/permissions">Google security settings</a>.
Contact: privacy@example.com</p><script>var x="youtube api services";</script>"""
GOOD_TERMS = """<p>This app uses YouTube API Services. By using it you agree to be bound by the
<a href="https://www.youtube.com/t/terms">YouTube Terms of Service</a> and the
<a href="https://policies.google.com/privacy">Google Privacy Policy</a>.</p>"""


def fake(pages):
    def get(url):
        if url not in pages:
            return 404, url, ""
        return 200, url, pages[url]
    return get


def test_full_pages_pass():
    r = sc.check_site(fake({sc.PAGES["privacy"]: GOOD_PRIVACY, sc.PAGES["terms"]: GOOD_TERMS}))
    assert r["status"] == "PASS" and r["privacy"]["missing"] == [] and r["terms"]["missing"] == []


def test_missing_items_named():
    r = sc.check_site(fake({sc.PAGES["privacy"]: "<p>We collect your email. Contact us.</p>", sc.PAGES["terms"]: "<p>Be nice.</p>"}))
    assert r["status"] == "MISSING"
    assert "names_youtube_api_services" in r["privacy"]["missing"] and "explains_revocation" in r["privacy"]["missing"]
    assert "binds_youtube_terms_of_service" in r["terms"]["missing"]


def test_script_text_does_not_count():
    r = sc.check_text("privacy", sc.visible_text("<script>youtube api services</script><p>hi</p>"))
    assert "names_youtube_api_services" in r["missing"]


def test_unreachable_is_not_pass():
    r = sc.check_site(fake({sc.PAGES["privacy"]: GOOD_PRIVACY}))
    assert r["terms"]["status"] == "UNREACHABLE" and r["status"] == "UNREACHABLE"
    assert set(r["variants"]) == set(sc.VARIANTS)  # diagnosis of www. and http variants


def test_docs_watch_alerts_only_on_new_posts_mention():
    base = {sc.API_DOCS["revision_history"]: "<p>Nov update: videos.list</p>", sc.API_DOCS["reference_index"]: "<p>videos</p>"}
    first = sc.watch_docs(None, fake(base))
    assert first["alert"] is False and first["revision_history"]["changed"] is False
    nxt = dict(base); nxt[sc.API_DOCS["revision_history"]] = "<p>New: the posts.insert method is now generally available</p>"
    second = sc.watch_docs(first, fake(nxt))
    assert second["revision_history"]["changed"] and second["revision_history"]["posts_newly_mentioned"] and second["alert"]
    third = sc.watch_docs(second, fake(nxt))
    assert third["alert"] is False  # alert once, not every day


def test_unreachable_docs_keep_previous_hash():
    prev = {"revision_history": {"sha256": "abc", "mentions_posts_resource": False}}
    r = sc.watch_docs(prev, fake({}))
    assert r["revision_history"]["status"] == "UNREACHABLE" and r["revision_history"]["sha256"] == "abc" and r["alert"] is False
