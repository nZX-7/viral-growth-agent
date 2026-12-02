"""The commands you type. Run `python -m agent --help` to see them."""

import argparse
import sys

from agent.ai import KEY_VARIABLE, AIError, generate_ideas, get_api_key, get_model
from agent.analyzer import analyze, best
from agent.data import DataError, load_videos
from agent.evidence import build_evidence
from agent.ideas import make_ideas
from agent.report import format_ai_ideas, format_ideas, format_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m agent", description="Viral Growth Agent")
    commands = parser.add_subparsers(dest="command", required=True)

    analyze_cmd = commands.add_parser("analyze", help="report on your video results")
    analyze_cmd.add_argument("file", help="CSV file with your video results")

    ideas_cmd = commands.add_parser("ideas", help="get video ideas for a topic")
    ideas_cmd.add_argument("topic", help='for example "home cooking"')
    ideas_cmd.add_argument("--data", help="CSV file, to base ideas on your results")
    mode = ideas_cmd.add_mutually_exclusive_group()
    mode.add_argument("--ai", action="store_true", help="require AI mode")
    mode.add_argument("--offline", action="store_true", help="free templates, nothing is sent")

    args = parser.parse_args(argv)
    # Avoid crashes when a Windows terminal cannot show some characters.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")

    try:
        if args.command == "analyze":
            print(format_report(analyze(load_videos(args.file))))
        else:
            run_ideas(args)
    except DataError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except AIError as error:
        print(f"Error: {error}", file=sys.stderr)
        print("Tip: add --offline to get free template ideas instead.", file=sys.stderr)
        return 1
    return 0


def run_ideas(args: argparse.Namespace) -> None:
    topic = " ".join(args.topic.split())
    if not topic:
        raise DataError("Please give a topic.")
    results = analyze(load_videos(args.data)) if args.data else None

    if args.ai or (not args.offline and get_api_key()):
        if get_api_key():
            sent = "your topic and a summary of your CSV" if results else "your topic"
            print(f"Sending {sent} to the Claude API (this may cost money)...", file=sys.stderr)
        ideas = generate_ideas(topic, build_evidence(results) if results else {})
        print(format_ai_ideas(ideas, get_model(), results is not None))
        return

    reason = "as requested" if args.offline else f"because {KEY_VARIABLE} is not set"
    print(f"OFFLINE MODE ({reason}): generic templates, not AI. Nothing is sent.")
    print()
    winner = best(results["hooks"]) if results else None
    print(format_ideas(make_ideas(topic, winner.name if winner else None)))
    if winner:
        print(
            f"\nMeasured: '{winner.name}' hooks have the highest median views in your file "
            f"({winner.median_views:,.0f}), so that style is listed first. This does not prove why."
        )


if __name__ == "__main__":
    sys.exit(main())
