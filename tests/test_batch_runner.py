"""Unit tests for the cross-scenario batch comparison runner."""

from pathlib import Path

from core.batch_runner import export_comparison_matrix, run_comparison_matrix


def test_run_and_export_comparison_matrix(tmp_path: Path) -> None:
    """Verify 2x2 matrix execution, ranking columns, and artifact exports."""
    matrix_df = run_comparison_matrix(
        scenarios=("rumor_contagion", "resource_scarcity"),
        interventions=("hub_deescalation", "trust_broadcast"),
        trigger_tick=3,
        agent_count=15,
        max_ticks=8,
        num_trials=2,
        base_seed=11,
    )
    assert len(matrix_df) == 4
    assert {"scenario", "intervention", "mean_panicked_prevented"}.issubset(matrix_df.columns)

    csv_path, md_path = export_comparison_matrix(matrix_df, output_dir=tmp_path)
    assert csv_path.exists()
    assert md_path.exists()
    assert "Cross-Scenario Intervention Comparison Matrix" in md_path.read_text(encoding="utf-8")