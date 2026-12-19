"""Unit tests for Monte Carlo multi-seed sensitivity analysis."""

import pytest

from core.sensitivity import run_monte_carlo_sweep, summarize_sweep


def test_run_monte_carlo_sweep_shape_and_summary() -> None:
    """Verify multi-seed sweep produces expected rows, columns, and summary stats."""
    df = run_monte_carlo_sweep(
        scenario_key="resource_scarcity",
        intervention_type="trust_broadcast",
        trigger_tick=3,
        strength=0.5,
        agent_count=20,
        max_ticks=10,
        num_trials=4,
        base_seed=10,
    )
    assert len(df) == 4
    assert list(df["seed"]) == [10, 11, 12, 13]

    summary = summarize_sweep(df)
    assert summary["mean_stress_reduction"] >= 0.0
    assert "std_panicked_prevented" in summary


def test_run_monte_carlo_sweep_rejects_single_trial() -> None:
    """Verify num_trials < 2 raises a ValueError."""
    with pytest.raises(ValueError, match="num_trials"):
        run_monte_carlo_sweep(num_trials=1)