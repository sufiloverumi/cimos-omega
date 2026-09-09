import unittest


from cimos_control.shadow_intelligence import build_command_brief


class ShadowIntelligenceTest(unittest.TestCase):
    def test_build_command_brief_reports_capacity_and_safe_actions(self):
        rows = [
            {"status": "YOUTUBE_SCHEDULED", "channel_key": "DAAS-BUSINESS", "video_id": "v1", "scheduled_at": "2026-09-03T12:30:00Z"},
            {"status": "YOUTUBE_SCHEDULED", "channel_key": "DAAS-LIVE-MEDIA-GROUP", "video_id": "v2", "scheduled_at": "2026-09-03T12:30:00Z"},
            {"status": "RENDER_PENDING", "channel_key": "DAAS-BUSINESS", "content_id": "next-1"},
            {"status": "HOLD_TEST", "channel_key": "TEST_ONLY"},
        ]

        brief = build_command_brief(rows, run_id="OMEGA-SE-TEST-001")

        self.assertEqual(brief["run_id"], "OMEGA-SE-TEST-001")
        self.assertEqual(brief["inventory"]["scheduled"], 2)
        self.assertEqual(brief["inventory"]["render_pending"], 1)
        self.assertEqual(brief["financial"], {"monetization": "UNVERIFIED", "revenue": "UNKNOWN"})
        self.assertEqual(brief["visual_qa"]["text_safe_zone"], "UNVERIFIED")
        self.assertEqual(brief["recommendations"], [
            {"action": "PUBLISH", "count": 2, "approval_required": False},
            {"action": "PRODUCE", "count": 1, "approval_required": False},
            {"action": "HOLD", "count": 1, "approval_required": True},
        ])
