import pytest
from cimos_control import youtube_direct as yt


def item(marker="X1", privacy="public"):
    return dict(id="v", snippet=dict(channelId="C", description="Title\n\nCIMOS_CONTENT_ID="+marker),
                status=dict(privacyStatus=privacy, uploadStatus="processed"),
                processingDetails=dict(processingStatus="succeeded"))


@pytest.mark.parametrize("marker,privacy", [("X10","private"), ("X1","private"), ("X1","unlisted"), ("X10","public")])
def test_recovery_never_mutates_visibility(monkeypatch, marker, privacy):
    monkeypatch.setattr(yt,"refresh_access_token", lambda **kw:"test")
    monkeypatch.setattr(yt,"_authorized_channel", lambda *a,**kw:{"items":[{"id":"C"}]})
    monkeypatch.setattr(yt,"_video_readback",lambda *a,**kw:item(marker,privacy))
    monkeypatch.setattr(yt,"_json_request",lambda *a,**kw:pytest.fail("unexpected mutation"))
    with pytest.raises(RuntimeError):
        yt.recover_provider_video(client_id="x", client_secret="x",refresh_token="x",
                                  expected_channel_id="C", content_id="X1", video_id="v")


def test_exact_marker():
    row=item("X10")
    row["snippet"]["resourceId"]={"videoId":"v"}
    assert yt.find_existing_content({"items":[row]}, "X1") is None
    assert yt.find_existing_content({"items":[row]}, "X10") == "v"


def test_existing_schedule_cannot_be_released_by_retry(monkeypatch):
    monkeypatch.setattr(yt,"refresh_access_token", lambda **kw:"test")
    channel=dict(id="C", contentDetails=dict(relatedPlaylists=dict(uploads="P")))
    monkeypatch.setattr(yt,"_authorized_channel", lambda *a,**kw:{"items":[channel]})
    monkeypatch.setattr(yt,"find_existing_content_across_pages",lambda *a:"v")
    row=item("X1","private")
    row["status"]["publishAt"]="2026-12-21T12:00:00Z"
    monkeypatch.setattr(yt,"_video_readback",lambda *a,**kw:row)
    monkeypatch.setattr(yt,"_json_request",lambda *a,**kw:pytest.fail("unexpected mutation"))
    args=dict(client_id="x",client_secret="x",refresh_token="x",expected_channel_id="C",
              content_id="X1",r2_url="",title="t",description="d")
    with pytest.raises(RuntimeError):
        yt.publish_from_r2(**args)
    with pytest.raises(RuntimeError):
        yt.publish_from_r2(**args,publish_at="2026-12-22T12:00:00Z")
    assert yt.publish_from_r2(**args,publish_at=row["status"]["publishAt"])["state"]=="ALREADY_PROVIDER_VERIFIED"
