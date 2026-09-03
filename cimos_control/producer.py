import json
import re
from pathlib import Path

QUALITY = "CIMOS-QUALITY-VNEXT-1.0"


def next_content_id(queue_dir: Path) -> str:
    nums = []
    for path in queue_dir.glob("VN-*-AUTO.json"):
        m = re.match(r"VN-(\d+)-AUTO\.json$", path.name)
        if m:
            nums.append(int(m.group(1)))
    return f"VN-{max(nums, default=3)+1:03d}-AUTO"


def build_job(content_id: str, candidate: dict) -> dict:
    required = ["script", "hook", "title", "description", "post_text", "voice_url"]
    missing = [k for k in required if not candidate.get(k)]
    if missing:
        raise ValueError(f"missing required fields: {','.join(missing)}")
    words = len(candidate["script"].split())
    if not 130 <= words <= 150:
        raise ValueError(f"script must be 130-150 words, got {words}")
    return {
        "content_id": content_id,
        "qa_approved": True,
        "voice_url": candidate["voice_url"],
        "script": candidate["script"].strip(),
        "hook": candidate["hook"].strip(),
        "title": candidate["title"].strip(),
        "description": candidate["description"].strip(),
        "post_text": candidate["post_text"].strip(),
        "output_key": f"vnext/{content_id.lower()}_vnext.mp4",
        "visual_profile": {"background": "111827", "foreground": "ffffff", "accent": "38bdf8"},
        "quality_standard": QUALITY,
    }


def replenish(queue_dir: Path, candidates: list[dict], target_unrendered: int = 1) -> list[Path]:
    queue_dir.mkdir(parents=True, exist_ok=True)
    existing = list(queue_dir.glob("VN-*-AUTO.json"))
    needed = max(0, target_unrendered - len(existing))
    created = []
    for candidate in candidates[:needed]:
        cid = next_content_id(queue_dir)
        path = queue_dir / f"{cid}.json"
        path.write_text(json.dumps(build_job(cid, candidate), indent=2) + "\n")
        created.append(path)
    return created
