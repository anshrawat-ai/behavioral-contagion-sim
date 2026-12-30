from __future__ import annotations

import json
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_FEEDS: dict[str, list[str]] = {
    "cyber_outage": [
        "https://www.cisa.gov/cybersecurity-advisories/all.xml",
    ],
    "supply_chain_freeze": [
        "https://feeds.bbci.co.uk/news/business/rss.xml",
    ],
    "grid_blackout": [
        "https://feeds.bbci.co.uk/news/world/rss.xml",
    ],
}

SEVERITY_KEYWORDS: dict[str, float] = {
    "critical": 0.95,
    "outage": 0.85,
    "attack": 0.85,
    "blackout": 0.90,
    "shortage": 0.75,
    "freeze": 0.75,
    "warning": 0.65,
    "advisory": 0.55,
}


def score_severity(text: str) -> float:
    """Return a normalized 0.0-1.0 severity score from headline/description text."""
    lowered = text.lower()
    hits = [score for kw, score in SEVERITY_KEYWORDS.items() if kw in lowered]
    return max(hits) if hits else 0.35


def fetch_rss_signals(
    feed_urls: list[str],
    topic: str,
    timeout: int = 8,
    max_items: int = 10,
) -> list[dict[str, Any]]:
    """Fetch live RSS feeds and normalize items into raw OSINT signal dicts."""
    signals: list[dict[str, Any]] = []
    req_headers = {"User-Agent": "behavioral-contagion-sim/1.0"}

    for url in feed_urls:
        try:
            req = urllib.request.Request(url, headers=req_headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                xml_bytes = resp.read()
        except Exception:
            continue

        try:
            root = ET.fromstring(xml_bytes)
        except ET.ParseError:
            continue

        items = root.findall(".//item")[:max_items]
        if not items:
            continue

        for item in items:
            title = (item.findtext("title") or "").strip()
            desc = (item.findtext("description") or "").strip()
            link = (item.findtext("link") or url).strip()
            pub_date = (item.findtext("pubDate") or "").strip()

            signals.append(
                {
                    "source": url,
                    "url": link,
                    "topic": topic,
                    "headline": title[:160],
                    "severity": score_severity(f"{title} {desc}"),
                    "published_at": pub_date or datetime.now(timezone.utc).isoformat(),
                    "fetched_at": datetime.now(timezone.utc).isoformat(),
                }
            )
    return signals


def refresh_live_cache(
    scenario: str,
    cache_path: Path = Path("data/cache/osint_live.json"),
) -> list[dict[str, Any]]:
    """Fetch live feeds for a scenario and persist them to local cache."""
    feeds = DEFAULT_FEEDS.get(scenario, [])
    signals = fetch_rss_signals(feeds, topic=scenario)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(signals, indent=2), encoding="utf-8")
    return signals