"""Offline demand planner: no external writes, renders or publication."""
CAPS={"DAAS-Luxury":5,"DAAS-Tech":5,"DAAS-Finance":5,"DAAS-Facts":2}
def demand(items, snapshots):
    ids=[i["content_id"] for i in items]
    if len(ids)!=len(set(ids)):
        raise ValueError("duplicate ledger identity")
    result=[]
    for channel,cap in CAPS.items():
        s=snapshots.get(channel,{})
        if s.get("verified") is not True:
            continue
        empty=s.get("empty_slots")
        stock=s.get("outstanding")
        if type(empty) is not int or type(stock) is not int or min(empty,stock)<0:
            continue
        if empty==0 or stock>=cap:
            continue
        rows=sorted((i for i in items if i["channel"]==channel),key=lambda i:i["sequence"])
        for i in rows:
            status=i["status"]
            if status in {"PUBLISHED","CANCELLED","SCHEDULED","READY_TO_SCHEDULE"}:
                continue
            action={"RESEARCH_PENDING":"RESEARCH_AND_DRAFT","SCRIPT_DRAFT":"VERIFY_SCRIPT_AND_RIGHTS","SCRIPT_APPROVED":"CHECK_RENDER_PREREQUISITES","RENDER_READY":"CHECK_RENDER_PREREQUISITES","RENDERED_REVIEW_REQUIRED":"REVIEW_EXISTING_MEDIA"}.get(status)
            if action:
                result.append({"channel":channel,"content_id":i["content_id"],"action":action,"empty_slots":empty,"external_execution_authorized":False})
            break
    return sorted(result,key=lambda x:(-x["empty_slots"],x["channel"]))
