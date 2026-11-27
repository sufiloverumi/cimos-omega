"""Dry run with SYNTHETIC stand-in videos: 8 Buffer posts -> 7 unique files (LLC appears twice)."""
import shutil
import subprocess
import pytest
from cimos_control import publish_ledger as pl
from cimos_control.media_fetch import fetch_asset

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg required")
ASSETS = {"DAAS-BUSINESS": ["001_llc_vs_s_corp.mp4", "002_government_contracts_for_beginners.mp4", "004_how_to_register_on_sam_gov.mp4", "006_best_password_manager_for_business.mp4"],
          "MONEY-SYSTEMS": ["003_how_to_calculate_cap_rate.mp4", "005_business_bank_account_requirements.mp4", "008_dscr_loan_explained.mp4"]}


def synth(path, freq):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x{freq:06x}:s=1080x1920:r=30:d=1", "-f", "lavfi", "-i", f"sine=f={200+freq % 400}:d=1",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(path)], check=True)


def test_seven_unique_files_eight_posts_no_duplicate_publish(tmp_path):
    inbox = tmp_path / "inbox"; inbox.mkdir()
    for i, f in enumerate(f for fs in ASSETS.values() for f in fs):
        synth(inbox / f, 0x1000 * (i + 1))
    dup_dir = tmp_path / "dup_draft"; dup_dir.mkdir()
    shutil.copy(inbox / "001_llc_vs_s_corp.mp4", dup_dir / "001_llc_vs_s_corp.mp4")  # Money Systems duplicate draft
    seen, ledger, results = {}, {}, {}
    for ch, files in ASSETS.items():
        for f in files:
            results[f] = fetch_asset(f, [{"kind": "local", "location": str(inbox)}], tmp_path / "out", known_hashes=seen)
            assert results[f]["status"] == "RETRIEVED"
            pl.begin(ledger, channel_key=ch, content_id=f, media_sha256=results[f]["sha256"])
    assert len(seen) == 7
    dup = fetch_asset("001_llc_vs_s_corp.mp4", [{"kind": "local", "location": str(dup_dir)}], tmp_path / "out2", known_hashes=seen)
    assert dup["status"] == "NOT_RETRIEVED" and dup["attempts"][0]["result"].startswith("DUPLICATE_OF")
    with pytest.raises(pl.DuplicatePublish, match="MEDIA_ALREADY_USED"):
        pl.begin(ledger, channel_key="MONEY-SYSTEMS", content_id="LLC-MS-DRAFT", media_sha256=results["001_llc_vs_s_corp.mp4"]["sha256"])
    assert len(ledger["items"]) == 7
