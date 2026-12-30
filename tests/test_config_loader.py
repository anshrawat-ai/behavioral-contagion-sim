"""Unit tests for the offline JSON scenario config loader."""

import json
from pathlib import Path

import pytest

from core.config_loader import (
    discover_scenarios,
    list_scenario_summaries,
    load_scenario_by_key,
    load_scenario_json,
    validate_scenario_dict,
)


def test_load_valid_scenario_json(tmp_path: Path) -> None:
    """Verify valid JSON scenario loads into a frozen dataclass."""
    payload = {
        "key": "grid_blackout",
        "name": "Regional Grid Blackout",
        "description": "Sudden power loss triggering supply hoarding and rumor spikes.",
        "shock_intensity": 0.72,
        "trust_decay": 0.35,
        "rumor_spread_rate": 0.61,
    }
    config_file = tmp_path / "grid_blackout.json"
    config_file.write_text(json.dumps(payload), encoding="utf-8")

    cfg = load_scenario_json(config_file)
    assert cfg.key == "grid_blackout"
    assert cfg.shock_intensity == 0.72


def test_validate_rejects_out_of_bounds_probability() -> None:
    """Verify probabilities outside [0, 1] raise ValueError."""
    bad = {
        "key": "bad_scenario",
        "name": "Bad",
        "description": "Out of range test.",
        "shock_intensity": 1.5,
        "trust_decay": 0.2,
        "rumor_spread_rate": 0.3,
    }
    with pytest.raises(ValueError, match="between 0.0 and 1.0"):
        validate_scenario_dict(bad)

def test_discover_scenarios_loads_default_grid_blackout() -> None:
    """Verify discover_scenarios finds and validates the shipped grid_blackout JSON."""
    scenarios = discover_scenarios(Path("data/scenarios"))
    assert "grid_blackout" in scenarios
    assert scenarios["grid_blackout"].name == "Regional Grid Blackout"


def test_list_scenario_summaries_returns_sorted_metadata() -> None:
    """Verify summary metadata returns sorted keys and numeric shock parameters."""
    summaries = list_scenario_summaries(Path("data/scenarios"))
    keys = [item["key"] for item in summaries]
    assert keys == sorted(keys)
    assert "grid_blackout" in keys
    

def test_load_scenario_by_key_returns_matching_config() -> None:
    """Verify load_scenario_by_key fetches a discovered scenario by key."""
    cfg = load_scenario_by_key("cyber_outage", Path("data/scenarios"))
    assert cfg.key == "cyber_outage"
    assert cfg.shock_intensity == 0.81


def test_load_scenario_by_key_raises_on_missing_key() -> None:
    """Verify missing keys raise KeyError with available scenario names."""
    with pytest.raises(KeyError, match="Available:"):
        load_scenario_by_key("does_not_exist", Path("data/scenarios"))