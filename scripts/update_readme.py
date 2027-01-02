#!/usr/bin/env python3
"""
Syncs Open-source contributions (GitHub external PRs), Recent writing (Dev.to),
and regenerates the living monochrome masthead + live telemetry strip SVGs from
real GitHub GraphQL contribution data. Zero external dependencies (stdlib only).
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
        "ink": "#1f2328",
        "sub": "#59636e",
        "muted": "#6e7781",
        "faint": "#8c959f",
        "rule": "#d0d7de",
        "rule_soft": "#e5e9ee",
    },
    "dark": {
        "bg": "#0d1117",
        "ink": "#e6edf3",
        "sub": "#8b949e",
        "muted": "#7d8590",
        "faint": "#6e7681",
        "rule": "#30363d",
        "rule_soft": "#21262d",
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
    last_168 = days[-168:]  # 24 weeks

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
    Generate 6 overlapping monochrome topographic ridgelines from 24 weeks of
    real contribution counts (4 weeks = 28 days per horizon band, smoothed).
    Each ridge fills with the canvas background to occlude lines behind it.
    """
    t = THEMES[mode]
    bg = t["bg"]
    ink = t["ink"]

    # Ensure exactly 168 points (pad front with 0 if needed)
    series = ([0] * max(0, 168 - len(days_168))) + days_168[-168:]

    x_start = 436.0
    x_end = 838.0
    n_bands = 6
    band_len = 28  # 4 weeks per band
    base_y_top = 42.0
    band_step = 11.5
    max_amp = 28.0

    # Global soft-log scale so spikes feel sculptural without clipping
    max_val = max(series) if any(series) else 1

    # Opacities step forward cleanly from distant back ridge to foreground ridge
    opacities = (
        [0.10, 0.14, 0.20, 0.26, 0.34, 0.44]
        if mode == "light"
        else [0.14, 0.19, 0.25, 0.32, 0.40, 0.50]
    )
    layers: list[str] = []

    for b in range(n_bands):
        raw = series[b * band_len : (b + 1) * band_len]
        # Resample 28 days into 15 smooth architectural control points (2-day windows + subtle kernel)
        smoothed: list[float] = []
        for idx in range(0, band_len, 2):
            window = raw[max(0, idx - 1) : min(band_len, idx + 3)]
            val = sum(window) / len(window)
            smoothed.append(val)
        # Taper cleanly to 0 at far left & slight calm edge on right
        smoothed = [0.0, smoothed[0] * 0.35] + smoothed + [smoothed[-1] * 0.4, 0.0]

        base_y = base_y_top + b * band_step
        pts: list[tuple[float, float]] = []
        total_pts = len(smoothed)
        for i, v in enumerate(smoothed):
            frac = i / (total_pts - 1)
            x = x_start + frac * (x_end - x_start)
            # Soft taper envelope on the left edge so ridges emerge smoothly
            env = min(1.0, frac / 0.18) * min(1.0, (1.0 - frac) / 0.08)
            norm = math.log1p(v) / math.log1p(max(max_val * 0.75, 4.0))
            norm = min(1.0, norm)
            # Subtle organic baseline whisper (0.6px) so flat weeks remain crisp, never dead
            y = base_y - (norm * max_amp * env)
            pts.append((x, y))

        stroke_d = smooth_curve_path(pts)
        fill_d = f"{stroke_d} L {x_end:.2f} {base_y + 18:.2f} L {x_start:.2f} {base_y + 18:.2f} Z"
        op = opacities[b]
        cls = ' class="ridge-live"' if b == n_bands - 1 else ""
        layers.append(
            f'    <path d="{fill_d}" fill="{bg}" />\n'
            f'    <path{cls} d="{stroke_d}" fill="none" stroke="{ink}" stroke-width="0.95" stroke-opacity="{op:.2f}" stroke-linecap="round" />'
        )

    return "\n".join(layers)


