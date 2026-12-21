"""Offline CLI experiment report generator for behavioral-contagion-sim."""

import argparse
from pathlib import Path

from core.sensitivity import run_monte_carlo_sweep, summarize_sweep
from data.synthetic_generator import get_scenario


def generate_markdown_report(
    scenario_key: str,
    intervention_type: str,
    trigger_tick: int,
    strength: float,
    top_k_hubs: int,
    agent_count: int,
    max_ticks: int,
    num_trials: int,
    base_seed: int,
    output_dir: Path = Path("reports"),
) -> tuple[Path, Path]:
    """Run a Monte Carlo sweep and export paired CSV + Markdown report artifacts."""
    output_dir.mkdir(parents=True, exist_ok=True)
    scenario = get_scenario(scenario_key)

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

    stem = f"{scenario_key}_{intervention_type}_{num_trials}trials"
    csv_path = output_dir / f"{stem}.csv"
    md_path = output_dir / f"{stem}.md"

    sweep_df.to_csv(csv_path, index=False)

    md_lines = [
        f"# Experiment Report: {scenario.name} × `{intervention_type}`",
        "",
        f"- **Scenario:** `{scenario_key}` — {scenario.description}",
        f"- **Population / Ticks:** `{agent_count}` agents, `{max_ticks}` ticks",
        (f"- **Intervention:** `{intervention_type}` (trigger tick `{trigger_tick}`, "
        f"strength `{strength}`, top-k hubs `{top_k_hubs}`)"),
        f"- **Monte Carlo Trials:** `{num_trials}` seeds starting from `{base_seed}`",
        "",
        "## Summary Metrics",
        "",
        "| Metric | Value |",
        "| :--- | ---: |",
        f"| Mean Baseline Panicked | {summary['mean_baseline_panicked']:.2f} |",
        f"| Mean Intervened Panicked | {summary['mean_intervened_panicked']:.2f} |",
        (f"| Mean Panicked Prevented | {summary['mean_panicked_prevented']:.2f} "
        f"(±{summary['std_panicked_prevented']:.2f}) |"),
        f"| Mean Stress Reduction | {summary['mean_stress_reduction']:.4f} |",
        "",
        f"Raw trial telemetry exported to `{csv_path.as_posix()}`.",
        "",
    ]
    md_path.write_text("\n".join(md_lines), encoding="utf-8")
    return csv_path, md_path


def main() -> None:
    """CLI entrypoint for batch experiment report generation."""
    parser = argparse.ArgumentParser(description="Generate Monte Carlo contagion report artifacts.")
    parser.add_argument("--scenario", default="resource_scarcity")
    parser.add_argument("--intervention", default="hub_deescalation")
    parser.add_argument("--trigger-tick", type=int, default=5)
    parser.add_argument("--strength", type=float, default=0.45)
    parser.add_argument("--top-k-hubs", type=int, default=5)
    parser.add_argument("--agents", type=int, default=40)
    parser.add_argument("--ticks", type=int, default=20)
    parser.add_argument("--trials", type=int, default=10)
    parser.add_argument("--base-seed", type=int, default=100)
    parser.add_argument("--output-dir", default="reports")
    args = parser.parse_args()

    csv_path, md_path = generate_markdown_report(
        scenario_key=args.scenario,
        intervention_type=args.intervention,
        trigger_tick=args.trigger_tick,
        strength=args.strength,
        top_k_hubs=args.top_k_hubs,
        agent_count=args.agents,
        max_ticks=args.ticks,
        num_trials=args.trials,
        base_seed=args.base_seed,
        output_dir=Path(args.output_dir),
    )
    print(f"Saved CSV: {csv_path}")
    print(f"Saved Report: {md_path}")


if __name__ == "__main__":
    main()