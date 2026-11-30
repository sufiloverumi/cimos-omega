"""Pure staging adapter. No Sheets writes or publishing."""
from datetime import datetime
from zoneinfo import ZoneInfo
CHANNELS={"DAAS-Luxury","DAAS-Tech","DAAS-Finance","DAAS-Facts"}
def adapt(row, evidence, existing_ids, now):
    # Evidence is independently supplied, not inferred from producer status.
    if row["status"]!="READY" or row["channel_key"] not in CHANNELS:
        raise ValueError("ineligible producer row")
    if row["content_id"] in existing_ids or row.get("video_id"):
        raise ValueError("duplicate or previously uploaded")
    if row.get("final_av_qa_status")!="FINAL_AV_QA_PASS":
        raise ValueError("AV QA missing")
    for key in ("editorial_approved","rights_verified","media_verified","provider_reconciled","exclusive_publisher_verified"):
        if evidence.get(key) is not True:
            raise ValueError("missing "+key)
    if evidence.get("content_id")!=row["content_id"] or evidence.get("drive_file_id")!=row["drive_file_id"]:
        raise ValueError("evidence identity mismatch")
    if not all(isinstance(row.get(k),str) and row[k].strip() for k in ("content_id","drive_file_id","title","description")):
        raise ValueError("missing metadata")
    due=datetime.fromisoformat(row["publish_at"].replace("Z","+00:00"))
    if due.tzinfo is None or now.tzinfo is None or due<=now:
        raise ValueError("stale or ambiguous slot")
    pt=due.astimezone(ZoneInfo("America/Los_Angeles"))
    if pt.strftime("%H:%M")!="09:00":
        raise ValueError("slot incompatible with current native publisher")
    return [row["content_id"],row["channel_key"],row["drive_file_id"],row["title"],row["description"],pt.strftime("%Y-%m-%d"),pt.strftime("%H:%M"),"Approved","Staged","","","","","Offline candidate; requires atomic reconciliation before write",0]