def render_header_svg(telemetry: dict, mode: str) -> str:
    t = THEMES[mode]
    ridges = build_ridgeline_layers(telemetry.get("days_168", []), mode)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 124" width="840" height="124" role="img" aria-label="Venkateswara Sahu — Applied AI &amp; ML Engineer">
  <defs>
    <linearGradient id="ridge-fade-{mode}" x1="436" y1="0" x2="840" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="white" stop-opacity="0" />
      <stop offset="16%" stop-color="white" stop-opacity="1" />
      <stop offset="94%" stop-color="white" stop-opacity="1" />
      <stop offset="100%" stop-color="white" stop-opacity="0.7" />
    </linearGradient>
    <mask id="ridge-mask-{mode}">
      <rect x="436" y="0" width="404" height="114" fill="url(#ridge-fade-{mode})" />
    </mask>
  </defs>
  <style>
    .name {{
      font-family: {SANS_FONT};
      font-size: 25px;
      font-weight: 600;
      letter-spacing: -0.03em;
      fill: {t["ink"]};
    }}
    .role {{
      font-family: {SANS_FONT};
      font-size: 13.5px;
      font-weight: 400;
      letter-spacing: -0.005em;
      fill: {t["sub"]};
    }}
    .focus {{
      font-family: {MONO_FONT};
      font-size: 10px;
      font-weight: 400;
      letter-spacing: 0.06em;
      fill: {t["muted"]};
    }}
    .micro {{
      font-family: {MONO_FONT};
      font-size: 8.5px;
      font-weight: 500;
      letter-spacing: 0.14em;
      fill: {t["faint"]};
    }}
    .ridge-live {{
      animation: breathe 10s ease-in-out infinite;
    }}
    @keyframes breathe {{
      0%, 100% {{ stroke-opacity: 0.34; }}
      50% {{ stroke-opacity: 0.56; }}
    }}
  </style>

  <!-- Corner registration ticks -->
  <line x1="0.5" y1="6.5" x2="10.5" y2="6.5" stroke="{t["rule"]}" stroke-width="1" />
  <line x1="0.5" y1="6.5" x2="0.5" y2="14.5" stroke="{t["rule"]}" stroke-width="1" />
  <line x1="829.5" y1="6.5" x2="839.5" y2="6.5" stroke="{t["rule"]}" stroke-width="1" />
  <line x1="839.5" y1="6.5" x2="839.5" y2="14.5" stroke="{t["rule"]}" stroke-width="1" />

  <!-- Living 24-week contribution ridgeline field -->
  <text x="822" y="16" text-anchor="end" class="micro">24W SIGNAL · LIVE</text>
  <g mask="url(#ridge-mask-{mode})">
{ridges}
  </g>

  <!-- Typographic lockup -->
  <text x="0" y="48" class="name">Venkateswara Sahu</text>
  <text x="0" y="71" class="role">Applied AI &amp; ML Engineer</text>
  <text x="0" y="94" class="focus">LLM TOOLING · DOCUMENT EXTRACTION · ML RELIABILITY · SYSTEMS OSS</text>

  <!-- Precision hairline baseline -->
  <line x1="0" y1="115.5" x2="840" y2="115.5" stroke="{t["rule"]}" stroke-width="1" />
  <line x1="0" y1="115.5" x2="46" y2="115.5" stroke="{t["ink"]}" stroke-width="1.5" />
  <line x1="839.5" y1="111.5" x2="839.5" y2="119.5" stroke="{t["rule"]}" stroke-width="1" />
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
    last_label = f"{last_repo} · {last_date}" if last_date else last_repo

    # Build 30-bar micro cadence sparkline (3-day buckets across 90 days)
    days_90 = telemetry.get("days_90", [0] * 90)
    days_90 = ([0] * max(0, 90 - len(days_90))) + days_90[-90:]
    buckets = [sum(days_90[i : i + 3]) for i in range(0, 90, 3)]
    max_b = max(buckets) if any(buckets) else 1

    bars: list[str] = []
    bar_x0 = 678.0
    bar_step = 4.9
    base_y = 39.0
    max_h = 16.0
    for i, val in enumerate(buckets):
        x = bar_x0 + i * bar_step
        if val <= 0:
            h = 1.5
            op = 0.20
        else:
            norm = math.log1p(val) / math.log1p(max_b)
            h = 3.0 + norm * (max_h - 3.0)
            op = 0.35 + norm * 0.55
        y = base_y - h
        bars.append(
            f'  <rect x="{x:.1f}" y="{y:.1f}" width="2" height="{h:.1f}" rx="0.6" fill="{t["ink"]}" fill-opacity="{op:.2f}" />'
        )
    bars_svg = "\n".join(bars)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 50" width="840" height="50" role="img" aria-label="Live GitHub activity telemetry">
  <style>
    .k {{
      font-family: {MONO_FONT};
      font-size: 8.5px;
      font-weight: 500;
      letter-spacing: 0.12em;
      fill: {t["faint"]};
    }}
    .v {{
      font-family: {MONO_FONT};
      font-size: 13px;
      font-weight: 600;
      letter-spacing: -0.01em;
      fill: {t["ink"]};
    }}
    .v-sm {{
      font-family: {MONO_FONT};
      font-size: 11.5px;
      font-weight: 500;
      letter-spacing: -0.01em;
      fill: {t["ink"]};
    }}
  </style>

  <rect x="0.5" y="0.5" width="839" height="49" rx="6" fill="none" stroke="{t["rule"]}" stroke-width="1" />

  <!-- Dividers -->
  <line x1="158.5" y1="10" x2="158.5" y2="40" stroke="{t["rule_soft"]}" stroke-width="1" />
  <line x1="296.5" y1="10" x2="296.5" y2="40" stroke="{t["rule_soft"]}" stroke-width="1" />
  <line x1="422.5" y1="10" x2="422.5" y2="40" stroke="{t["rule_soft"]}" stroke-width="1" />
  <line x1="658.5" y1="10" x2="658.5" y2="40" stroke="{t["rule_soft"]}" stroke-width="1" />

  <!-- Cell 1 -->
  <text x="16" y="18" class="k">COMMITS · 90D</text>
  <text x="16" y="37" class="v">{sum_90d}</text>

  <!-- Cell 2 -->
  <text x="174" y="18" class="k">OSS MERGED</text>
  <text x="174" y="37" class="v">{merged_count}</text>

  <!-- Cell 3 -->
  <text x="312" y="18" class="k">IN REVIEW</text>
  <text x="312" y="37" class="v">{open_count}</text>

  <!-- Cell 4 -->
  <text x="438" y="18" class="k">LAST SHIPPED</text>
  <text x="438" y="36.5" class="v-sm">{html.escape(last_label)}</text>

  <!-- Cell 5: 90D cadence barcode -->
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


