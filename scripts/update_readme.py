#!/usr/bin/env python3
"""
Syncs Open-source contributions (GitHub external PRs), Recent writing (Dev.to),
and regenerates the living Instrument Warmth masthead + live telemetry strip SVGs
from real GitHub GraphQL contribution data. Zero external dependencies (stdlib only).
"""

from __future__ import annotations

import html
import json
import math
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

ROOT_DIR = Path(__file__).resolve().parent.parent
README_PATH = ROOT_DIR / "README.md"
ASSETS_DIR = ROOT_DIR / "assets"

REPO_DISPLAY_NAMES = {
    "AI_Powered_Text-to-SQL_RAG_Chatbot": "F1InsightAI",
    "P-ID-Processing-MTO-Extraction-System": "P&ID Intelligence",
    "CTR_Predictor_and_Scorer": "CTR Predictor",
    "OWADD": "vigil-drift",
}

THEMES = {
    "light": {
        "bg": "#ffffff",
        "surface_top": "#ffffff",
        "surface_bot": "#f9f8f5",
        "ink": "#1c1e21",
        "sub": "#575e66",
        "muted": "#656d76",
        "faint": "#6e7781",
        "rule": "#d5d8dc",
        "rule_soft": "#e8eaed",
        "specular": "#ffffff",
        "vermilion": "#c93b2b",
        "amber": "#b37828",
    },
    "dark": {
        "bg": "#0d1117",
        "surface_top": "#141921",
        "surface_bot": "#10141b",
        "ink": "#edf0f5",
        "sub": "#98a1ab",
        "muted": "#848d97",
        "faint": "#848d97",
        "rule": "#2a313b",
        "rule_soft": "#1e242d",
        "specular": "#ffffff",
        "vermilion": "#e05a4f",
        "amber": "#d8a158",
    },
}

SANS_FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Inter', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO_FONT = "ui-monospace, 'SFMono-Regular', 'JetBrainsMono Nerd Font Mono', 'SF Mono', Menlo, Consolas, monospace"


def get_gh_token() -> str | None:
    return os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")


def http_request_json(
    url: str,
    headers: dict[str, str] | None = None,
    payload: dict | None = None,
) -> dict | list:
    req_headers = {
        "User-Agent": f"{GITHUB_USER}-profile-sync",
        "Accept": "application/json",
    }
    if headers:
        req_headers.update(headers)
    data_bytes = None
    if payload is not None:
        data_bytes = json.dumps(payload).encode("utf-8")
        req_headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data_bytes, headers=req_headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def gh_search_issues(query: str, per_page: int = 20) -> dict:
    params = urllib.parse.urlencode(
        {"q": query, "sort": "updated", "order": "desc", "per_page": str(per_page)}
    )
    url = f"https://api.github.com/search/issues?{params}"
    headers = {"Accept": "application/vnd.github+json"}
    token = get_gh_token()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = http_request_json(url, headers=headers)
    if not isinstance(data, dict):
        raise RuntimeError(f"Unexpected GitHub response type: {type(data)}")
    return data


