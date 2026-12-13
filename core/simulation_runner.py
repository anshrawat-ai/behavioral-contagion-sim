"""End-to-end simulation orchestrator and Pandas time-series telemetry exporter."""

from dataclasses import dataclass

import networkx as nx
import pandas as pd

from core.bayesian_engine import initialize_shock, step_contagion_tick
from core.network_graph import build_contagion_graph, get_top_influencers
from data.synthetic_generator import (
    CrisisScenario,
    generate_personas,
    get_scenario,
)


@dataclass(frozen=True)
class SimulationResult:
    """Container for complete simulation outputs and final graph state."""

    scenario: CrisisScenario
    patient_zeros: list[str]
    top_influencers: list[tuple[str, float]]
    timeline: pd.DataFrame
    final_graph: nx.DiGraph


def run_simulation(
    scenario_key: str = "rumor_contagion",
    agent_count: int = 50,
    max_ticks: int = 25,
    k_neighbors: int = 4,
    rewire_prob: float = 0.25,
    seed: int = 42,
) -> SimulationResult:
    """Execute a full multi-tick behavioral contagion simulation."""
    if max_ticks < 1:
        raise ValueError("max_ticks must be at least 1.")

    scenario = get_scenario(scenario_key)
    personas = generate_personas(count=agent_count, seed=seed)
    graph = build_contagion_graph(
        personas=personas,
        k_neighbors=k_neighbors,
        rewire_prob=rewire_prob,
        seed=seed,
    )

    top_influencers = get_top_influencers(graph, top_n=min(5, agent_count))
    patient_zeros = initialize_shock(graph, scenario, seed=seed)

    # Record tick 0 baseline right after patient-zero shock injection
    initial_states = [graph.nodes[n]["state"] for n in graph.nodes()]
    initial_stress = round(
        sum(float(graph.nodes[n]["stress_level"]) for n in graph.nodes()) / agent_count,
        4,
    )
    records: list[dict[str, int | float]] = [
        {
            "tick": 0,
            "calm_count": initial_states.count("CALM"),
            "alert_count": initial_states.count("ALERT"),
            "panicked_count": initial_states.count("PANICKED"),
            "mean_stress": initial_stress,
        }
    ]

    for tick in range(1, max_ticks + 1):
        metrics = step_contagion_tick(graph, scenario)
        records.append({"tick": tick, **metrics})

    timeline_df = pd.DataFrame(records)
    return SimulationResult(
        scenario=scenario,
        patient_zeros=patient_zeros,
        top_influencers=top_influencers,
        timeline=timeline_df,
        final_graph=graph,
    )