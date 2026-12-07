#!/usr/bin/env python3
"""Fetch live GitHub API stats and render Light & Dark telemetry SVGs.

Zero external dependencies (Python stdlib only). Uses GITHUB_TOKEN from
the environment in GitHub Actions, or falls back to `gh auth token` locally.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

USER = os.environ.get("GITHUB_USER", "mammadow")
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(first: 100, privacy: PUBLIC, isFork: false, ownerAffiliations: [OWNER]) {
      totalCount
      nodes {
        name
        isArchived
        stargazerCount
        releases { totalCount }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name }
          }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalRepositoryContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""

THEMES = {
    "dark": {
        "bg": "#0D1117",
        "surface": "#141A24",
        "border": "#252E3D",
        "rule": "#212836",
        "ink": "#F0F6FC",
        "ink_2": "#B6C0CE",
        "muted": "#7D8796",
        "accent": "#D96230",
        "accent_mid": "#B54A1D",
        "accent_low": "#5C2A17",
        "bar_empty": "#1B2330",
        "lang_palette": ["#D96230", "#34B38A", "#6899C8", "#D4A359", "#8E7CC3", "#5A6577"],
    },
    "light": {
        "bg": "#F7F5EF",
        "surface": "#FCFBF7",
        "border": "#D9D4C5",
        "rule": "#DED9CA",
        "ink": "#0C0E12",
        "ink_2": "#3A3E48",
        "muted": "#6B6F78",
        "accent": "#B54A1D",
        "accent_mid": "#CE683D",
        "accent_low": "#E3B6A2",
        "bar_empty": "#E7E2D4",
        "lang_palette": ["#B54A1D", "#0A5A46", "#2B5B84", "#B37A22", "#67519E", "#8B8E94"],
    },
}


def get_token() -> str:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        return token.strip()
    return subprocess.check_output(["gh", "auth", "token"], text=True).strip()


def fetch_github_data(token: str) -> dict:
    payload = json.dumps({"query": QUERY, "variables": {"login": USER}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "mammadow-profile-telemetry",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    return data["data"]["user"]


def compute_metrics(user: dict) -> dict:
    repos = user["repositories"]["nodes"]
    public_count = user["repositories"]["totalCount"]
    active_count = sum(1 for r in repos if not r["isArchived"])
    total_releases = sum(r["releases"]["totalCount"] for r in repos)

    lang_bytes: dict[str, int] = {}
    for r in repos:
        for edge in r["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_bytes[name] = lang_bytes.get(name, 0) + edge["size"]

    total_bytes = sum(lang_bytes.values()) or 1
    ranked = sorted(lang_bytes.items(), key=lambda kv: -kv[1])
    top5 = ranked[:5]
    other_bytes = sum(v for _, v in ranked[5:])
    lang_slices = [(name, val / total_bytes * 100.0) for name, val in top5]
    if other_bytes > 0:
        lang_slices.append(("Other", other_bytes / total_bytes * 100.0))

    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    weeks = cal["weeks"]
    weekly_totals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    active_days = sum(
        1 for w in weeks for d in w["contributionDays"] if d["contributionCount"] > 0
    )

    return {
        "updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
        "public_repos": public_count,
        "active_repos": active_count,
        "releases": total_releases,
        "langs": lang_slices,
        "total_contributions": cal["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "active_days": active_days,
        "weekly": weekly_totals[-52:],
    }


def render_telemetry(mode: str, m: dict) -> str:
    t = THEMES[mode]
    palette = t["lang_palette"]

    # Segmented Language Bar (width = 396 at x=24, y=72)
    bar_x = 24.0
    bar_w = 396.0
    bar_h = 11.0
    bar_segments = []
    cur_x = bar_x
    for i, (name, pct) in enumerate(m["langs"]):
        seg_w = max(3.0, bar_w * (pct / 100.0))
        if i == len(m["langs"]) - 1:
            seg_w = max(2.0, (bar_x + bar_w) - cur_x)
        color = palette[i % len(palette)]
        bar_segments.append(
            f'<rect x="{cur_x:.2f}" y="72" width="{max(0.0, seg_w - 1.5):.2f}" height="{bar_h:.0f}" fill="{color}" />'
        )
        cur_x += seg_w

    # 2-column Language Legend (3 rows x 2 cols)
    legend_items = []
    for i, (name, pct) in enumerate(m["langs"][:6]):
        col = i % 2
        row = i // 2
        lx = 24 + col * 204
        ly = 104 + row * 21
        color = palette[i % len(palette)]
        legend_items.append(
            f'<circle cx="{lx + 4}" cy="{ly - 3.5}" r="3.8" fill="{color}" />'
            f'<text x="{lx + 15}" y="{ly}" class="mono" font-size="10.5" font-weight="600" fill="{t["ink"]}">{name}</text>'
            f'<text x="{lx + 188}" y="{ly}" text-anchor="end" class="mono" font-size="10.5" fill="{t["muted"]}">{pct:.1f}%</text>'
        )

    # 52-Week Contribution Sparkline Bars (x=462..854, width=392, y=68..134)
    weekly = m["weekly"]
    max_w = max(weekly) if weekly and max(weekly) > 0 else 1
    n_weeks = len(weekly) or 1
    chart_x = 462.0
    chart_w = 392.0
    chart_bottom = 132.0
    chart_max_h = 58.0
    slot = chart_w / n_weeks
    bw = max(2.8, slot - 2.0)

    bars_svg = []
    for idx, val in enumerate(weekly):
        bx = chart_x + idx * slot
        if val <= 0:
            bh = 3.0
            fill = t["bar_empty"]
        else:
            ratio = val / max_w
            bh = max(5.0, (ratio ** 0.72) * chart_max_h)
            if ratio >= 0.45:
                fill = t["accent"]
            elif ratio >= 0.16:
                fill = t["accent_mid"]
            else:
                fill = t["accent_low"]
        by = chart_bottom - bh
        bars_svg.append(
            f'<rect x="{bx:.2f}" y="{by:.2f}" width="{bw:.2f}" height="{bh:.2f}" rx="1.2" fill="{fill}" />'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 198" width="880" height="198" role="img" aria-label="Live GitHub Telemetry — {m['total_contributions']} contributions in the past year">
  <defs>
    <clipPath id="langBarClip-{mode}">
      <rect x="24" y="72" width="396" height="11" rx="5.5" />
    </clipPath>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; }}
    </style>
  </defs>

  <!-- Outer Card -->
  <rect x="0.75" y="0.75" width="878.5" height="196.5" rx="9" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.2" />
  <rect x="18" y="0.75" width="64" height="2" rx="1" fill="{t['accent']}" />

  <!-- Top Header Strip -->
  <text x="24" y="27" class="mono" font-size="9.6" font-weight="700" fill="{t['accent']}" letter-spacing="1.2">LIVE GITHUB TELEMETRY</text>
  <text x="856" y="27" text-anchor="end" class="mono" font-size="9.4" fill="{t['muted']}" letter-spacing="0.8">AUTO-SYNCED VIA ACTIONS &#183; {m['updated']}</text>
  <line x1="24" y1="39" x2="856" y2="39" stroke="{t['rule']}" stroke-width="1" />

  <!-- Center Vertical Divider -->
  <line x1="440" y1="48" x2="440" y2="182" stroke="{t['rule']}" stroke-width="1" />

  <!-- LEFT: Language Footprint -->
  <text x="24" y="60" class="sans" font-size="12" font-weight="700" fill="{t['ink']}">Language Footprint</text>
  <text x="420" y="60" text-anchor="end" class="mono" font-size="9.5" fill="{t['muted']}">PUBLIC OWNED REPOS</text>

  <rect x="24" y="72" width="396" height="11" rx="5.5" fill="{t['bar_empty']}" />
  <g clip-path="url(#langBarClip-{mode})">
    {"".join(bar_segments)}
  </g>

  {"".join(legend_items)}

  <line x1="24" y1="158" x2="420" y2="158" stroke="{t['rule']}" stroke-width="1" />
  <text x="24" y="177" class="mono" font-size="10" fill="{t['muted']}"><tspan fill="{t['ink']}" font-weight="700">{m['active_repos']}</tspan> active repos ({m['public_repos']} public) &#160;&#183;&#160; <tspan fill="{t['ink']}" font-weight="700">{m['releases']}</tspan> tagged releases</text>

  <!-- RIGHT: 52-Week Activity Waveform -->
  <text x="462" y="60" class="sans" font-size="12" font-weight="700" fill="{t['ink']}">52-Week Contribution Activity</text>
  <text x="854" y="60" text-anchor="end" class="mono" font-size="10" font-weight="700" fill="{t['accent']}">{m['total_contributions']:,} TOTAL</text>

  <!-- Subtle Chart Baseline & Midline -->
  <line x1="462" y1="103" x2="854" y2="103" stroke="{t['rule']}" stroke-width="1" stroke-dasharray="3 4" />
  <line x1="462" y1="132.5" x2="854" y2="132.5" stroke="{t['border']}" stroke-width="1" />
  {"".join(bars_svg)}
  <text x="462" y="146" class="mono" font-size="8.6" fill="{t['muted']}" letter-spacing="0.8">52W AGO</text>
  <text x="658" y="146" text-anchor="middle" class="mono" font-size="8.6" fill="{t['muted']}" letter-spacing="0.8">WEEKLY CADENCE</text>
  <text x="854" y="146" text-anchor="end" class="mono" font-size="8.6" fill="{t['muted']}" letter-spacing="0.8">NOW</text>

  <line x1="462" y1="158" x2="854" y2="158" stroke="{t['rule']}" stroke-width="1" />
  <text x="462" y="177" class="mono" font-size="10" fill="{t['muted']}"><tspan fill="{t['ink']}" font-weight="700">{m['commits']:,}</tspan> commits &#160;&#183;&#160; <tspan fill="{t['ink']}" font-weight="700">{m['prs']}</tspan> PRs &#160;&#183;&#160; <tspan fill="{t['ink']}" font-weight="700">{m['active_days']}</tspan> active days</text>
</svg>
'''


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    token = get_token()
    user = fetch_github_data(token)
    metrics = compute_metrics(user)

    for mode in ("dark", "light"):
        svg = render_telemetry(mode, metrics)
        ET.fromstring(svg.encode("utf-8"))
        (ASSETS / f"telemetry-{mode}.svg").write_text(svg, encoding="utf-8")

    print(
        f"Updated telemetry SVGs ({metrics['total_contributions']} contributions, "
        f"{metrics['public_repos']} public repos, {metrics['releases']} releases)."
    )


if __name__ == "__main__":
    main()
