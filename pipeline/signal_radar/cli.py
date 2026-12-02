"""Command line: signal-radar run | check-sources | sources."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from collections import Counter

from .config import get_settings
from .digest import DigestError, build_digest, send_digest
from .models import Report
from .runner import collect, run_pipeline
from .sources import SourcesError, load_sources


def cmd_run(args: argparse.Namespace) -> int:
    settings = get_settings()
    report = run_pipeline(
        settings,
        use_llm=not args.no_llm,
        max_sources=args.max_sources,
        on_progress=lambda msg: print(f"  {msg}"),
    )
    print(f"\n📡 {report.date}: {len(report.items)} items, {len(report.ideas)} ideas ({report.model})")
    for number, idea in enumerate(report.ideas, start=1):
        flag = "🔥 " if "tiny-ai" in idea.tags else ""
        print(f"  {number}. {flag}{idea.title}  [difficulty {idea.difficulty}/5, {idea.generated_by}]")
    failed = [r for r in report.sources if not r.ok]
    if failed:
        print(f"\n⚠️  {len(failed)} source(s) failed (the run continued):")
        for r in failed:
            print(f"   - {r.name}: {r.error}")
    return 0


def cmd_check_sources(args: argparse.Namespace) -> int:
    settings = get_settings()
    sources = load_sources(settings.sources_file, only_enabled=not args.all)
    _, results = collect(sources, settings)
    bad = 0
    for result in sorted(results, key=lambda r: (r.ok, r.name)):
        mark = "✅" if result.ok and result.items else "❌"
        detail = f"{result.items} items, {result.ms} ms" if result.ok else result.error
        if not (result.ok and result.items):
            bad += 1
        print(f"{mark} {result.name:<34} {detail}")
    print(f"\n{len(results) - bad}/{len(results)} sources healthy")
    return 1 if bad else 0


def cmd_digest(args: argparse.Namespace) -> int:
    settings = get_settings()
    latest = settings.data_dir / "latest.json"
    if not latest.is_file():
        print("error: no data yet, run `signal-radar run` first", file=sys.stderr)
        return 2
    report = Report(**json.loads(latest.read_text(encoding="utf-8")))
    digest = build_digest(report, settings.site_url)
    if args.dry_run:
        print(digest.text)
        return 0
    try:
        send_digest(settings, digest)
    except DigestError as exc:
        print(f"digest not sent: {exc}", file=sys.stderr)
        return 1
    print("digest sent")
    return 0


def cmd_sources(_: argparse.Namespace) -> int:
    settings = get_settings()
    sources = load_sources(settings.sources_file, only_enabled=False)
    counts = Counter(s.topic for s in sources)
    print(f"{len(sources)} sources in {settings.sources_file}")
    for topic, number in sorted(counts.items()):
        print(f"  {topic:<6} {number}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="signal-radar", description="Tech news in, project ideas out.")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="fetch, rank and invent today's ideas")
    run.add_argument("--no-llm", action="store_true", help="skip the model, use template ideas")
    run.add_argument("--max-sources", type=int, help="only use the first N sources (quick test)")
    run.set_defaults(func=cmd_run)

    check = sub.add_parser("check-sources", help="test every source and report what answers")
    check.add_argument("--all", action="store_true", help="include disabled sources")
    check.set_defaults(func=cmd_check_sources)

    digest = sub.add_parser("digest", help="email today's digest (off unless enabled in .env)")
    digest.add_argument("--dry-run", action="store_true", help="print the digest, send nothing")
    digest.set_defaults(func=cmd_digest)

    listing = sub.add_parser("sources", help="count sources by topic")
    listing.set_defaults(func=cmd_sources)
    return parser


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(message)s")
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except SourcesError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
