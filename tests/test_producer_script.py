import pytest

from cimos_control.producer_profiles import resolve_producer_profile
from cimos_control.producer_script import ScriptPlanError, build_script_plan


def _business():
    return resolve_producer_profile("DAAS-BUSINESS")


def test_builds_channel_specific_script_plan():
    plan=build_script_plan(
        profile=_business(), topic="AI customer data policy", editorial_angle="three operational controls small teams can implement today",
        hook="One leaked spreadsheet can cost more than the AI tool saves.",
        script="Small businesses often adopt AI faster than they write data rules. First, classify customer data before uploading anything. Second, restrict which tools staff can use. Third, document what gets retained and deleted. These controls are simple, measurable, and easier to enforce than vague policy language. The goal is not to ban AI; it is to make every workflow accountable.",
        recent_topics=("invoice automation", "meeting notes"), recent_hooks=(), source_evidence_count=2,
    )
    assert plan.channel_key=="DAAS-BUSINESS"
    assert plan.topic=="AI customer data policy"
    assert plan.viewer_intent
    assert plan.parts_total==1


def test_near_duplicate_topic_is_rejected():
    with pytest.raises(ScriptPlanError, match="topic too similar"):
        build_script_plan(profile=_business(), topic="AI customer data policy", editorial_angle="controls",
            hook="One leaked spreadsheet can expose customer data.", script="Original business guidance with a concrete workflow and practical controls.",
            recent_topics=("customer data policy for AI",), recent_hooks=(), source_evidence_count=2)


def test_repeated_hook_family_is_rejected():
    with pytest.raises(ScriptPlanError, match="hook family repeated"):
        build_script_plan(profile=_business(), topic="AI permissions", editorial_angle="permissions audit",
            hook="One mistake can expose your customer files.", script="Original guidance about permissions and access controls.", recent_topics=(),
            recent_hooks=({"hook":"One leaked spreadsheet can expose your client records.","hook_family":"result_first"},), source_evidence_count=2)


def test_repeated_script_body_is_rejected_even_when_topic_and_hook_change():
    repeated="Small teams should classify customer data before uploading anything. Restrict which AI tools staff can use, document what each tool retains, and review access monthly. These controls make the workflow accountable and reduce accidental exposure without banning useful automation."
    with pytest.raises(ScriptPlanError, match="script too similar"):
        build_script_plan(profile=_business(), topic="AI vendor onboarding", editorial_angle="vendor setup checklist",
            hook="Your next AI vendor should pass this three-step check.", script=repeated,
            recent_topics=("meeting automation",), recent_hooks=(), source_evidence_count=2,
            recent_scripts=(repeated,))


def test_repeated_editorial_angle_is_rejected_when_wording_is_near_duplicate():
    with pytest.raises(ScriptPlanError, match="editorial angle too similar"):
        build_script_plan(profile=_business(), topic="AI access review", editorial_angle="three operational controls small teams can implement today",
            hook="A monthly access review closes hidden AI risk.", script="Review tool access, ownership, and retention every month, then document the result for the team.",
            recent_topics=("invoice automation",), recent_hooks=(), source_evidence_count=2,
            recent_editorial_angles=("three operational controls for small teams to implement today",))


def test_sensitive_finance_claim_requires_multiple_sources():
    finance=resolve_producer_profile("DAAS-FINANCE")
    with pytest.raises(ScriptPlanError, match="sensitive claim evidence"):
        build_script_plan(profile=finance, topic="DSCR loan qualification", editorial_angle="educational example",
            hook="What decides whether a rental property covers its debt?", script="Educational explanation of debt service coverage ratio.",
            recent_topics=(), recent_hooks=(), source_evidence_count=1)


def test_transcript_rewrite_is_blocked_as_primary_source():
    with pytest.raises(ScriptPlanError, match="transcript rewrite"):
        build_script_plan(profile=_business(), topic="AI workflow", editorial_angle="rewrite creator transcript",
            hook="This workflow can save hours every week.", script="A rewritten version of another creator's transcript.", recent_topics=(), recent_hooks=(), source_evidence_count=2,
            transcript_rewrite_primary=True)


def test_long_animation_story_splits_into_parts():
    animation=resolve_producer_profile("DAAS-ANIMATIONS")
    sentences=["Miko crossed the dark city carrying one glowing seed and listening for the old greenhouse beacon." for _ in range(24)]
    script=" ".join(sentences)
    plan=build_script_plan(profile=animation, topic="Miko and the last seed", editorial_angle="sacrifice and renewal",
        hook="The last light in the city was inside a seed.", script=script, recent_topics=(), recent_hooks=(), source_evidence_count=1)
    assert plan.parts_total >= 2
    assert all(len(part.split()) <= 145 for part in plan.parts)
