"""Unit tests for synthetic persona and crisis scenario generators."""

import pytest

from data.synthetic_generator import generate_personas


def test_generate_personas_count_and_bounds() -> None:
    """Verify generated personas match requested count and stay in [0.0, 1.0]."""
    personas = generate_personas(count=25, seed=101)
    assert len(personas) == 25

    for persona in personas:
        assert persona.agent_id.startswith("AGENT_")
        assert 0.0 <= persona.risk_tolerance <= 1.0
        assert 0.0 <= persona.cooperation_bias <= 1.0
        assert 0.0 <= persona.stress_level <= 1.0
        assert 0.0 <= persona.trust_score <= 1.0


def test_generate_personas_reproducibility() -> None:
    """Verify identical RNG seeds yield identical agent populations."""
    run_a = generate_personas(count=15, seed=7)
    run_b = generate_personas(count=15, seed=7)
    assert run_a == run_b


def test_generate_personas_rejects_small_population() -> None:
    """Verify count < 2 raises ValueError."""
    with pytest.raises(ValueError, match="at least 2"):
        generate_personas(count=1)
def test_get_scenario_presets_and_serialization() -> None:
    """Verify default crisis scenarios load cleanly and serialize to dicts."""
    from data.synthetic_generator import DEFAULT_SCENARIOS, get_scenario

    for key in DEFAULT_SCENARIOS:
        scenario = get_scenario(key)
        payload = scenario.to_dict()
        assert 0.0 <= scenario.stress_shock <= 1.0
        assert 0.0 <= scenario.trust_decay <= 1.0
        assert payload["scenario_id"] == scenario.scenario_id


def test_get_scenario_unknown_key_raises() -> None:
    """Verify requesting an invalid scenario raises KeyError."""
    from data.synthetic_generator import get_scenario

    with pytest.raises(KeyError, match="Unknown scenario"):
        get_scenario("alien_invasion")