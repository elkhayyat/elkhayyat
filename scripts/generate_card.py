#!/usr/bin/env python3
"""Render the neofetch-style profile card into a dark and a light SVG.

    python3 scripts/generate_card.py

Layout comes from ``assets/profile.json``, the left panel from the text file it
points at, and the numbers from the GitHub GraphQL API (``GITHUB_TOKEN``).  When
the API is unreachable the last successful numbers are reused from
``assets/stats.json``, so the card always renders.
"""

import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROFILE = ROOT / "assets" / "profile.json"
STATS_CACHE = ROOT / "assets" / "stats.json"
GRAPHQL = "https://api.github.com/graphql"

# Type metrics. A monospace glyph is ~0.6em wide; CELL is deliberately a touch
# wider so the info column never collides with the art in fonts we don't pick.
FONT_SIZE = 13.0
CELL = FONT_SIZE * 0.62
LINE_HEIGHT = FONT_SIZE * 1.32
# The art runs a little larger, and set solid so block glyphs and figlet
# strokes join up vertically instead of breaking into stripes.
ART_FONT_SIZE = 15.0
ART_CELL = ART_FONT_SIZE * 0.62
ART_LINE_HEIGHT = ART_FONT_SIZE * 1.06
PAD_X = 26.0
CHROME_H = 34.0
VALUE_COLUMN = 26  # character column where every value starts

FONT_STACK = (
    "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,"
    "'Liberation Mono','DejaVu Sans Mono',monospace"
)

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "chrome": "#161b22",
        "border": "#30363d",
        "art": "#58a6ff",
        "label": "#f778ba",
        "value": "#c9d1d9",
        "dots": "#3d444d",
        "section": "#e3b341",
        "muted": "#6e7681",
        "dots_row": ["#ff5f57", "#febc2e", "#28c840"],
    },
    "light": {
        "bg": "#ffffff",
        "chrome": "#f6f8fa",
        "border": "#d0d7de",
        "art": "#0969da",
        "label": "#bf3989",
        "value": "#1f2328",
        "dots": "#d8dee4",
        "section": "#9a6700",
        "muted": "#6e7781",
        "dots_row": ["#ff5f57", "#febc2e", "#28c840"],
    },
}


# --------------------------------------------------------------------------- #
# GitHub stats
# --------------------------------------------------------------------------- #

