"""Measured facts from your CSV, each with an ID the AI can point to.

The AI only chooses IDs. The numbers you see are always printed from here,
so they come from your file and not from the AI.
"""

from agent.analyzer import MIN_VIDEOS, Group

MAX_GROUPS = 15
MAX_TITLE = 150


def _describe(group: Group) -> str:
    note = "" if group.reliable else f" (fewer than {MIN_VIDEOS} videos: too few to trust)"
    return (
        f"{group.count} video(s), median views {group.median_views:,.0f}, "
        f"median engagement {group.median_engagement:.1%}{note}"
    )


def build_evidence(results: dict) -> dict[str, str]:
    facts = {
        "overall": (
            f"All {results['total']} video(s): median views {results['median_views']:,.0f}, "
            f"median engagement {results['median_engagement']:.1%}"
        )
    }
    for key, label in [("topics", "Topic"), ("hooks", "Hook style"), ("lengths", "Length")]:
        # Groups are already ranked, with trustworthy ones first.
        for group in results[key][:MAX_GROUPS]:
            facts[f"{key}:{group.name}"] = f"{label} '{group.name}': {_describe(group)}"
    for number, video in enumerate(results["top_videos"], 1):
        facts[f"video:{number}"] = (
            f"Top video '{video.title[:MAX_TITLE]}': {video.views:,} views, "
            f"engagement {video.engagement_rate:.1%}, topic '{video.topic}', "
            f"hook style '{video.hook_style}', {video.length_seconds} seconds"
        )
    return facts
