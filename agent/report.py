"""Step 4: turn the numbers into text a person can read."""

import re

from agent.analyzer import MIN_VIDEOS, Group, best

# Wording that deserves a second look. This simple check cannot catch everything.
RISKY = re.compile(
    r"guarantee|go(es|ing)? viral|trending|\d\s*%|\d[\d,.]*[km]?\s+(views|followers)",
    re.IGNORECASE,
)

SECTIONS = [("topics", "topic"), ("hooks", "hook style"), ("lengths", "video length")]


def _table(title: str, groups: list[Group]) -> list[str]:
    lines = ["", f"By {title}:"]
    for g in groups:
        note = "" if g.reliable else "  (too few videos to trust)"
        lines.append(
            f"  {g.name}: {g.count} video(s), typical views {g.median_views:,.0f}, "
            f"engagement {g.median_engagement:.1%}{note}"
        )
    return lines


def format_report(results: dict) -> str:
    lines = [
        "=== Account report ===",
        "",
        "MEASURED (calculated from your file):",
        f"Videos analyzed: {results['total']}",
        f"Typical views: {results['median_views']:,.0f}",
        f"Typical engagement: {results['median_engagement']:.1%}",
        "",
        "Top videos by views:",
    ]
    lines += [f"  - {v.title} ({v.views:,} views)" for v in results["top_videos"]]
    for key, title in SECTIONS:
        lines += _table(title, results[key])

    lines += ["", "RECOMMENDATIONS (experiments to try, not proven causes):"]
    advice = []
    for key, title in SECTIONS:
        winner = best(results[key])
        if winner:
            advice.append(
                f"  - Make more tests with {title} '{winner.name}': it has the highest typical views."
            )
    lines += advice or [
        f"  - Not enough evidence yet. Aim for at least {MIN_VIDEOS} videos in two different groups."
    ]
    lines += ["", "Note: these are patterns in your past videos, not a promise of future views."]
    return "\n".join(lines)


def format_ideas(ideas: list[dict]) -> str:
    lines = ["=== Video ideas ==="]
    for number, idea in enumerate(ideas, 1):
        lines += ["", f"Idea {number} ({idea['style']})", f"  Hook: {idea['hook']}", "  Script:"]
        lines += [f"    {i}. {step}" for i, step in enumerate(idea["script"], 1)]
        lines += [f"  Caption: {idea['caption']}", f"  Hashtags: {' '.join(idea['hashtags'])}"]
    return "\n".join(lines)


def format_ai_ideas(ideas: list[dict], model: str, has_data: bool) -> str:
    lines = [
        f"=== AI video ideas (model: {model}) ===",
        "Everything the AI wrote is an untested suggestion. 'Measured' lines are",
        "calculated from your file; the AI only chose which ones to show.",
        "The AI has no access to your accounts or to current trends.",
    ]
    if not has_data:
        lines.append("No CSV file was given, so these ideas are not based on your results.")
    for number, idea in enumerate(ideas, 1):
        lines += ["", f"Idea {number}: {idea['title']} ({idea['style']})"]
        lines.append("  Measured (from your file):")
        lines += [f"    - {fact}" for fact in idea["evidence"]] or ["    - None for this idea."]
        lines.append(f"  Hypothesis (untested): {idea['hypothesis']}")
        lines.append("  Recommendation:")
        lines += [f"    Hook: {idea['hook']}", "    Script:"]
        lines += [f"      {i}. {step}" for i, step in enumerate(idea["script"], 1)]
        lines.append("    Editing:")
        lines += [f"      - {step}" for step in idea["editing_directions"]]
        lines += [
            f"    Caption: {idea['caption']}",
            f"    Hashtags: {' '.join(idea['hashtags'])}",
            f"    How to test: {idea['how_to_test']}",
        ]
        written = [idea[k] for k in ("title", "hook", "caption", "hypothesis", "how_to_test")]
        written += idea["script"] + idea["editing_directions"] + idea["hashtags"]
        if any(RISKY.search(text) for text in written):
            lines.append(
                "  WARNING: this idea mentions numbers, trends or promises. "
                "Do not treat them as facts."
            )
    lines += ["", "No idea is guaranteed to get views. Check facts before you publish."]
    return "\n".join(lines)
