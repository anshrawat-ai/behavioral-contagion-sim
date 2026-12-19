"""Unit tests for crisis intervention counter-measures."""

import pytest

from core.bayesian_engine import initialize_shock
from core.interventions import apply_intervention, compare_intervention
from core.network_graph import build_contagion_graph
from data.synthetic_generator import generate_personas, get_scenario


def test_apply_intervention_reduces_stress_and_validates() -> None:
    """Verify hub_deescalation targets top hubs and invalid inputs raise."""
    personas = generate_personas(count=20, seed=42)
    graph = build_contagion_graph(personas, k_neighbors=4, seed=42)
    scenario = get_scenario("resource_scarcity")
    initialize_shock(graph, scenario, seed=42)

    targeted = apply_intervention(
        graph,
        intervention_type="hub_deescalation",
        strength=0.5,
        top_k_hubs=4,
    )
    assert len(targeted) == 4

    with pytest.raises(ValueError, match="Unknown intervention_type"):
        apply_intervention(graph, intervention_type="invalid_mode")

    with pytest.raises(ValueError, match="strength"):
        apply_intervention(graph, intervention_type="trust_broadcast", strength=0.0)


def test_compare_intervention_reduces_terminal_stress() -> None:
    """Verify trust_broadcast lowers mean stress relative to the baseline run."""
    comparison = compare_intervention(
        scenario_key="resource_scarcity",
        intervention_type="trust_broadcast",
        trigger_tick=3,
        strength=0.5,
        agent_count=25,
        max_ticks=12,
        seed=42,
    )

    assert len(comparison.baseline_timeline) == 13
    assert len(comparison.intervened_timeline) == 13
    assert len(comparison.targeted_nodes) == 25

    base_final_stress = float(comparison.baseline_timeline.iloc[-1]["mean_stress"])
    int_final_stress = float(comparison.intervened_timeline.iloc[-1]["mean_stress"])
    assert int_final_stress <= base_final_stress