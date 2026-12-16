#!/usr/bin/env python3
"""Check upstream AAIF, MCP, A2A, Agent Skills, AGENTS.md, OTel, and OWASP repos for new releases/updates.

Stdlib-only. Compares live upstream versions against `.github/standards-watch.json`.
If changes are detected, writes a Markdown report to the path in `--report` and
updates the state file.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

WATCHED_REPOS = [
    ("MCP (AAIF)", "modelcontextprotocol/modelcontextprotocol"),
    ("A2A (AAIF)", "a2aproject/A2A"),
    ("Agent Skills / SKILL.md (AAIF)", "agentskills/agentskills"),
    ("AGENTS.md (AAIF)", "agentsmd/agents.md"),
    ("agentgateway (AAIF)", "agentgateway/agentgateway"),
    ("goose (AAIF)", "aaif-goose/goose"),
    ("OpenTelemetry GenAI (CNCF)", "open-telemetry/semantic-conventions"),
    ("OWASP LLM & Agentic Top 10", "OWASP/www-project-top-10-for-large-language-model-applications"),
    ("IETF WIMSE Architecture", "ietf-wg-wimse/draft-ietf-wimse-arch"),
]


def gh_get(path: str, token: str | None) -> dict | list | None:
    url = f"https://api.github.com/{path}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "agentic-design-patterns-standards-watch",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        if err.code == 404:
            return None
        raise


def fetch_latest_marker(repo: str, token: str | None) -> dict[str, str]:
    """Return latest release tag/URL, falling back to latest tag or default-branch commit."""
    rel = gh_get(f"repos/{repo}/releases/latest", token)
    if isinstance(rel, dict) and rel.get("tag_name"):
        return {
            "kind": "release",
            "version": rel["tag_name"],
            "published_at": rel.get("published_at") or "",
            "url": rel.get("html_url") or f"https://github.com/{repo}/releases",
            "title": (rel.get("name") or rel["tag_name"]).strip(),
        }

    tags = gh_get(f"repos/{repo}/tags?per_page=1", token)
    if isinstance(tags, list) and tags:
        tag = tags[0]["name"]
        return {
            "kind": "tag",
            "version": tag,
            "published_at": "",
            "url": f"https://github.com/{repo}/releases/tag/{tag}",
            "title": tag,
        }

    commits = gh_get(f"repos/{repo}/commits?per_page=1", token)
    if isinstance(commits, list) and commits:
        c = commits[0]
        sha = c["sha"][:7]
        msg = c["commit"]["message"].splitlines()[0].strip()
        date = c["commit"]["committer"]["date"]
        return {
            "kind": "commit",
            "version": sha,
            "published_at": date,
            "url": c["html_url"],
            "title": msg,
        }

    return {"kind": "unknown", "version": "unknown", "published_at": "", "url": f"https://github.com/{repo}", "title": ""}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--state", default=".github/standards-watch.json")
    parser.add_argument("--report", default="/tmp/standards-updates.md")
    parser.add_argument("--init", action="store_true", help="Seed state file without emitting a change report")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    state_path = Path(args.state)
    previous: dict[str, dict[str, str]] = {}
    if state_path.exists():
        previous = json.loads(state_path.read_text(encoding="utf-8"))

    current: dict[str, dict[str, str]] = {}
    changes: list[tuple[str, str, dict[str, str] | None, dict[str, str]]] = []

    for label, repo in WATCHED_REPOS:
        latest = fetch_latest_marker(repo, token)
        current[repo] = latest
        prev = previous.get(repo)
        if prev is None or prev.get("version") != latest.get("version"):
            changes.append((label, repo, prev, latest))

    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(current, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    if args.init or not changes:
        print(f"Standards watch complete (init={args.init}, changes={len(changes)}).")
        return 0

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    lines = [
        f"## Upstream Standards & AAIF Updates ({today})",
        "",
        "New releases or updates were detected across tracked AAIF, CNCF/OpenTelemetry, and OWASP repositories:",
        "",
        "| Standard / Project | Repository | Previous | Latest | Link |",
        "|---|---|---|---|---|",
    ]
    for label, repo, prev, latest in changes:
        prev_v = prev["version"] if prev else "*(new)*"
        lines.append(
            f"| **{label}** | `{repo}` | `{prev_v}` | `{latest['version']}` ({latest['kind']}) | [{latest['title']}]({latest['url']}) |"
        )
    lines.extend(
        [
            "",
            "### Suggested Review Checklist",
            "- [ ] Check if new protocol specs affect `README.md` (Protocol Stack / AAIF table)",
            "- [ ] Check if security or governance advisories affect `patterns/FAILURE-MAP.md` or `patterns/GOVERNANCE-STANDARDS.md`",
            "- [ ] Update affected pattern docs or samples if breaking changes landed",
        ]
    )

    Path(args.report).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Detected {len(changes)} update(s); report written to {args.report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