def escape_html_text(text: str) -> str:
    cleaned = " ".join((text or "").split())
    return html.escape(cleaned, quote=False)


def fetch_oss_data() -> tuple[list[dict], int, list[dict]]:
    merged_q = f"is:pr author:{GITHUB_USER} is:merged -user:{GITHUB_USER} is:public"
    open_q = f"is:pr author:{GITHUB_USER} is:open -user:{GITHUB_USER} is:public"

    merged_resp = gh_search_issues(merged_q, per_page=MAX_MERGED_PRS)
    open_resp = gh_search_issues(open_q, per_page=MAX_OPEN_PRS)

    merged_items = merged_resp.get("items", [])
    merged_total = merged_resp.get("total_count", len(merged_items))
    open_items = open_resp.get("items", [])
    return merged_items, merged_total, open_items


def build_oss_column(
    merged_items: list[dict], merged_total: int, open_items: list[dict]
) -> str:
    lines: list[str] = []

    if merged_items:
        lines.append("<sub><code>MERGED</code></sub><br />")
        for item in merged_items[:MAX_MERGED_PRS]:
            repo = short_repo_name(repo_from_api_url(item.get("repository_url", "")))
            num = item["number"]
            url = item["html_url"]
            title = escape_html_text(item.get("title", ""))
            lines.append(
                f'• <a href="{url}"><b>{html.escape(repo)}#{num}</b></a> — {title}<br />'
            )

    if merged_total > len(merged_items[:MAX_MERGED_PRS]):
        merged_q = f"is:pr author:{GITHUB_USER} is:merged -user:{GITHUB_USER} is:public"
        all_merged_url = f"https://github.com/pulls?q={urllib.parse.quote(merged_q)}"
        lines.append(
            f'<sub><a href="{all_merged_url}">View all {merged_total} merged PRs →</a></sub><br />'
        )

    if open_items:
        if lines:
            lines.append("<br />")
        grouped: dict[str, list[str]] = {}
        for item in open_items[:MAX_OPEN_PRS]:
            repo = short_repo_name(repo_from_api_url(item.get("repository_url", "")))
            num = item["number"]
            url = item["html_url"]
            grouped.setdefault(repo, []).append(f'<a href="{url}">#{num}</a>')

        segments = [
            f"<code>{html.escape(repo)}</code> {' '.join(prs)}"
            for repo, prs in grouped.items()
        ]
        lines.append("<sub><code>IN REVIEW</code></sub><br />")
        lines.append("<sub>" + " · ".join(segments) + "</sub>")

    if not lines:
        return "<sub>No public external pull requests found yet.</sub>"

    return "\n".join(lines)


def format_month_year(iso_date: str) -> str:
    if not iso_date:
        return ""
    try:
        dt = datetime.fromisoformat(iso_date.replace("Z", "+00:00"))
        return dt.strftime("%b %Y")
    except ValueError:
        return iso_date[:10]


def build_writing_column() -> str:
    params = urllib.parse.urlencode(
        {"username": DEVTO_USER, "per_page": str(MAX_ARTICLES)}
    )
    url = f"https://dev.to/api/articles?{params}"
    articles = http_request_json(url)
    if not isinstance(articles, list):
        raise RuntimeError(f"Unexpected Dev.to response type: {type(articles)}")

    if not articles:
        return "<sub>No published articles found yet.</sub>"

    lines: list[str] = ["<sub><code>DEV.TO</code></sub><br />"]
    for art in articles[:MAX_ARTICLES]:
        title = escape_html_text(art.get("title", ""))
        art_url = art.get("url", "")
        pub = format_month_year(art.get("published_at", ""))
        date_tag = f"<code>{html.escape(pub)}</code> " if pub else ""
        lines.append(f'• {date_tag}<a href="{art_url}">{title}</a><br />')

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

    # Regenerate living SVGs if GraphQL telemetry succeeds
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

    # Update README blocks
    if README_PATH.exists():
        original = README_PATH.read_text(encoding="utf-8")
        updated = original

        if oss_ok:
            try:
                oss_html = build_oss_column(merged_items, merged_total, open_items)
                updated = replace_block(
                    updated, "<!-- OSS_START -->", "<!-- OSS_END -->", oss_html
                )
            except ValueError as exc:
                print(f"Warning: {exc}", file=sys.stderr)

        try:
            writing_html = build_writing_column()
            updated = replace_block(
                updated, "<!-- WRITING_START -->", "<!-- WRITING_END -->", writing_html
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
