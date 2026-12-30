from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

from data.osint_live import fetch_rss_signals, refresh_live_cache, score_severity

SAMPLE_RSS = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Test Advisory Feed</title>
    <item>
      <title>Critical outage reported in regional telecom network</title>
      <description>Major service disruption affecting enterprise users.</description>
      <link>https://example.com/advisory-1</link>
      <pubDate>Wed, 30 Dec 2026 12:00:00 GMT</pubDate>
    </item>
    <item>
      <title>Routine weekly maintenance update</title>
      <description>No disruption expected.</description>
      <link>https://example.com/advisory-2</link>
      <pubDate>Wed, 30 Dec 2026 10:00:00 GMT</pubDate>
    </item>
  </channel>
</rss>
"""


def _mock_response(data: bytes) -> MagicMock:
    resp = MagicMock()
    resp.read.return_value = data
    resp.__enter__.return_value = resp
    return resp


def test_score_severity_keyword_and_default() -> None:
    assert score_severity("Critical outage detected") == 0.95
    assert score_severity("Grid blackout warning") == 0.90
    assert score_severity("Normal daily update") == 0.35


@patch("data.osint_live.urllib.request.urlopen")
def test_fetch_rss_signals_parses_items(mock_urlopen: MagicMock) -> None:
    mock_urlopen.return_value = _mock_response(SAMPLE_RSS)
    signals = fetch_rss_signals(["https://example.com/rss.xml"], topic="cyber_outage")

    assert len(signals) == 2
    assert signals[0]["topic"] == "cyber_outage"
    assert signals[0]["severity"] == 0.95
    assert signals[0]["url"] == "https://example.com/advisory-1"
    assert signals[1]["severity"] == 0.35


@patch("data.osint_live.urllib.request.urlopen", side_effect=OSError("network down"))
def test_fetch_rss_signals_handles_network_error(mock_urlopen: MagicMock) -> None:
    signals = fetch_rss_signals(["https://example.com/down.xml"], topic="cyber_outage")
    assert signals == []


@patch("data.osint_live.urllib.request.urlopen")
def test_refresh_live_cache_writes_json(mock_urlopen: MagicMock, tmp_path: Path) -> None:
    mock_urlopen.return_value = _mock_response(SAMPLE_RSS)
    cache_file = tmp_path / "osint_live.json"

    signals = refresh_live_cache("cyber_outage", cache_path=cache_file)

    assert len(signals) == 2
    assert cache_file.exists()
    assert "Critical outage" in cache_file.read_text(encoding="utf-8")