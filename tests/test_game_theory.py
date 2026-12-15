"""Unit tests for the game-theoretic strategic payoff engine."""

from core.bayesian_engine import initialize_shock
from core.game_theory import assign_network_strategies, evaluate_agent_payoffs
from core.network_graph import build_contagion_graph
from data.synthetic_generator import generate_personas, get_scenario


def test_evaluate_agent_payoffs_regime_shifts() -> None:
    """Verify high-trust calm agents cooperate while stressed agents defect or flee."""
    scarcity = get_scenario("resource_scarcity")
    rumor = get_scenario("rumor_contagion")

    calm_cooperator = evaluate_agent_payoffs(
        cooperation_bias=0.9,
        risk_tolerance=0.7,
        stress_level=0.1,
        trust_score=0.9,
        neighbor_panic_ratio=0.0,
        scenario=rumor,
    )
    assert calm_cooperator.optimal_action == "COOPERATE"

    hoarder = evaluate_agent_payoffs(
        cooperation_bias=0.1,
        risk_tolerance=0.2,
        stress_level=0.3,
        trust_score=0.2,
        neighbor_panic_ratio=0.2,
        scenario=scarcity,
    )
    assert hoarder.optimal_action == "DEFECT_HOARD"

    panicked_agent = evaluate_agent_payoffs(
        cooperation_bias=0.2,
        risk_tolerance=0.1,
        stress_level=0.9,
        trust_score=0.5,
        neighbor_panic_ratio=0.85,
        scenario=rumor,
    )
    assert panicked_agent.optimal_action == "PANIC_FLEE"


def test_assign_network_strategies_conservation() -> None:
    """Verify every agent in the graph receives a valid strategy and total count matches."""
    personas = generate_personas(count=20, seed=42)
    graph = build_contagion_graph(personas, k_neighbors=4, seed=42)
    scenario = get_scenario("trust_collapse")
    initialize_shock(graph, scenario, seed=42)

    strategy_counts = assign_network_strategies(graph, scenario)
    assert sum(strategy_counts.values()) == 20

    for _, attrs in graph.nodes(data=True):
        assert attrs["strategy"] in {"COOPERATE", "DEFECT_HOARD", "PANICKED", "PANIC_FLEE"}