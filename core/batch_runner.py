"""Cross-scenario batch comparison runner for behavioral-contagion-sim."""

from pathlib import Path

import pandas as pd

from core.sensitivity import run_monte_carlo_sweep, summarize_sweep

DEFAULT_SCENARIOS = ("rumor_contagion", "resource_scarcity", "trust_collapse")
DEFAULT_INTERVENTIONS = ("hub_deescalation", "trust_broadcast", "resource_buffer")


def run_comparison_matrix(
    scenarios: tuple[str, ...] = DEFAULT_SCENARIOS,
    interventions: tuple[str, ...] = DEFAULT_INTERVENTIONS,
    trigger_tick: int = 5,
    strength: float = 0.45,
    top_k_hubs: int = 5,
    agent_count: int = 40,
    max_ticks: int = 20,
    num_trials: int = 5,
    base_seed: int = 100,
) -> pd.DataFrame:
    """Evaluate every scenario × intervention pair and return a ranked DataFrame."""
    rows: list[dict[str, str | float]] = []

    for scenario_key in scenarios:
        for intervention_type in interventions:
            sweep_df = run_monte_carlo_sweep(
                scenario_key=scenario_key,
                intervention_type=intervention_type,
                trigger_tick=trigger_tick,
                strength=strength,
                top_k_hubs=top_k_hubs,
                agent_count=agent_count,
                max_ticks=max_ticks,
                num_trials=num_trials,
                base_seed=base_seed,
            )
            summary = summarize_sweep(sweep_df)
            rows.append(
                {
                    "scenario": scenario_key,
                    "intervention": intervention_type,
                    "mean_baseline_panicked": round(summary["mean_baseline_panicked"], 2),
                    "mean_intervened_panicked": round(summary["mean_intervened_panicked"], 2),
                    "mean_panicked_prevented": round(summary["mean_panicked_prevented"], 2),
                    "std_panicked_prevented": round(summary["std_panicked_prevented"], 2),
                    "mean_stress_reduction": round(summary["mean_stress_reduction"], 4),
                }
            )

    matrix_df = pd.DataFrame(rows)
    return matrix_df.sort_values(
        by=["scenario", "mean_panicked_prevented"],
        ascending=[True, False],
    ).reset_index(drop=True)


def export_comparison_matrix(
    matrix_df: pd.DataFrame,
    output_dir: Path = Path("reports"),
) -> tuple[Path, Path]:
    """Save the cross-scenario comparison matrix to CSV and Markdown."""
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "comparison_matrix.csv"
    md_path = output_dir / "comparison_matrix.md"

    matrix_df.to_csv(csv_path, index=False)

    lines = [
        "# Cross-Scenario Intervention Comparison Matrix",
        "",
        "| Scenario | Intervention | Baseline | Intervened | Prevented (±Std) | Stress Δ |",
        "| :--- | :--- | ---: | ---: | ---: | ---: |",
    ]
    for row in matrix_df.itertuples(index=False):
        lines.append(
            f"| `{row.scenario}` | `{row.intervention}` | {row.mean_baseline_panicked:.2f} | "
            f"{row.mean_intervened_panicked:.2f} | "
            f"{row.mean_panicked_prevented:.2f} (±{row.std_panicked_prevented:.2f}) | "
            f"{row.mean_stress_reduction:.4f} |"
        )
    lines.append("")
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return csv_path, md_path


if __name__ == "__main__":
    df = run_comparison_matrix()
    csv_file, md_file = export_comparison_matrix(df)
    print(df.to_string(index=False))
    print(f"\nSaved CSV: {csv_file}")
    print(f"Saved Markdown: {md_file}")