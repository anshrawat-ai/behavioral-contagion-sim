"""Social network topology builder for multi-agent behavioral contagion."""

from dataclasses import asdict

import networkx as nx
import numpy as np

from data.synthetic_generator import SyntheticPersona


def build_contagion_graph(
    personas: list[SyntheticPersona],
    k_neighbors: int = 4,
    rewire_prob: float = 0.25,
    seed: int = 42,
) -> nx.DiGraph:
    """Construct a directed small-world social network populated with agent personas."""
    num_agents = len(personas)
    if num_agents < 3:
        raise ValueError("Contagion graph requires at least 3 agents.")
    if k_neighbors >= num_agents:
        raise ValueError("k_neighbors must be strictly less than the agent count.")

    rng = np.random.default_rng(seed)
    base_graph = nx.watts_strogatz_graph(
        n=num_agents,
        k=k_neighbors,
        p=rewire_prob,
        seed=seed,
    )

    directed_graph = nx.DiGraph()

    for idx, persona in enumerate(personas):
        node_attrs = asdict(persona)
        node_attrs["state"] = "CALM"
        node_attrs["exposure_count"] = 0
        directed_graph.add_node(persona.agent_id, **node_attrs)

    for u_idx, v_idx in base_graph.edges():
        agent_u = personas[u_idx]
        agent_v = personas[v_idx]

        # Directional influence weight scaled by receiver's trust_score
        weight_u_to_v = round(float(rng.uniform(0.2, 0.9) * agent_v.trust_score), 4)
        weight_v_to_u = round(float(rng.uniform(0.2, 0.9) * agent_u.trust_score), 4)

        directed_graph.add_edge(agent_u.agent_id, agent_v.agent_id, weight=weight_u_to_v)
        directed_graph.add_edge(agent_v.agent_id, agent_u.agent_id, weight=weight_v_to_u)

    return directed_graph


def summarize_network(graph: nx.DiGraph) -> dict[str, int | float]:
    """Return structural metrics for the simulated contagion network."""
    node_count = graph.number_of_nodes()
    edge_count = graph.number_of_edges()
    avg_degree = round(edge_count / node_count, 4) if node_count > 0 else 0.0
    density = round(float(nx.density(graph)), 4)

    return {
        "nodes": node_count,
        "directed_edges": edge_count,
        "avg_out_degree": avg_degree,
        "density": density,
    }
"""Social network topology builder for multi-agent behavioral contagion."""


import networkx as nx

from data.synthetic_generator import SyntheticPersona


def build_contagion_graph(
    personas: list[SyntheticPersona],
    k_neighbors: int = 4,
    rewire_prob: float = 0.25,
    seed: int = 42,
) -> nx.DiGraph:
    """Construct a directed small-world social network populated with agent personas."""
    num_agents = len(personas)
    if num_agents < 3:
        raise ValueError("Contagion graph requires at least 3 agents.")
    if k_neighbors >= num_agents:
        raise ValueError("k_neighbors must be strictly less than the agent count.")

    rng = np.random.default_rng(seed)
    base_graph = nx.watts_strogatz_graph(
        n=num_agents,
        k=k_neighbors,
        p=rewire_prob,
        seed=seed,
    )

    directed_graph = nx.DiGraph()

    for persona in personas:
        node_attrs = asdict(persona)
        node_attrs["state"] = "CALM"
        node_attrs["exposure_count"] = 0
        directed_graph.add_node(persona.agent_id, **node_attrs)

    for u_idx, v_idx in base_graph.edges():
        agent_u = personas[u_idx]
        agent_v = personas[v_idx]

        # Directional influence weight scaled by receiver's trust_score
        weight_u_to_v = round(float(rng.uniform(0.2, 0.9) * agent_v.trust_score), 4)
        weight_v_to_u = round(float(rng.uniform(0.2, 0.9) * agent_u.trust_score), 4)

        directed_graph.add_edge(agent_u.agent_id, agent_v.agent_id, weight=weight_u_to_v)
        directed_graph.add_edge(agent_v.agent_id, agent_u.agent_id, weight=weight_v_to_u)

    return directed_graph


def get_top_influencers(graph: nx.DiGraph, top_n: int = 5) -> list[tuple[str, float]]:
    """Identify the highest-influence hub agents using weighted out-degree centrality."""
    if top_n < 1:
        raise ValueError("top_n must be at least 1.")

    scores: list[tuple[str, float]] = []
    for node_id in graph.nodes():
        out_weight = sum(
            float(data.get("weight", 0.0))
            for _, _, data in graph.out_edges(node_id, data=True)
        )
        scores.append((str(node_id), round(out_weight, 4)))

    scores.sort(key=lambda item: (-item[1], item[0]))
    return scores[:top_n]


def summarize_network(graph: nx.DiGraph) -> dict[str, int | float]:
    """Return structural metrics for the simulated contagion network."""
    node_count = graph.number_of_nodes()
    edge_count = graph.number_of_edges()
    avg_degree = round(edge_count / node_count, 4) if node_count > 0 else 0.0
    density = round(float(nx.density(graph)), 4)

    return {
        "nodes": node_count,
        "directed_edges": edge_count,
        "avg_out_degree": avg_degree,
        "density": density,
    }