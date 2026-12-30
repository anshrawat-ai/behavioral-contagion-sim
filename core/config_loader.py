"""Offline JSON scenario configuration loader and validator."""

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class CustomScenarioConfig:
    """Validated custom crisis scenario loaded from a local JSON file."""

    key: str
    name: str
    description: str
    shock_intensity: float
    trust_decay: float
    rumor_spread_rate: float


def validate_scenario_dict(raw: dict[str, object]) -> CustomScenarioConfig:
    """Validate required fields and numeric bounds for a scenario dictionary."""
    required = {
        "key",
        "name",
        "description",
        "shock_intensity",
        "trust_decay",
        "rumor_spread_rate",
    }
    missing = required - raw.keys()
    if missing:
        raise ValueError(f"Missing required scenario fields: {sorted(missing)}")

    def _check_prob(field_name: str) -> float:
        value = raw[field_name]
        if not isinstance(value, (int, float)):
            raise TypeError(f"{field_name} must be numeric, got {type(value).__name__}")
        fval = float(value)
        if not 0.0 <= fval <= 1.0:
            raise ValueError(f"{field_name} must be between 0.0 and 1.0, got {fval}")
        return fval

    return CustomScenarioConfig(
        key=str(raw["key"]).strip(),
        name=str(raw["name"]).strip(),
        description=str(raw["description"]).strip(),
        shock_intensity=_check_prob("shock_intensity"),
        trust_decay=_check_prob("trust_decay"),
        rumor_spread_rate=_check_prob("rumor_spread_rate"),
    )


def load_scenario_json(path: Path) -> CustomScenarioConfig:
    """Read and validate a local JSON scenario file."""
    if not path.exists():
        raise FileNotFoundError(f"Scenario config not found: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise TypeError("Scenario JSON root must be an object.")
    return validate_scenario_dict(data)
def discover_scenarios(scenarios_dir: Path = Path("data/scenarios")) -> dict[str, CustomScenarioConfig]:
    """Scan a local directory for *.json scenario files and return a validated map."""
    if not scenarios_dir.exists():
        return {}
    discovered: dict[str, CustomScenarioConfig] = {}
    for json_path in sorted(scenarios_dir.glob("*.json")):
        cfg = load_scenario_json(json_path)
        discovered[cfg.key] = cfg
    return discovered


def list_scenario_summaries(
    scenarios_dir: Path = Path("data/scenarios"),
) -> list[dict[str, str | float]]:
    """Return a sorted list of summary dictionaries for discovered JSON scenarios."""
    discovered = discover_scenarios(scenarios_dir)
    return [
        {
            "key": cfg.key,
            "name": cfg.name,
            "shock_intensity": cfg.shock_intensity,
            "trust_decay": cfg.trust_decay,
            "rumor_spread_rate": cfg.rumor_spread_rate,
        }
        for cfg in sorted(discovered.values(), key=lambda c: c.key)
    ]

def load_scenario_by_key(
    key: str,
    scenarios_dir: Path = Path("data/scenarios"),
) -> CustomScenarioConfig:
    """Look up a single discovered custom JSON scenario by its key."""
    discovered = discover_scenarios(scenarios_dir)
    if key not in discovered:
        available = ", ".join(sorted(discovered.keys())) or "none"
        raise KeyError(
            f"Custom scenario '{key}' not found. Available: {available}"
        )
    return discovered[key]