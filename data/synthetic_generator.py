"""Procedural generator for synthetic agent personas and behavioral priors."""

from dataclasses import asdict, dataclass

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


ARCHETYPES: tuple[str, ...] = (
    "Altruist",
    "Pragmatist",
    "Risk-Seeker",
    "Skeptic",
    "Conformist",
)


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