def gh_fetch_telemetry() -> dict:
    """Fetch real contribution calendar + most recently pushed public repo via GraphQL."""
    token = get_gh_token()
    if not token:
        raise RuntimeError("Missing GITHUB_TOKEN / GH_TOKEN for GraphQL query")

    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              firstDay
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
        repositories(first: 10, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, orderBy: {field: PUSHED_AT, direction: DESC}) {
          nodes {
            name
            pushedAt
          }
        }
      }
    }
    """
    resp = http_request_json(
        "https://api.github.com/graphql",
        headers={"Authorization": f"Bearer {token}"},
        payload={"query": query, "variables": {"login": GITHUB_USER}},
    )
    if not isinstance(resp, dict) or "data" not in resp or not resp["data"].get("user"):
        raise RuntimeError(f"Unexpected GraphQL response: {resp}")

    user = resp["data"]["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    last_90 = days[-90:]
    last_168 = days[-168:]

    last_repo = "—"
    last_date = ""
    for repo in user["repositories"]["nodes"]:
        name = repo.get("name", "")
        if name.lower() == GITHUB_USER.lower():
            continue
        last_repo = REPO_DISPLAY_NAMES.get(name, name)
        pushed = repo.get("pushedAt", "")
        if pushed:
            try:
                dt = datetime.fromisoformat(pushed.replace("Z", "+00:00"))
                last_date = dt.strftime("%d %b").upper()
            except ValueError:
                last_date = pushed[:10]
        break

    return {
        "total_year": cal.get("totalContributions", 0),
        "sum_90d": sum(d["contributionCount"] for d in last_90),
        "days_90": [d["contributionCount"] for d in last_90],
        "days_168": [d["contributionCount"] for d in last_168],
        "last_repo": last_repo,
        "last_date": last_date,
    }


def smooth_curve_path(points: list[tuple[float, float]]) -> str:
    """Convert (x, y) points into a smooth cubic Catmull-Rom SVG path."""
    if not points:
        return ""
    if len(points) == 1:
        return f"M {points[0][0]:.2f} {points[0][1]:.2f}"
    parts = [f"M {points[0][0]:.2f} {points[0][1]:.2f}"]
    n = len(points)
    for i in range(n - 1):
        p0 = points[max(0, i - 1)]
        p1 = points[i]
        p2 = points[i + 1]
        p3 = points[min(n - 1, i + 2)]
        c1x = p1[0] + (p2[0] - p0[0]) / 6.0
        c1y = p1[1] + (p2[1] - p0[1]) / 6.0
        c2x = p2[0] - (p3[0] - p1[0]) / 6.0
        c2y = p2[1] - (p3[1] - p1[1]) / 6.0
        parts.append(
            f"C {c1x:.2f} {c1y:.2f}, {c2x:.2f} {c2y:.2f}, {p2[0]:.2f} {p2[1]:.2f}"
        )
    return " ".join(parts)


def build_ridgeline_layers(days_168: list[int], mode: str) -> str:
    """
    Generate 6 overlapping topographic ridgelines from 24 weeks of real commits.
    Back bands stay calm neutral ink; the foreground lead ridge carries a warm
    amber-to-vermilion instrument gradient into your most recent shipping peaks.
    """
    t = THEMES[mode]
    bg = t["bg"]
    ink = t["ink"]

    series = ([0] * max(0, 168 - len(days_168))) + days_168[-168:]

    x_start = 446.0
    x_end = 838.0
    n_bands = 6
    band_len = 28
    base_y_top = 42.0
    band_step = 11.5
    max_amp = 28.0

    max_val = max(series) if any(series) else 1
    opacities = (
        [0.09, 0.13, 0.18, 0.24, 0.31, 0.85]
        if mode == "light"
        else [0.12, 0.17, 0.22, 0.28, 0.35, 0.88]
    )
    layers: list[str] = []

    for b in range(n_bands):
        raw = series[b * band_len : (b + 1) * band_len]
        smoothed: list[float] = []
        for idx in range(0, band_len, 2):
            window = raw[max(0, idx - 1) : min(band_len, idx + 3)]
            smoothed.append(sum(window) / len(window))
        smoothed = [0.0, smoothed[0] * 0.35] + smoothed + [smoothed[-1] * 0.4, 0.0]

        base_y = base_y_top + b * band_step
        pts: list[tuple[float, float]] = []
        total_pts = len(smoothed)
        for i, v in enumerate(smoothed):
            frac = i / (total_pts - 1)
            x = x_start + frac * (x_end - x_start)
            env = min(1.0, frac / 0.18) * min(1.0, (1.0 - frac) / 0.08)
            norm = min(1.0, math.log1p(v) / math.log1p(max(max_val * 0.75, 4.0)))
            y = base_y - (norm * max_amp * env)
            pts.append((x, y))

        stroke_d = smooth_curve_path(pts)
        fill_d = f"{stroke_d} L {x_end:.2f} {base_y + 18:.2f} L {x_start:.2f} {base_y + 18:.2f} Z"
        op = opacities[b]

        if b == n_bands - 1:
            # Foreground lead ridge: subtle warm gradient fill + amber-to-vermilion stroke
            layers.append(
                f'    <path d="{fill_d}" fill="{bg}" />\n'
                f'    <path d="{fill_d}" fill="url(#lead-fill-{mode})" />\n'
                f'    <path class="ridge-live" d="{stroke_d}" fill="none" stroke="url(#lead-stroke-{mode})" stroke-width="1.25" stroke-opacity="{op:.2f}" stroke-linecap="round" />'
            )
        else:
            layers.append(
                f'    <path d="{fill_d}" fill="{bg}" />\n'
                f'    <path d="{stroke_d}" fill="none" stroke="{ink}" stroke-width="0.9" stroke-opacity="{op:.2f}" stroke-linecap="round" />'
            )

    return "\n".join(layers)


def render_header_svg(telemetry: dict, mode: str) -> str:
    t = THEMES[mode]
    ridges = build_ridgeline_layers(telemetry.get("days_168", []), mode)
    glow_op = "0.06" if mode == "dark" else "0.045"
    lead_fill_op = "0.10" if mode == "dark" else "0.07"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 122" width="840" height="122" role="img" aria-label="Venkateswara Sahu — Building verifiable AI systems, document pipelines, and systems OSS">
  <defs>
    <linearGradient id="ridge-fade-{mode}" x1="446" y1="0" x2="840" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="white" stop-opacity="0" />
      <stop offset="16%" stop-color="white" stop-opacity="1" />
      <stop offset="94%" stop-color="white" stop-opacity="1" />
      <stop offset="100%" stop-color="white" stop-opacity="0.72" />
    </linearGradient>
    <mask id="ridge-mask-{mode}">
      <rect x="446" y="0" width="394" height="112" fill="url(#ridge-fade-{mode})" />
    </mask>
    <linearGradient id="lead-stroke-{mode}" x1="446" y1="0" x2="838" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["muted"]}" />
      <stop offset="48%" stop-color="{t["amber"]}" />
      <stop offset="100%" stop-color="{t["vermilion"]}" />
    </linearGradient>
    <linearGradient id="lead-fill-{mode}" x1="0" y1="74" x2="0" y2="112" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["vermilion"]}" stop-opacity="{lead_fill_op}" />
      <stop offset="100%" stop-color="{t["vermilion"]}" stop-opacity="0" />
    </linearGradient>
    <radialGradient id="ambient-warm-{mode}" cx="760" cy="76" r="150" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["vermilion"]}" stop-opacity="{glow_op}" />
      <stop offset="100%" stop-color="{t["vermilion"]}" stop-opacity="0" />
    </radialGradient>
  </defs>
  <style>
    .name {{
      font-family: {SANS_FONT};
      font-size: 25px;
      font-weight: 600;
      letter-spacing: -0.03em;
      fill: {t["ink"]};
    }}
    .thesis {{
      font-family: {SANS_FONT};
      font-size: 13.5px;
      font-weight: 400;
      letter-spacing: -0.005em;
      fill: {t["sub"]};
    }}
    .cred {{
      font-family: {MONO_FONT};
      font-size: 10px;
      font-weight: 400;
      letter-spacing: 0.06em;
      fill: {t["muted"]};
    }}
    .micro {{
      font-family: {MONO_FONT};
      font-size: 9px;
      font-weight: 500;
      letter-spacing: 0.12em;
      fill: {t["faint"]};
    }}
    .ridge-live {{
      animation: breathe 9s ease-in-out infinite;
    }}
    .pulse-dot {{
      animation: pulse 4.5s ease-in-out infinite;
    }}
    @keyframes breathe {{
      0%, 100% {{ stroke-opacity: 0.72; }}
      50% {{ stroke-opacity: 0.96; }}
    }}
    @keyframes pulse {{
      0%, 100% {{ fill-opacity: 0.95; }}
      50% {{ fill-opacity: 0.35; }}
    }}
  </style>

  <!-- Whisper ambient warmth behind recent shipping peaks -->
  <rect x="446" y="10" width="394" height="104" fill="url(#ambient-warm-{mode})" />

  <!-- Corner registration ticks -->
  <line x1="0.5" y1="6.5" x2="10.5" y2="6.5" stroke="{t["rule"]}" stroke-width="1" />
  <line x1="0.5" y1="6.5" x2="0.5" y2="14.5" stroke="{t["rule"]}" stroke-width="1" />
  <line x1="829.5" y1="6.5" x2="839.5" y2="6.5" stroke="{t["rule"]}" stroke-width="1" />
  <line x1="839.5" y1="6.5" x2="839.5" y2="14.5" stroke="{t["rule"]}" stroke-width="1" />

  <!-- Subtle warm live indicator + 24W label -->
  <circle cx="700" cy="13" r="2.5" fill="{t["vermilion"]}" class="pulse-dot" />
  <text x="822" y="16" text-anchor="end" class="micro">24W SIGNAL · LIVE</text>

  <!-- Living 24-week contribution ridgeline field -->
  <g mask="url(#ridge-mask-{mode})">
{ridges}
  </g>

  <!-- Additive typographic lockup -->
  <text x="0" y="47" class="name">Venkateswara Sahu</text>
  <text x="0" y="70" class="thesis">Building verifiable AI systems, document pipelines &amp; systems OSS.</text>
  <text x="0" y="93" class="cred">EX-TRANSORG ANALYTICS (GENAI INTERN, 2026) · OPEN TO APPLIED AI / ML</text>

  <!-- Precision hairline baseline with vermilion + amber instrument anchor -->
  <line x1="0" y1="114.5" x2="840" y2="114.5" stroke="{t["rule"]}" stroke-width="1" />
  <line x1="0" y1="114.5" x2="42" y2="114.5" stroke="{t["vermilion"]}" stroke-width="1.75" />
  <line x1="46" y1="114.5" x2="58" y2="114.5" stroke="{t["amber"]}" stroke-width="1.75" />
  <line x1="839.5" y1="110.5" x2="839.5" y2="118.5" stroke="{t["rule"]}" stroke-width="1" />
</svg>
"""


