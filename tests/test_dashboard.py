"""Smoke tests verifying the Streamlit dashboard module imports cleanly."""

from pathlib import Path


def test_dashboard_script_exists_and_compiles() -> None:
    """Verify dashboard/app.py exists and contains valid Python syntax."""
    app_path = Path("dashboard/app.py")
    assert app_path.exists()
    source = app_path.read_text(encoding="utf-8")
    compile(source, str(app_path), "exec")