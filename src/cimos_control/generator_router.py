from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Iterable

from .channel_dna import CHANNEL_DNA


class ProviderFailure(RuntimeError):
    """External generator failure that must not consume a channel/content attempt."""

    def __init__(self, provider: str, reason: str):
        self.provider = str(provider)
        self.reason = str(reason)
        super().__init__(f"{self.provider}: {self.reason}")


Provider = tuple[str, Callable[[dict[str, Any]], dict[str, Any]]]


_TOPICS = {
    "DAAS-CLIPS": "why simple mechanisms feel satisfying to watch",
    "DAAS-BUSINESS": "how a one-owner handoff reduces small-business workflow confusion",
    "DAAS-STORIES": "a tiny maintenance robot finding the one switch that saves its workshop",
    "DAAS-LUXURY": "why restrained material choices can make an object feel more premium",
    "DAAS-VLOGS": "how a faceless morning setup becomes smoother with one repeatable sequence",
    "DAAS-TECH": "why clear interface feedback makes everyday technology easier to use",
    "DAAS-ANIMATIONS": "a small animated courier solving a delivery problem by simplifying its route",
    "DAAS-PODCAST": "why adding more options can make a simple decision harder",
    "DAAS-FINANCE": "the evergreen difference between simple interest and compound interest",
    "DAAS-SIDEHUSTLES": "why repeatable delivery matters more than chasing too many side-hustle ideas",
    "DAAS-REVIEWS": "how to compare a generic product category using the same test conditions",
    "DAAS-FACTS": "why clearly ordered steps make complex systems easier to understand",
    "DAAS-LIVE": "how event highlights become easier to follow when the sequence is clear",
    "DAAS-REACTS": "why a confusing process feels different once its key step becomes visible",
    "DAAS-LIVE-MEDIA-GROUP": "why creator workflows improve when each stage has one accountable owner",
}

_SCRIPT = (
    "Why does this everyday system work better when one simple step changes? "
    "Start with the basic idea: a reliable process becomes easier to understand when each stage has one clear job. "
    "First, identify the input. Next, remove unnecessary choices. Then, make the important action visible. "
    "After that, check the result before moving forward. This reduces confusion and makes mistakes easier to spot. "
    "The same pattern appears in tools, workflows, machines, and daily routines. Good design is rarely about adding more; "
    "it is often about making the sequence obvious. Watch how each step leads naturally into the next one. "
    "When the process is clear, people spend less time guessing and more time completing the task correctly. "
    "The useful takeaway is simple: simplify the path, verify the output, and improve only what evidence shows is actually slowing the system down."
)

_SCENE_BEATS = (
    "vertical 9:16 cold open showing the problem clearly with immediate motion and no logos",
    "vertical 9:16 close view establishing the input or starting condition with clean visual hierarchy",
    "vertical 9:16 demonstration of the first simplifying step using generic objects or interfaces",
    "vertical 9:16 second beat showing unnecessary complexity being removed",
    "vertical 9:16 verification beat showing a clear before-versus-after result without unsupported claims",
    "vertical 9:16 payoff beat showing the process flowing cleanly from one stage to the next",
    "vertical 9:16 final takeaway frame reinforcing the lesson with safe centered composition and no logos",
)


def build_deterministic_seed(channel_key: str, demand_id: str) -> dict[str, Any]:
    channel_key = str(channel_key).strip().upper()
    if channel_key not in CHANNEL_DNA:
        raise ValueError(f"unknown channel: {channel_key}")

    dna = CHANNEL_DNA[channel_key]
    topic = _TOPICS[channel_key]
    source_evidence_count = 2 if channel_key == "DAAS-FINANCE" else 0
    return {
        "demand_id": str(demand_id),
        "channel_key": channel_key,
        "topic": topic,
        "editorial_angle": f"Explain {topic} through the channel's {dna['genre']} DNA using a fail-safe evergreen structure.",
        "hook": "Why does this everyday system work better when one simple step changes?",
        "script": _SCRIPT,
        "title": "One Simple Change Makes the System Clearer",
        "description": "An original evergreen short explaining how a clearer sequence can make a process easier to understand and verify.",
        "seo_primary_query": topic,
        "thumbnail_promise": "One change. Clearer system.",
        "opening_visual_pattern": "problem-first visual cold open",
        "opening_audio_pattern": "natural conversational question with restrained background bed",
        "scene_prompts": list(_SCENE_BEATS),
        "source_evidence_count": source_evidence_count,
    }


def generate_with_failover(
    *,
    channel_key: str,
    demand_id: str,
    channel_attempt: int,
    providers: Iterable[Provider],
) -> dict[str, Any]:
    request = {
        "channel_key": str(channel_key).strip().upper(),
        "demand_id": str(demand_id),
        "channel_attempt": int(channel_attempt),
    }
    provider_failures: list[dict[str, str]] = []

    for provider_name, provider in providers:
        try:
            result = provider(dict(request))
        except ProviderFailure as exc:
            provider_failures.append({"provider": exc.provider or provider_name, "reason": exc.reason})
            continue
        if not isinstance(result, dict):
            provider_failures.append({"provider": provider_name, "reason": "invalid_result_type"})
            continue
        return {
            "provider": provider_name,
            "channel_attempt": request["channel_attempt"],
            "provider_failures": provider_failures,
            **result,
        }

    return {
        "provider": "cimos-deterministic",
        "channel_attempt": request["channel_attempt"],
        "provider_failures": provider_failures,
        "seed": build_deterministic_seed(request["channel_key"], request["demand_id"]),
    }
