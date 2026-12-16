"""Bayesian belief updating and stress contagion engine across network edges."""

import networkx as nx
import numpy as np

from data.synthetic_generator import CrisisScenario


def initialize_shock(
    graph: nx.DiGraph,
    scenario: CrisisScenario,
    seed: int = 42,
) -> list[str]:
    """Inject initial crisis shock into a fraction of network nodes at tick 0."""
    nodes = sorted(graph.nodes())
    if not nodes:
        raise ValueError("Cannot initialize shock on an empty graph.")

    rng = np.random.default_rng(seed)
    infected_count = max(1, round(len(nodes) * scenario.initial_infected_ratio))
    patient_zeros = sorted(
        str(n) for n in rng.choice(nodes, size=infected_count, replace=False)
    )

    for node_id in patient_zeros:
        attrs = graph.nodes[node_id]
        attrs["stress_level"] = round(
            min(1.0, float(attrs["stress_level"]) + scenario.stress_shock), 4
        )
        attrs["state"] = "PANICKED"
        attrs["exposure_count"] = 1

    return patient_zeros


def compute_bayesian_posterior(
    prior_panic: float,
    neighbor_signal: float,
    trust_score: float,
) -> float:
    """Compute posterior probability of panic using Bayes' theorem."""
    prior = float(np.clip(prior_panic, 0.01, 0.99))
    signal = float(np.clip(neighbor_signal, 0.0, 1.0))
    trust = float(np.clip(trust_score, 0.05, 0.95))

    likelihood_if_panicked = 0.5 + 0.45 * trust * signal
    likelihood_if_calm = max(0.05, 0.5 - 0.35 * trust * signal)

    numerator = likelihood_if_panicked * prior
    denominator = numerator + likelihood_if_calm * (1.0 - prior)
    return round(float(np.clip(numerator / denominator, 0.0, 1.0)), 4)


def step_contagion_tick(
    graph: nx.DiGraph,
    scenario: CrisisScenario,
) -> dict[str, int | float]:
    """Advance the simulation by one discrete time step using synchronous updates."""
    next_states: dict[str, dict[str, float | int | str]] = {}

    for node_id in graph.nodes():
        attrs = graph.nodes[node_id]
        current_stress = float(attrs["stress_level"])
        current_trust = float(attrs["trust_score"])
        risk_tolerance = float(attrs["risk_tolerance"])
        exposures = int(attrs["exposure_count"])
        is_panicked = attrs["state"] == "PANICKED"

        in_edges = list(graph.in_edges(node_id, data=True))
        agitated_weight = 0.0
        total_weight = 0.0

        for neighbor_id, _, edge_data in in_edges:
            weight = float(edge_data.get("weight", 0.0))
            total_weight += weight
            neighbor_state = graph.nodes[neighbor_id]["state"]
            if neighbor_state == "PANICKED":
                agitated_weight += weight
            elif neighbor_state == "ALERT":
                agitated_weight += 0.35 * weight

        neighbor_signal = (agitated_weight / total_weight) if total_weight > 0.0 else 0.0

        if neighbor_signal > 0.0:
            exposures += 1
            posterior_stress = compute_bayesian_posterior(
                prior_panic=max(current_stress, 0.25),
                neighbor_signal=neighbor_signal,
                trust_score=current_trust,
            )
            damping = 1.0 - (0.20 * risk_tolerance)
            inertia = 0.72 if is_panicked else 0.45
            blended_stress = (
                inertia * current_stress
                + (1.0 - inertia) * posterior_stress * damping
                + 0.22 * scenario.resource_scarcity * neighbor_signal
            )
            new_trust = max(0.0, current_trust * (1.0 - scenario.trust_decay * neighbor_signal))
        else:
            decay_rate = 0.92 if is_panicked else 0.95
            blended_stress = current_stress * decay_rate
            new_trust = current_trust

        new_stress = round(float(np.clip(blended_stress, 0.0, 1.0)), 4)
        new_trust = round(float(np.clip(new_trust, 0.0, 1.0)), 4)

        if new_stress >= 0.65:
            new_state = "PANICKED"
        elif new_stress >= 0.40:
            new_state = "ALERT"
        else:
            new_state = "CALM"

        next_states[str(node_id)] = {
            "stress_level": new_stress,
            "trust_score": new_trust,
            "state": new_state,
            "exposure_count": exposures,
        }

    for node_id, updated in next_states.items():
        graph.nodes[node_id].update(updated)

    states = [graph.nodes[n]["state"] for n in graph.nodes()]
    mean_stress = round(
        float(np.mean([graph.nodes[n]["stress_level"] for n in graph.nodes()])), 4
    )

    return {
        "calm_count": states.count("CALM"),
        "alert_count": states.count("ALERT"),
        "panicked_count": states.count("PANICKED"),
        "mean_stress": mean_stress,
    }