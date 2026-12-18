#!/usr/bin/env python3
"""
Auto-sync CAPTAIN Robotics GitHub Organization telemetry SVGs and
the Open-Source Releases section in profile/README.md.

Zero third-party dependencies (Python stdlib only). Designed to run inside
GitHub Actions (.github/workflows/update-profile.yml) or manually via CLI.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from generate_assets import build_telemetry

ROOT = Path(__file__).resolve().parent.parent
PROFILE_README = ROOT / "profile" / "README.md"
ASSETS_DIR = ROOT / "profile" / "assets"

AUTO_START = "<!-- AUTO-REPOS:START -->"
AUTO_END = "<!-- AUTO-REPOS:END -->"
EXCLUDED_REPOS = {".github"}


def fetch_org_repos(org: str, token: str | None = None) -> list[dict]:
    url = f"https://api.github.com/orgs/{org}/repos?per_page=100&type=public&sort=updated"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "captain-robotics-profile-sync",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def format_count(n: int) -> str:
    if n >= 1000:
        return f"{n / 1000:.1f}k"
    return f"{n:02d}" if n < 100 else str(n)


def build_repo_section(repos: list[dict], max_rows: int = 8) -> str:
    visible = [r for r in repos if not r.get("archived") and r.get("name") not in EXCLUDED_REPOS]
    visible.sort(
        key=lambda r: (r.get("stargazers_count", 0), r.get("pushed_at") or ""),
        reverse=True,
    )
    if not visible:
        return (
            "*Codebases, benchmarks, and simulation stacks are being open-sourced soon "
            "— follow this organization for upcoming releases.*"
        )

    lines = [
        "| Repository | Description | Stars | Updated |",
        "| :--- | :--- | :---: | :---: |",
    ]
    for r in visible[:max_rows]:
        name = r["name"]
        url = r["html_url"]
        desc = (r.get("description") or "—").replace("|", "\\|").strip()
        if len(desc) > 96:
            desc = desc[:93].rstrip() + "..."
        stars = r.get("stargazers_count", 0)
        pushed = (r.get("pushed_at") or "")[:10] or "—"
        lines.append(f"| [**{name}**]({url}) | {desc} | {stars} | `{pushed}` |")
    return "\n".join(lines)


def update_readme_section(readme_path: Path, body_md: str) -> bool:
    text = readme_path.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"({re.escape(AUTO_START)}\n).*?(\n{re.escape(AUTO_END)})",
        re.DOTALL,
    )
    if not pattern.search(text):
        raise RuntimeError(f"Markers {AUTO_START} / {AUTO_END} not found in {readme_path}")
    updated = pattern.sub(rf"\g<1>{body_md}\g<2>", text, count=1)
    if updated != text:
        readme_path.write_text(updated, encoding="utf-8")
        return True
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync CAPTAIN Robotics org profile telemetry & repo section.")
    parser.add_argument("--org", default="captain-robotics", help="GitHub organization login")
    parser.add_argument("--dry-run", action="store_true", help="Print fetched summary without writing files")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    try:
        repos = fetch_org_repos(args.org, token=token)
    except urllib.error.URLError as exc:
        print(f"Failed to query GitHub API for org '{args.org}': {exc}", file=sys.stderr)
        return 1

    public_repos = [r for r in repos if not r.get("archived") and r.get("name") not in EXCLUDED_REPOS]
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos)
    sync_date = datetime.now(timezone.utc).strftime("SYNC %Y-%m-%d")

    has_live_repos = len(public_repos) > 0
    repos_label = format_count(len(public_repos))
    stars_label = format_count(total_stars)
    section_md = build_repo_section(repos)

    if args.dry_run:
        print(f"Org: {args.org} | Public repos: {repos_label} | Stars: {stars_label} | {sync_date}")
        print(section_md)
        return 0

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for theme in ("light", "dark"):
        svg = build_telemetry(
            theme,
            repos_label=repos_label,
            stars_label=stars_label,
            synced_label=sync_date,
            launch_mode=not has_live_repos,
        )
        (ASSETS_DIR / f"telemetry-{theme}.svg").write_text(svg, encoding="utf-8")

    changed = update_readme_section(PROFILE_README, section_md)
    print(f"Synced telemetry (launch_mode={not has_live_repos}, repos={repos_label}, stars={stars_label}, {sync_date}); README updated={changed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
