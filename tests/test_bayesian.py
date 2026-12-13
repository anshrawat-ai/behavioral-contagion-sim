"""Unit tests for the Bayesian belief and stress contagion engine."""

from core.bayesian_engine import (
    compute_bayesian_posterior,
    initialize_shock,
    step_contagion_tick,
)
from core.network_graph import build_contagion_graph
from data.synthetic_generator import generate_personas, get_scenario


def test_compute_bayesian_posterior_monotonicity() -> None:
    """Verify stronger neighbor panic signals increase posterior panic probability."""
    low_signal = compute_bayesian_posterior(prior_panic=0.3, neighbor_signal=0.1, trust_score=0.7)
    high_signal = compute_bayesian_posterior(prior_panic=0.3, neighbor_signal=0.9, trust_score=0.7)

    assert 0.0 <= low_signal <= 1.0
    assert 0.0 <= high_signal <= 1.0
    assert high_signal > low_signal


def test_initialize_shock_and_contagion_step() -> None:
    """Verify tick-0 patient zeros are seeded and subsequent ticks evolve states."""
    personas = generate_personas(count=20, seed=42)
    graph = build_contagion_graph(personas, k_neighbors=4, seed=42)
    scenario = get_scenario("rumor_contagion")

    patient_zeros = initialize_shock(graph, scenario, seed=42)
    assert len(patient_zeros) == 2

    for node_id in patient_zeros:
        assert graph.nodes[node_id]["state"] == "PANICKED"

    metrics = step_contagion_tick(graph, scenario)
    total_agents = metrics["calm_count"] + metrics["alert_count"] + metrics["panicked_count"]
    assert total_agents == 20
    assert 0.0 <= metrics["mean_stress"] <= 1.0
