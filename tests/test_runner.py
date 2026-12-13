"""Unit tests for the end-to-end simulation runner and telemetry DataFrame."""

import pytest

from core.simulation_runner import run_simulation


def test_run_simulation_timeline_shape_and_conservation() -> None:
    """Verify timeline length, columns, and agent conservation across ticks."""
    result = run_simulation(
        scenario_key="resource_scarcity",
        agent_count=25,
        max_ticks=10,
        seed=42,
    )

    assert len(result.timeline) == 11  # Tick 0 through Tick 10
    expected_cols = {"tick", "calm_count", "alert_count", "panicked_count", "mean_stress"}
    assert set(result.timeline.columns) == expected_cols

    for _, row in result.timeline.iterrows():
        total = int(row["calm_count"] + row["alert_count"] + row["panicked_count"])
        assert total == 25
        assert 0.0 <= float(row["mean_stress"]) <= 1.0


def test_run_simulation_reproducibility_and_guards() -> None:
    """Verify identical seeds yield identical timelines and invalid ticks fail."""
    run_a = run_simulation(scenario_key="trust_collapse", agent_count=20, max_ticks=5, seed=9)
    run_b = run_simulation(scenario_key="trust_collapse", agent_count=20, max_ticks=5, seed=9)

    assert run_a.patient_zeros == run_b.patient_zeros
    assert run_a.timeline.equals(run_b.timeline)

    with pytest.raises(ValueError, match="max_ticks"):
        run_simulation(max_ticks=0)