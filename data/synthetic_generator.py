"""Procedural generator for synthetic agent personas and behavioral priors."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np


@dataclass(frozen=True)
class SyntheticPersona:
    """Represents a simulated agent with normalized psychological traits."""

    agent_id: str
    archetype: str
    risk_tolerance: float      # [0.0, 1.0] willingness to take high-variance actions
    cooperation_bias: float    # [0.0, 1.0] baseline inclination toward collective action
    stress_level: float        # [0.0, 1.0] current acute stress state
    trust_score: float         # [0.0, 1.0] confidence in peer signals

    def to_dict(self) -> dict[str, str | float]:
        """Serialize persona attributes into a standard dictionary."""
        return asdict(self)


@dataclass(frozen=True)
class CrisisScenario:
    """Defines an external systemic shock injected into the simulation."""

    scenario_id: str
    name: str
    description: str
    stress_shock: float        # [0.0, 1.0] acute stress spike applied to affected nodes
    trust_decay: float         # [0.0, 1.0] fractional erosion of peer trust per tick
    resource_scarcity: float   # [0.0, 1.0] payoff penalty on cooperative actions
    initial_infected_ratio: float  # [0.0, 1.0] share of seed nodes hit at tick 0

    def to_dict(self) -> dict[str, str | float]:
        """Serialize scenario parameters into a standard dictionary."""
        return asdict(self)


ARCHETYPES: tuple[str, ...] = (
    "Altruist",
    "Pragmatist",
    "Risk-Seeker",
    "Skeptic",
    "Conformist",
)

DEFAULT_SCENARIOS: dict[str, CrisisScenario] = {
    "resource_scarcity": CrisisScenario(
        scenario_id="SCEN_001",
        name="Resource Scarcity",
        description="Sudden supply bottleneck increasing defection incentives.",
        stress_shock=0.35,
        trust_decay=0.10,
        resource_scarcity=0.65,
        initial_infected_ratio=0.15,
    ),
    "rumor_contagion": CrisisScenario(
        scenario_id="SCEN_002",
        name="Rumor Contagion",
        description="High-velocity misinformation cascade amplifying panic across hubs.",
        stress_shock=0.45,
        trust_decay=0.30,
        resource_scarcity=0.20,
        initial_infected_ratio=0.10,
    ),
    "trust_collapse": CrisisScenario(
        scenario_id="SCEN_003",
        name="Trust Collapse",
        description="Institutional credibility failure triggering rapid peer isolation.",
        stress_shock=0.25,
        trust_decay=0.50,
        resource_scarcity=0.30,
        initial_infected_ratio=0.20,
    ),
}


def generate_personas(count: int = 50, seed: int = 42) -> list[SyntheticPersona]:
    """Generate a reproducible list of synthetic agent personas."""
    if count < 2:
        raise ValueError("Simulation requires at least 2 synthetic personas.")

    rng = np.random.default_rng(seed)
    personas: list[SyntheticPersona] = []

    for idx in range(count):
        archetype = str(rng.choice(ARCHETYPES))
        personas.append(
            SyntheticPersona(
                agent_id=f"AGENT_{idx:03d}",
                archetype=archetype,
                risk_tolerance=round(float(rng.beta(2.0, 2.0)), 4),
                cooperation_bias=round(float(rng.beta(2.5, 2.0)), 4),
                stress_level=round(float(rng.beta(1.5, 4.0)), 4),
                trust_score=round(float(rng.beta(2.2, 2.2)), 4),
            )
        )

    return personas


def get_scenario(scenario_key: str) -> CrisisScenario:
    """Retrieve a predefined crisis scenario by its normalized key."""
    key = scenario_key.strip().lower()
    if key not in DEFAULT_SCENARIOS:
        available = ", ".join(sorted(DEFAULT_SCENARIOS.keys()))
        raise KeyError(f"Unknown scenario '{scenario_key}'. Available: {available}")
    return DEFAULT_SCENARIOS[key]
def load_scenario_from_json(file_path: str | Path) -> CrisisScenario:
    """Load and validate a CrisisScenario from a local JSON file."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Scenario file not found: {path}")

    raw = json.loads(path.read_text(encoding="utf-8"))
    block = raw.get("scenario", raw)

    return CrisisScenario(
        scenario_id=str(block["scenario_id"]),
        name=str(block["name"]),
        description=str(block.get("description", "Custom local JSON scenario.")),
        stress_shock=float(block["stress_shock"]),
        trust_decay=float(block["trust_decay"]),
        resource_scarcity=float(block["resource_scarcity"]),
        initial_infected_ratio=float(block["initial_infected_ratio"]),
    )