def render_telemetry_svg(
    telemetry: dict, merged_count: int, open_count: int, mode: str
) -> str:
    t = THEMES[mode]
    sum_90d = telemetry.get("sum_90d", 0)
    last_repo = telemetry.get("last_repo", "—")
    if len(last_repo) > 19:
        last_repo = last_repo[:18] + "…"
    last_date = telemetry.get("last_date", "")

    days_90 = telemetry.get("days_90", [0] * 90)
    days_90 = ([0] * max(0, 90 - len(days_90))) + days_90[-90:]
    buckets = [sum(days_90[i : i + 3]) for i in range(0, 90, 3)]
    max_b = max(buckets) if any(buckets) else 1

    # VU-meter inspired cadence barcode: muted neutral baseline, amber mid-peaks, vermilion high-peaks
    bars: list[str] = []
    bar_x0 = 678.0
    bar_step = 4.9
    base_y = 39.5
    max_h = 16.0
    for i, val in enumerate(buckets):
        x = bar_x0 + i * bar_step
        if val <= 0:
            h = 1.5
            fill = t["ink"]
            op = 0.18
        else:
            norm = math.log1p(val) / math.log1p(max_b)
            h = 3.0 + norm * (max_h - 3.0)
            if norm >= 0.80:
                fill = t["vermilion"]
                op = 0.92
            elif norm >= 0.56:
                fill = t["amber"]
                op = 0.86
            else:
                fill = t["ink"]
                op = 0.34 + norm * 0.36
        y = base_y - h
        bars.append(
            f'  <rect x="{x:.1f}" y="{y:.1f}" width="2" height="{h:.1f}" rx="0.6" fill="{fill}" fill-opacity="{op:.2f}" />'
        )
    bars_svg = "\n".join(bars)

    spec_op = "0.08" if mode == "dark" else "0.7"
    date_part = (
        f'<tspan fill="{t["vermilion"]}">&#160;·&#160;</tspan><tspan fill="{t["sub"]}">{html.escape(last_date)}</tspan>'
        if last_date
        else ""
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 50" width="840" height="50" role="img" aria-label="Live GitHub activity telemetry">
  <defs>
    <linearGradient id="tel-bg-{mode}" x1="0" y1="0" x2="0" y2="50" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t["surface_top"]}" />
      <stop offset="100%" stop-color="{t["surface_bot"]}" />
    </linearGradient>
  </defs>
  <style>
    .k {{
      font-family: {MONO_FONT};
      font-size: 9px;
      font-weight: 500;
      letter-spacing: 0.11em;
      fill: {t["faint"]};
    }}
    .v {{
      font-family: {MONO_FONT};
      font-size: 13px;
      font-weight: 600;
      letter-spacing: -0.01em;
      fill: {t["ink"]};
    }}
    .v-amber {{
      font-family: {MONO_FONT};
      font-size: 13px;
      font-weight: 600;
      letter-spacing: -0.01em;
      fill: {t["amber"]};
    }}
    .v-sm {{
      font-family: {MONO_FONT};
      font-size: 11.5px;
      font-weight: 500;
      letter-spacing: -0.01em;
      fill: {t["ink"]};
    }}
  </style>

  <rect x="0.5" y="0.5" width="839" height="49" rx="6" fill="url(#tel-bg-{mode})" stroke="{t["rule"]}" stroke-width="1" />
  <line x1="8" y1="1.5" x2="832" y2="1.5" stroke="{t["specular"]}" stroke-opacity="{spec_op}" stroke-width="1" />

  <!-- Dividers -->
  <line x1="158.5" y1="10" x2="158.5" y2="40" stroke="{t["rule_soft"]}" stroke-width="1" />
  <line x1="296.5" y1="10" x2="296.5" y2="40" stroke="{t["rule_soft"]}" stroke-width="1" />
  <line x1="422.5" y1="10" x2="422.5" y2="40" stroke="{t["rule_soft"]}" stroke-width="1" />
  <line x1="658.5" y1="10" x2="658.5" y2="40" stroke="{t["rule_soft"]}" stroke-width="1" />

  <text x="16" y="18" class="k">COMMITS · 90D</text>
  <text x="16" y="37" class="v">{sum_90d}</text>

  <text x="174" y="18" class="k">OSS MERGED</text>
  <text x="174" y="37" class="v-amber">{merged_count}</text>

  <text x="312" y="18" class="k">IN REVIEW</text>
  <text x="312" y="37" class="v">{open_count}</text>

  <text x="438" y="18" class="k">LAST SHIPPED</text>
  <text x="438" y="36.5" class="v-sm">{html.escape(last_repo)}{date_part}</text>

  <text x="678" y="18" class="k">CADENCE · 90D</text>
{bars_svg}
</svg>
"""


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


def fetch_oss_data() -> tuple[list[dict], int, list[dict]]:
    merged_q = f"is:pr author:{GITHUB_USER} is:merged -user:{GITHUB_USER} is:public"
    open_q = f"is:pr author:{GITHUB_USER} is:open -user:{GITHUB_USER} is:public"

    merged_resp = gh_search_issues(merged_q, per_page=MAX_MERGED_PRS)
    open_resp = gh_search_issues(open_q, per_page=MAX_OPEN_PRS)

    merged_items = merged_resp.get("items", [])
    merged_total = merged_resp.get("total_count", len(merged_items))
    open_items = open_resp.get("items", [])
    return merged_items, merged_total, open_items


def build_oss_section(
    merged_items: list[dict], merged_total: int, open_items: list[dict]
) -> str:
    lines: list[str] = []

    for item in merged_items[:MAX_MERGED_PRS]:
        repo = short_repo_name(repo_from_api_url(item.get("repository_url", "")))
        num = item["number"]
        url = item["html_url"]
        title = escape_md(item.get("title", ""))
        lines.append(f"- **[{repo}#{num}]({url})** — {title}")

    if merged_total > len(merged_items[:MAX_MERGED_PRS]):
        merged_q = f"is:pr author:{GITHUB_USER} is:merged -user:{GITHUB_USER} is:public"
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
    articles = http_request_json(url)
    if not isinstance(articles, list):
        raise RuntimeError(f"Unexpected Dev.to response type: {type(articles)}")

    if not articles:
        return "_No published articles found yet._"

    lines: list[str] = []
    for art in articles[:MAX_ARTICLES]:
        title = escape_md(art.get("title", ""))
        art_url = art.get("url", "")
        pub = format_month_year(art.get("published_at", ""))
        suffix = f" &nbsp;·&nbsp; <sub>{pub}</sub>" if pub else ""
        lines.append(f"- [{title}]({art_url}){suffix}")

    return "\n".join(lines)


def replace_block(content: str, start_marker: str, end_marker: str, body: str) -> str:
    pattern = re.compile(
        rf"({re.escape(start_marker)})\n.*?(?={re.escape(end_marker)})",
        re.DOTALL,
    )
    if not pattern.search(content):
        raise ValueError(f"Markers {start_marker} / {end_marker} not found in README.md")
    return pattern.sub(lambda m: f"{m.group(1)}\n{body}\n", content, count=1)


def write_if_changed(path: Path, content: str) -> bool:
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return False
    path.write_text(content, encoding="utf-8")
    return True


def main() -> int:
    changed = False
    merged_items: list[dict] = []
    merged_total = 0
    open_items: list[dict] = []

    oss_ok = False
    try:
        merged_items, merged_total, open_items = fetch_oss_data()
        oss_ok = True
    except (urllib.error.URLError, RuntimeError, KeyError) as exc:
        print(f"Warning: failed to fetch OSS PRs ({exc}).", file=sys.stderr)

    try:
        telemetry = gh_fetch_telemetry()
        ASSETS_DIR.mkdir(parents=True, exist_ok=True)
        for mode in ("light", "dark"):
            h_changed = write_if_changed(
                ASSETS_DIR / f"header-{mode}.svg", render_header_svg(telemetry, mode)
            )
            t_changed = write_if_changed(
                ASSETS_DIR / f"telemetry-{mode}.svg",
                render_telemetry_svg(
                    telemetry,
                    merged_total if oss_ok else 3,
                    len(open_items) if oss_ok else 0,
                    mode,
                ),
            )
            changed = changed or h_changed or t_changed
    except (urllib.error.URLError, RuntimeError, KeyError) as exc:
        print(f"Warning: failed to refresh telemetry SVGs ({exc}).", file=sys.stderr)

    if README_PATH.exists():
        original = README_PATH.read_text(encoding="utf-8")
        updated = original

        if oss_ok:
            try:
                oss_md = build_oss_section(merged_items, merged_total, open_items)
                updated = replace_block(
                    updated, "<!-- OSS_START -->", "<!-- OSS_END -->", oss_md
                )
            except ValueError as exc:
                print(f"Warning: {exc}", file=sys.stderr)

        try:
            writing_md = build_writing_section()
            updated = replace_block(
                updated, "<!-- WRITING_START -->", "<!-- WRITING_END -->", writing_md
            )
        except (urllib.error.URLError, RuntimeError, KeyError, ValueError) as exc:
            print(f"Warning: failed to refresh Writing section ({exc}).", file=sys.stderr)

        if updated != original:
            README_PATH.write_text(updated, encoding="utf-8")
            changed = True

    print("Profile assets/README updated." if changed else "Already up to date.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
