"""Crisis intervention counter-measures to test panic cascade mitigation."""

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
class InterventionResult:
    """Comparison container for baseline vs. intervened simulation runs."""

    scenario: CrisisScenario
    intervention_type: str
    trigger_tick: int
    targeted_nodes: list[str]
    baseline_timeline: pd.DataFrame
    intervened_timeline: pd.DataFrame


def apply_intervention(
    graph: nx.DiGraph,
    intervention_type: str,
    strength: float = 0.35,
    top_k_hubs: int = 5,
) -> list[str]:
    """Apply a named mitigation counter-measure to the graph in-place."""
    if not 0.0 < strength <= 1.0:
        raise ValueError("strength must be in the interval (0.0, 1.0].")

    targeted: list[str] = []

    if intervention_type == "hub_deescalation":
        hubs = get_top_influencers(graph, top_n=min(top_k_hubs, graph.number_of_nodes()))
        for node_id, _ in hubs:
            attrs = graph.nodes[node_id]
            new_stress = max(0.0, float(attrs["stress_level"]) * (1.0 - strength))
            new_trust = min(1.0, float(attrs["trust_score"]) + 0.5 * strength)
            attrs["stress_level"] = round(new_stress, 4)
            attrs["trust_score"] = round(new_trust, 4)
            if new_stress < 0.40:
                attrs["state"] = "CALM"
            elif new_stress < 0.65:
                attrs["state"] = "ALERT"
            targeted.append(node_id)

    elif intervention_type == "trust_broadcast":
        for node_id in sorted(graph.nodes()):
            attrs = graph.nodes[node_id]
            attrs["trust_score"] = round(
                min(1.0, float(attrs["trust_score"]) + strength), 4
            )
            attrs["stress_level"] = round(
                max(0.0, float(attrs["stress_level"]) * (1.0 - 0.35 * strength)), 4
            )
            if attrs["stress_level"] < 0.40:
                attrs["state"] = "CALM"
            elif attrs["stress_level"] < 0.65:
                attrs["state"] = "ALERT"
            targeted.append(str(node_id))

    elif intervention_type == "resource_buffer":
        for node_id in sorted(graph.nodes()):
            attrs = graph.nodes[node_id]
            new_stress = max(0.0, float(attrs["stress_level"]) - 0.5 * strength)
            attrs["stress_level"] = round(new_stress, 4)
            if new_stress < 0.40:
                attrs["state"] = "CALM"
            elif new_stress < 0.65:
                attrs["state"] = "ALERT"
            targeted.append(str(node_id))

    else:
        raise ValueError(f"Unknown intervention_type: '{intervention_type}'.")

    return targeted


def _run_timeline(
    graph: nx.DiGraph,
    scenario: CrisisScenario,
    max_ticks: int,
    agent_count: int,
    intervention_type: str | None = None,
    trigger_tick: int = 5,
    strength: float = 0.35,
    top_k_hubs: int = 5,
) -> tuple[pd.DataFrame, list[str]]:
    """Run a simulation loop with an optional mid-run intervention."""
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
    targeted: list[str] = []

    for tick in range(1, max_ticks + 1):
        if intervention_type is not None and tick == trigger_tick:
            targeted = apply_intervention(
                graph=graph,
                intervention_type=intervention_type,
                strength=strength,
                top_k_hubs=top_k_hubs,
            )
        metrics = step_contagion_tick(graph, scenario)
        records.append({"tick": tick, **metrics})

    return pd.DataFrame(records), targeted


def compare_intervention(
    scenario_key: str = "resource_scarcity",
    intervention_type: str = "hub_deescalation",
    trigger_tick: int = 5,
    strength: float = 0.45,
    top_k_hubs: int = 5,
    agent_count: int = 50,
    max_ticks: int = 25,
    k_neighbors: int = 4,
    rewire_prob: float = 0.25,
    seed: int = 42,
) -> InterventionResult:
    """Run paired baseline and intervened simulations under identical seeds."""
    if not 1 <= trigger_tick <= max_ticks:
        raise ValueError("trigger_tick must be between 1 and max_ticks.")

    scenario = get_scenario(scenario_key)
    personas = generate_personas(count=agent_count, seed=seed)

    base_graph = build_contagion_graph(
        personas=personas,
        k_neighbors=k_neighbors,
        rewire_prob=rewire_prob,
        seed=seed,
    )
    initialize_shock(base_graph, scenario, seed=seed)
    baseline_df, _ = _run_timeline(
        graph=base_graph,
        scenario=scenario,
        max_ticks=max_ticks,
        agent_count=agent_count,
    )

    int_graph = build_contagion_graph(
        personas=personas,
        k_neighbors=k_neighbors,
        rewire_prob=rewire_prob,
        seed=seed,
    )
    initialize_shock(int_graph, scenario, seed=seed)
    intervened_df, targeted = _run_timeline(
        graph=int_graph,
        scenario=scenario,
        max_ticks=max_ticks,
        agent_count=agent_count,
        intervention_type=intervention_type,
        trigger_tick=trigger_tick,
        strength=strength,
        top_k_hubs=top_k_hubs,
    )

    return InterventionResult(
        scenario=scenario,
        intervention_type=intervention_type,
        trigger_tick=trigger_tick,
        targeted_nodes=targeted,
        baseline_timeline=baseline_df,
        intervened_timeline=intervened_df,
    )