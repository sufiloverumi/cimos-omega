from cimos_control.final_av import parse_fps, parse_integrated_lufs, final_av_gate


def test_parse_fps_fraction():
    assert parse_fps("30000/1001") == 29.97002997002997
    assert parse_fps("30/1") == 30.0


def test_parse_integrated_lufs_from_ebur128_summary():
    stderr = "Summary:\n  Integrated loudness:\n    I:         -16.2 LUFS\n"
    assert parse_integrated_lufs(stderr) == -16.2


def test_final_av_gate_requires_measured_safe_values():
    result = final_av_gate(
        fps=30.0,
        integrated_lufs=-16.2,
        clipping_fraction=0.0,
        black_frame_status="PASS",
        visual_motion_status="PASS",
        caption_safe_zone="PASS",
        media_integrity_status="PASS",
        duration_seconds=56.0,
        width=1080,
        height=1920,
    )
    assert result == "FINAL_AV_QA_PASS"


def test_final_av_gate_fails_out_of_range_loudness():
    result = final_av_gate(
        fps=30.0,
        integrated_lufs=-30.0,
        clipping_fraction=0.0,
        black_frame_status="PASS",
        visual_motion_status="PASS",
        caption_safe_zone="PASS",
        media_integrity_status="PASS",
        duration_seconds=56.0,
        width=1080,
        height=1920,
    )
    assert result == "FINAL_AV_QA_FAIL"
