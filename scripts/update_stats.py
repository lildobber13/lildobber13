#!/usr/bin/env python3
"""
Fetch live GitHub profile metrics for lildobber13 using the GitHub REST API
(stdlib only, zero third-party packages) and regenerate the winter telemetry SVGs.
"""

from __future__ import annotations

import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from generate_assets import ASSETS_DIR, CONFIG_PATH, build_stats_card

LANG_COLORS = {
    "TypeScript": "#38bdf8",
    "Python": "#34d399",
    "JavaScript": "#fbbf24",
    "HTML": "#f472b6",
    "CSS": "#818cf8",
    "Shell": "#2dd4bf",
    "C#": "#a78bfa",
    "C++": "#fb7185",
    "Rust": "#fb923c",
    "Go": "#22d3ee",
}
FALLBACK_COLORS = ["#38bdf8", "#34d399", "#818cf8", "#fbbf24"]


def gh_get(url: str, token: str | None) -> Any:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "lildobber13-winter-profile",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_stats(username: str, token: str | None) -> dict[str, Any]:
    user = gh_get(f"https://api.github.com/users/{username}", token)
    repos = gh_get(
        f"https://api.github.com/users/{username}/repos?per_page=100&type=owner&sort=updated",
        token,
    )

    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos if not r.get("fork"))
    lang_totals: dict[str, int] = {}

    for repo in repos:
        if repo.get("fork"):
            continue
        langs_url = repo.get("languages_url")
        if not langs_url:
            continue
        try:
            lang_map = gh_get(langs_url, token)
            for lang_name, byte_count in lang_map.items():
                lang_totals[lang_name] = lang_totals.get(lang_name, 0) + int(byte_count)
        except Exception:
            primary = repo.get("language")
            if primary:
                lang_totals[primary] = lang_totals.get(primary, 0) + 1

    total_bytes = sum(lang_totals.values()) or 1
    top_langs = sorted(lang_totals.items(), key=lambda kv: kv[1], reverse=True)[:4]
    languages = []
    for idx, (name, count) in enumerate(top_langs):
        pct = round((count / total_bytes) * 100)
        languages.append(
            {
                "name": name,
                "pct": max(1, pct),
                "color": LANG_COLORS.get(name, FALLBACK_COLORS[idx % len(FALLBACK_COLORS)]),
            }
        )

    now_str = datetime.now(timezone.utc).strftime("Updated %b %d, %Y")
    return {
        "public_repos": int(user.get("public_repos", len(repos))),
        "total_stars": total_stars,
        "followers": int(user.get("followers", 0)),
        "languages": languages,
        "updated_label": now_str,
    }


def main() -> None:
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    username = os.environ.get("GITHUB_USERNAME") or config["profile"]["handle"]
    token = os.environ.get("GITHUB_TOKEN")

    stats = fetch_stats(username, token)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        svg = build_stats_card(stats, theme)
        (ASSETS_DIR / f"stats-{theme}.svg").write_text(svg.strip() + "\n", encoding="utf-8")

    print(f"Updated winter stats SVGs for @{username}: {stats}")


if __name__ == "__main__":
    main()
