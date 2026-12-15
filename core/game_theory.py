"""Game-theoretic strategic payoff and rational action selection engine."""

from dataclasses import dataclass

import networkx as nx
import numpy as np

from data.synthetic_generator import CrisisScenario


@dataclass(frozen=True)
class ActionPayoffs:
    """Expected utility scores across strategic responses during a crisis."""

    cooperate: float
    defect_hoard: float
    panic_flee: float
    optimal_action: str


def evaluate_agent_payoffs(
    cooperation_bias: float,
    risk_tolerance: float,
    stress_level: float,
    trust_score: float,
    neighbor_panic_ratio: float,
    scenario: CrisisScenario,
) -> ActionPayoffs:
    """Compute expected utilities for Cooperate, Defect/Hoard, and Panic/Flee."""
    coop = float(np.clip(cooperation_bias, 0.0, 1.0))
    risk = float(np.clip(risk_tolerance, 0.0, 1.0))
    stress = float(np.clip(stress_level, 0.0, 1.0))
    trust = float(np.clip(trust_score, 0.0, 1.0))
    panic_env = float(np.clip(neighbor_panic_ratio, 0.0, 1.0))

    # Cooperate gains from mutual trust and pro-social bias, penalized by scarcity & panic
    u_cooperate = (
        0.55 * coop
        + 0.45 * trust * (1.0 - panic_env)
        - 0.40 * scenario.resource_scarcity
        - 0.25 * stress
    )

    # Defect/Hoard gains under resource scarcity and low cooperation, penalized by trust
    u_defect = (
        0.50 * scenario.resource_scarcity
        + 0.35 * (1.0 - coop)
        + 0.20 * (1.0 - risk)
        - 0.30 * trust * (1.0 - panic_env)
    )

    # Panic/Flee dominates when acute stress and social contagion overwhelm risk tolerance
    u_panic = (
        0.60 * stress
        + 0.40 * panic_env
        - 0.35 * risk
        - 0.20 * coop
    )

    payoffs = {
        "COOPERATE": round(u_cooperate, 4),
        "DEFECT_HOARD": round(u_defect, 4),
        "PANIC_FLEE": round(u_panic, 4),
    }
    optimal_action = max(payoffs.items(), key=lambda item: (item[1], item[0]))[0]

    return ActionPayoffs(
        cooperate=payoffs["COOPERATE"],
        defect_hoard=payoffs["DEFECT_HOARD"],
        panic_flee=payoffs["PANIC_FLEE"],
        optimal_action=optimal_action,
    )


def assign_network_strategies(
    graph: nx.DiGraph,
    scenario: CrisisScenario,
) -> dict[str, int]:
    """Evaluate best-response strategies across all nodes and return action counts."""
    counts = {"COOPERATE": 0, "DEFECT_HOARD": 0, "PANIC_FLEE": 0}

    for node_id in graph.nodes():
        attrs = graph.nodes[node_id]
        in_edges = list(graph.in_edges(node_id, data=True))

        panicked_weight = 0.0
        total_weight = 0.0
        for neighbor_id, _, edge_data in in_edges:
            weight = float(edge_data.get("weight", 0.0))
            total_weight += weight
            if graph.nodes[neighbor_id]["state"] == "PANICKED":
                panicked_weight += weight

        neighbor_panic_ratio = (panicked_weight / total_weight) if total_weight > 0.0 else 0.0

        decision = evaluate_agent_payoffs(
            cooperation_bias=float(attrs["cooperation_bias"]),
            risk_tolerance=float(attrs["risk_tolerance"]),
            stress_level=float(attrs["stress_level"]),
            trust_score=float(attrs["trust_score"]),
            neighbor_panic_ratio=neighbor_panic_ratio,
            scenario=scenario,
        )

        attrs["strategy"] = decision.optimal_action
        attrs["utility_cooperate"] = decision.cooperate
        attrs["utility_defect"] = decision.defect_hoard
        attrs["utility_panic"] = decision.panic_flee
        counts[decision.optimal_action] += 1

    return counts