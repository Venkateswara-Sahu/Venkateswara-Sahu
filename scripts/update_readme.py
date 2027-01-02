#!/usr/bin/env python3
"""
Syncs the live TOML Systems Manifest, Open-source contributions (GitHub external PRs),
and Recent writing (Dev.to) into README.md between marker comments.
Zero external dependencies (stdlib only).
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

GITHUB_USER = os.environ.get("PROFILE_GITHUB_USER", "Venkateswara-Sahu")
DEVTO_USER = os.environ.get("PROFILE_DEVTO_USER", "venkateswara_sahu")
MAX_MERGED_PRS = int(os.environ.get("PROFILE_MAX_MERGED_PRS", "6"))
MAX_OPEN_PRS = int(os.environ.get("PROFILE_MAX_OPEN_PRS", "12"))
MAX_ARTICLES = int(os.environ.get("PROFILE_MAX_ARTICLES", "5"))
README_PATH = Path(__file__).resolve().parent.parent / "README.md"


def http_get_json(url: str, headers: dict[str, str] | None = None) -> dict | list:
    req_headers = {
        "User-Agent": f"{GITHUB_USER}-profile-sync",
        "Accept": "application/json",
    }
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def gh_search_issues(query: str, per_page: int = 20) -> dict:
    params = urllib.parse.urlencode(
        {"q": query, "sort": "updated", "order": "desc", "per_page": str(per_page)}
    )
    url = f"https://api.github.com/search/issues?{params}"
    headers = {"Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = http_get_json(url, headers=headers)
    if not isinstance(data, dict):
        raise RuntimeError(f"Unexpected GitHub response type: {type(data)}")
    return data


def repo_from_api_url(repository_url: str) -> str:
    parts = repository_url.rstrip("/").split("/")
    if len(parts) >= 2:
        return f"{parts[-2]}/{parts[-1]}"
    return repository_url


def short_repo_name(full_repo: str) -> str:
    return full_repo.split("/", 1)[-1] if "/" in full_repo else full_repo


def non_breaking_name(name: str) -> str:
    return name.replace("-", "\u2011")


def escape_md(text: str) -> str:
    cleaned = " ".join((text or "").split())
    return cleaned.replace("[", "\\[").replace("]", "\\]")


def unique_repo_names(items: list[dict], limit: int = 7) -> list[str]:
    seen: list[str] = []
    for item in items:
        repo = short_repo_name(repo_from_api_url(item.get("repository_url", "")))
        if repo and repo not in seen:
            seen.append(repo)
    if len(seen) > limit:
        return seen[: limit - 1] + [f"+{len(seen) - (limit - 1)} more"]
    return seen


def fetch_oss_data() -> tuple[dict, dict]:
    merged_q = f"is:pr author:{GITHUB_USER} is:merged -user:{GITHUB_USER} is:public"
    open_q = f"is:pr author:{GITHUB_USER} is:open -user:{GITHUB_USER} is:public"
    merged_resp = gh_search_issues(merged_q, per_page=max(MAX_MERGED_PRS, 20))
    open_resp = gh_search_issues(open_q, per_page=max(MAX_OPEN_PRS, 20))
    return merged_resp, open_resp


def build_manifest_section(merged_resp: dict, open_resp: dict) -> str:
    merged_items = merged_resp.get("items", [])
    merged_total = merged_resp.get("total_count", len(merged_items))
    open_items = open_resp.get("items", [])
    open_total = open_resp.get("total_count", len(open_items))

    merged_repos = unique_repo_names(merged_items, limit=7)
    open_repos = unique_repo_names(open_items, limit=7)

    merged_str = str(merged_total)
    open_str = str(open_total)
    num_width = max(len(merged_str), len(open_str))

    merged_comment = f"  # {' · '.join(merged_repos)}" if merged_repos else ""
    open_comment = f"  # {' · '.join(open_repos)}" if open_repos else ""

    return "\n".join(
        [
            "```toml",
            "[engineer]",
            'prev    = "GenAI Intern · TransOrg Analytics (Pickl.AI), 2026"',
            'open_to = ["Bengaluru", "Hyderabad", "Pune", "NCR", "Remote"]',
            'focus   = ["LLM Tooling", "Document Extraction", "ML Reliability", "Systems OSS"]',
            "",
            "[runtime]",
            'languages = ["Python", "Go", "Rust", "SQL", "TypeScript"]',
            'pypi      = "vigil-drift"',
            'hf_space  = "RiverStead/Text-to-SQL_RAG_Chatbot"',
            "",
            "[upstream_oss]",
            f"merged    = {merged_str:<{num_width}}{merged_comment}",
            f"in_review = {open_str:<{num_width}}{open_comment}",
            "```",
        ]
    )


def build_oss_section(merged_resp: dict, open_resp: dict) -> str:
    merged_q = f"is:pr author:{GITHUB_USER} is:merged -user:{GITHUB_USER} is:public"
    merged_items = merged_resp.get("items", [])
    merged_total = merged_resp.get("total_count", len(merged_items))
    open_items = open_resp.get("items", [])

    lines: list[str] = []

    for item in merged_items[:MAX_MERGED_PRS]:
        repo = short_repo_name(repo_from_api_url(item.get("repository_url", "")))
        num = item["number"]
        url = item["html_url"]
        title = escape_md(item.get("title", ""))
        lines.append(f"- **[{repo}#{num}]({url})** — {title}")

    if merged_total > len(merged_items[:MAX_MERGED_PRS]):
        all_merged_url = f"https://github.com/pulls?q={urllib.parse.quote(merged_q)}"
        lines.append(f"- *[View all {merged_total} merged external PRs →]({all_merged_url})*")

    if open_items:
        grouped: dict[str, list[str]] = {}
        for item in open_items[:MAX_OPEN_PRS]:
            repo = non_breaking_name(
                short_repo_name(repo_from_api_url(item.get("repository_url", "")))
            )
            num = item["number"]
            url = item["html_url"]
            grouped.setdefault(repo, []).append(f"[#{num}]({url})")

        segments = [f"**{repo}** {' '.join(prs)}" for repo, prs in grouped.items()]
        if lines:
            lines.append("")
        lines.append("<sub>In review · " + " &nbsp;·&nbsp; ".join(segments) + "</sub>")

    if not lines:
        return "_No public external pull requests found yet._"

    return "\n".join(lines)


def format_month_year(iso_date: str) -> str:
    if not iso_date:
        return ""
    try:
        dt = datetime.fromisoformat(iso_date.replace("Z", "+00:00"))
        return dt.strftime("%b %Y")
    except ValueError:
        return iso_date[:10]


def build_writing_section() -> str:
    params = urllib.parse.urlencode(
        {"username": DEVTO_USER, "per_page": str(MAX_ARTICLES)}
    )
    url = f"https://dev.to/api/articles?{params}"
    articles = http_get_json(url)
    if not isinstance(articles, list):
        raise RuntimeError(f"Unexpected Dev.to response type: {type(articles)}")

    if not articles:
        return "_No published articles found yet._"

    lines: list[str] = []
    for art in articles[:MAX_ARTICLES]:
        title = escape_md(art.get("title", ""))
        art_url = art.get("url", "")
        pub = format_month_year(art.get("published_at", ""))
        if pub:
            pub_nbsp = pub.replace(" ", "&nbsp;")
            lines.append(f"- <sub>{pub_nbsp}</sub> &nbsp;·&nbsp; [{title}]({art_url})")
        else:
            lines.append(f"- [{title}]({art_url})")

    return "\n".join(lines)


def replace_block(content: str, start_marker: str, end_marker: str, body: str) -> str:
    pattern = re.compile(
        rf"({re.escape(start_marker)})\n.*?(?={re.escape(end_marker)})",
        re.DOTALL,
    )
    if not pattern.search(content):
        raise ValueError(f"Markers {start_marker} / {end_marker} not found in README.md")
    return pattern.sub(lambda m: f"{m.group(1)}\n{body}\n", content, count=1)


def main() -> int:
    original = README_PATH.read_text(encoding="utf-8")
    updated = original

    try:
        merged_resp, open_resp = fetch_oss_data()
        if "<!-- MANIFEST_START -->" in updated:
            manifest_md = build_manifest_section(merged_resp, open_resp)
            updated = replace_block(
                updated, "<!-- MANIFEST_START -->", "<!-- MANIFEST_END -->", manifest_md
            )
        oss_md = build_oss_section(merged_resp, open_resp)
        updated = replace_block(updated, "<!-- OSS_START -->", "<!-- OSS_END -->", oss_md)
    except (urllib.error.URLError, RuntimeError, KeyError) as exc:
        print(
            f"Warning: failed to refresh OSS/Manifest sections ({exc}); keeping existing content.",
            file=sys.stderr,
        )

    try:
        writing_md = build_writing_section()
        updated = replace_block(
            updated, "<!-- WRITING_START -->", "<!-- WRITING_END -->", writing_md
        )
    except (urllib.error.URLError, RuntimeError, KeyError) as exc:
        print(
            f"Warning: failed to refresh Writing section ({exc}); keeping existing content.",
            file=sys.stderr,
        )

    if updated != original:
        README_PATH.write_text(updated, encoding="utf-8")
        print("README.md updated.")
    else:
        print("README.md already up to date.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
