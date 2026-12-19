"""Monte Carlo multi-seed sensitivity analysis for contagion interventions."""

import numpy as np
import pandas as pd

from core.interventions import compare_intervention


def run_monte_carlo_sweep(
    scenario_key: str = "resource_scarcity",
    intervention_type: str = "hub_deescalation",
    trigger_tick: int = 5,
    strength: float = 0.45,
    top_k_hubs: int = 5,
    agent_count: int = 40,
    max_ticks: int = 20,
    k_neighbors: int = 4,
    rewire_prob: float = 0.25,
    num_trials: int = 10,
    base_seed: int = 100,
) -> pd.DataFrame:
    """Run paired baseline vs. intervened trials across multiple random seeds."""
    if num_trials < 2:
        raise ValueError("num_trials must be at least 2 for statistical aggregation.")

    records: list[dict[str, int | float | str]] = []
    for i in range(num_trials):
        seed = base_seed + i
        comp = compare_intervention(
            scenario_key=scenario_key,
            intervention_type=intervention_type,
            trigger_tick=trigger_tick,
            strength=strength,
            top_k_hubs=top_k_hubs,
            agent_count=agent_count,
            max_ticks=max_ticks,
            k_neighbors=k_neighbors,
            rewire_prob=rewire_prob,
            seed=seed,
        )
        base_panic = int(comp.baseline_timeline.iloc[-1]["panicked_count"])
        int_panic = int(comp.intervened_timeline.iloc[-1]["panicked_count"])
        base_stress = float(comp.baseline_timeline.iloc[-1]["mean_stress"])
        int_stress = float(comp.intervened_timeline.iloc[-1]["mean_stress"])

        records.append(
            {
                "trial": i + 1,
                "seed": seed,
                "baseline_panicked": base_panic,
                "intervened_panicked": int_panic,
                "panicked_prevented": base_panic - int_panic,
                "baseline_stress": round(base_stress, 4),
                "intervened_stress": round(int_stress, 4),
                "stress_reduction": round(base_stress - int_stress, 4),
            }
        )

    return pd.DataFrame(records)


def summarize_sweep(df: pd.DataFrame) -> dict[str, float]:
    """Compute mean and standard deviation summary metrics from a sweep DataFrame."""
    required = {"panicked_prevented", "stress_reduction", "baseline_panicked", "intervened_panicked"}
    if not required.issubset(df.columns):
        missing = sorted(required - set(df.columns))
        raise ValueError(f"Sweep DataFrame missing required columns: {missing}")

    return {
        "mean_baseline_panicked": round(float(np.mean(df["baseline_panicked"])), 2),
        "mean_intervened_panicked": round(float(np.mean(df["intervened_panicked"])), 2),
        "mean_panicked_prevented": round(float(np.mean(df["panicked_prevented"])), 2),
        "std_panicked_prevented": round(float(np.std(df["panicked_prevented"], ddof=1)), 2),
        "mean_stress_reduction": round(float(np.mean(df["stress_reduction"])), 4),
    }