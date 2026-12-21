"""Unit tests for the offline CLI Markdown/CSV report generator."""

from pathlib import Path

from core.report_generator import generate_markdown_report


def test_generate_markdown_report_creates_artifacts(tmp_path: Path) -> None:
    """Verify report generator writes both CSV and Markdown files with metrics."""
    csv_path, md_path = generate_markdown_report(
        scenario_key="resource_scarcity",
        intervention_type="trust_broadcast",
        trigger_tick=3,
        strength=0.5,
        top_k_hubs=4,
        agent_count=20,
        max_ticks=10,
        num_trials=3,
        base_seed=7,
        output_dir=tmp_path,
    )
    assert csv_path.exists()
    assert md_path.exists()
    content = md_path.read_text(encoding="utf-8")
    assert "Mean Panicked Prevented" in content
    assert "Mean Stress Reduction" in content