def graphql(token, query, variables):
    body = json.dumps({"query": query, "variables": variables}).encode()
    req = urllib.request.Request(
        GRAPHQL,
        data=body,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "profile-card-generator",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if "errors" in payload:
        raise RuntimeError(payload["errors"])
    return payload["data"]


PROFILE_QUERY = """
query($login: String!, $after: String) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    repositoriesContributedTo(
      first: 1
      includeUserRepositories: false
      contributionTypes: [COMMIT, PULL_REQUEST, REPOSITORY, PULL_REQUEST_REVIEW]
    ) { totalCount }
    repositories(first: 100, after: $after, ownerAffiliations: OWNER, isFork: false) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        stargazerCount
        languages(first: 10, orderBy: { field: SIZE, direction: DESC }) {
          edges { size node { name } }
        }
      }
    }
  }
}
"""

COMMITS_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      restrictedContributionsCount
    }
  }
}
"""


def fetch_stats(login, token):
    stars = 0
    languages = {}
    repos = 0
    after = None
    user = None
    while True:
        user = graphql(token, PROFILE_QUERY, {"login": login, "after": after})["user"]
        block = user["repositories"]
        repos = block["totalCount"]
        for node in block["nodes"]:
            stars += node["stargazerCount"]
            for edge in node["languages"]["edges"]:
                languages[edge["node"]["name"]] = languages.get(edge["node"]["name"], 0) + edge["size"]
        if not block["pageInfo"]["hasNextPage"]:
            break
        after = block["pageInfo"]["endCursor"]

    created = datetime.fromisoformat(user["createdAt"].replace("Z", "+00:00"))
    now = datetime.now(timezone.utc)

    commits = 0
    year = created.year
    while year <= now.year:
        start = max(created, datetime(year, 1, 1, tzinfo=timezone.utc))
        end = min(now, datetime(year, 12, 31, 23, 59, 59, tzinfo=timezone.utc))
        window = graphql(
            token,
            COMMITS_QUERY,
            {"login": login, "from": start.isoformat(), "to": end.isoformat()},
        )["user"]["contributionsCollection"]
        commits += window["totalCommitContributions"] + window["restrictedContributionsCount"]
        year += 1

    top = sorted(languages.items(), key=lambda kv: kv[1], reverse=True)[:5]
    return {
        "repos": repos,
        "stars": stars,
        "commits": commits,
        "followers": user["followers"]["totalCount"],
        "prs": user["pullRequests"]["totalCount"],
        "issues": user["issues"]["totalCount"],
        "contributed": user["repositoriesContributedTo"]["totalCount"],
        "top_languages": ", ".join(name for name, _ in top) or "—",
        "created_at": user["createdAt"],
        "generated_at": now.strftime("%Y-%m-%d"),
    }


def humanize_age(created_at, now):
    if not created_at:
        return "—"
    created = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    months = (now.year - created.year) * 12 + (now.month - created.month)
    if now.day < created.day:
        months -= 1
    years, months = divmod(max(months, 0), 12)
    parts = []
    if years:
        parts.append(f"{years} year{'s' if years != 1 else ''}")
    if months or not years:
        parts.append(f"{months} month{'s' if months != 1 else ''}")
    return ", ".join(parts)


def load_stats(login):
    cached = {}
    if STATS_CACHE.exists():
        cached = json.loads(STATS_CACHE.read_text())

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        try:
            fresh = fetch_stats(login, token)
            STATS_CACHE.write_text(json.dumps(fresh, indent=2) + "\n")
            return fresh
        except (urllib.error.URLError, urllib.error.HTTPError, RuntimeError, KeyError, TypeError) as exc:
            print(f"warning: live stats unavailable ({exc}); using cached values", file=sys.stderr)
    else:
        print("warning: no GITHUB_TOKEN; using cached values", file=sys.stderr)

    blanks = {
        "repos": "—", "stars": "—", "commits": "—", "followers": "—",
        "prs": "—", "issues": "—", "contributed": "—", "top_languages": "—",
        "created_at": None,
    }
    blanks.update({k: v for k, v in cached.items() if v not in (None, "")})
    blanks["generated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return blanks


# --------------------------------------------------------------------------- #
# Card layout
# --------------------------------------------------------------------------- #

def build_rows(profile, stats):
    """Return the info column as rows of (text, color-key) segments."""
    now = datetime.now(timezone.utc)
    context = dict(stats)
    context["github_age"] = humanize_age(stats.get("created_at"), now)

    header = f"{profile['user']}@{profile['host']}"
    rows = [
        [(header, "label")],
        [("-" * len(header), "dots")],
    ]

    for field in profile["fields"]:
        if "section" in field:
            title = f"- {field['section']} "
            rows.append([("", "value")])
            rows.append([(title, "section")])
            continue
        label = field["label"]
        value = field["value"].format(**context)
        lead = f"{label}: "
        dots = "." * max(1, VALUE_COLUMN - len(lead) - 1)
        rows.append([(lead, "label"), (dots, "dots"), (f" {value}", "value")])

    rows.append([("", "value")])
    rows.append([(f"Refreshed {stats['generated_at']} · generated from live GitHub data", "muted")])
    return rows


def pad_sections(rows, width):
    """Stretch each '- Section -' header out to the full column width."""
    out = []
    for row in rows:
        if len(row) == 1 and row[0][1] == "section":
            text = row[0][0]
            out.append([(text, "section"), ("-" * max(1, width - len(text)), "dots")])
        else:
            out.append(row)
    return out


def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def render(profile, art_lines, rows, theme_name):
    theme = THEMES[theme_name]
    art_cols = profile["art_columns"]
    info_width = max(sum(len(t) for t, _ in row) for row in rows)
    rows = pad_sections(rows, info_width)

    art_span = (art_cols + 2) * ART_CELL
    width = round(PAD_X * 2 + art_span + info_width * CELL)
    body_height = max(len(rows) * LINE_HEIGHT, len(art_lines) * ART_LINE_HEIGHT)
    height = round(CHROME_H + PAD_X + body_height + PAD_X * 0.6)

    art_x = PAD_X
    info_x = PAD_X + art_span
    baseline = CHROME_H + PAD_X + FONT_SIZE

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="{esc(profile["user"])}@{esc(profile["host"])} profile card">',
        "<style>",
        f"  text{{font-family:{FONT_STACK};font-size:{FONT_SIZE}px;"
        "white-space:pre;dominant-baseline:middle}",
        f"  .art{{font-size:{ART_FONT_SIZE}px}}",
    ]
    for key in ("art", "label", "value", "dots", "section", "muted"):
        out.append(f"  .{key}{{fill:{theme[key]}}}")
    out.append("</style>")

    out.append(
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" '
        f'fill="{theme["bg"]}" stroke="{theme["border"]}"/>'
    )
    out.append(
        f'<path d="M0.5 10.5a10 10 0 0 1 10-10h{width - 21}a10 10 0 0 1 10 10'
        f'V{CHROME_H}H0.5Z" fill="{theme["chrome"]}" stroke="{theme["border"]}"/>'
    )
    for i, colour in enumerate(theme["dots_row"]):
        out.append(f'<circle cx="{20 + i * 18}" cy="{CHROME_H / 2}" r="5" fill="{colour}"/>')
    out.append(
        f'<text class="muted" x="{width / 2}" y="{CHROME_H / 2}" text-anchor="middle">'
        f"{esc(profile['title'])}</text>"
    )

    art_top = baseline + max(0.0, (len(rows) * LINE_HEIGHT - len(art_lines) * ART_LINE_HEIGHT) / 2)
    for i, line in enumerate(art_lines):
        if not line.strip():
            continue
        y = art_top + i * ART_LINE_HEIGHT
        out.append(f'<text class="art" x="{art_x}" y="{y:.1f}">{esc(line)}</text>')

    for i, row in enumerate(rows):
        segments = [(t, c) for t, c in row if t]
        if not segments:
            continue
        y = baseline + i * LINE_HEIGHT
        spans = "".join(f'<tspan class="{c}">{esc(t)}</tspan>' for t, c in segments)
        out.append(f'<text x="{info_x:.1f}" y="{y:.1f}">{spans}</text>')

    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    profile = json.loads(PROFILE.read_text())
    art_lines = (ROOT / profile["art"]).read_text().rstrip("\n").split("\n")

    too_wide = [l for l in art_lines if len(l) > profile["art_columns"]]
    if too_wide:
        sys.exit(
            f"ascii art is wider than art_columns={profile['art_columns']}: "
            f"{max(len(l) for l in too_wide)} chars"
        )

    stats = load_stats(profile["login"])
    rows = build_rows(profile, stats)

    for theme in THEMES:
        target = ROOT / "assets" / f"card-{theme}.svg"
        target.write_text(render(profile, art_lines, rows, theme))
        print(f"wrote {target.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
