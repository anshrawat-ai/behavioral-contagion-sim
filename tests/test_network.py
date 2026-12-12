"""Unit tests for the NetworkX social contagion graph builder."""

import pytest

from core.network_graph import (
    build_contagion_graph,
    get_top_influencers,
    summarize_network,
)
from data.synthetic_generator import generate_personas


def test_build_contagion_graph_structure() -> None:
    """Verify node attributes, bidirectional edges, and weight bounds."""
    personas = generate_personas(count=12, seed=42)
    graph = build_contagion_graph(personas, k_neighbors=4, rewire_prob=0.2, seed=42)

    assert graph.number_of_nodes() == 12
    assert graph.number_of_edges() == 48

    for _, attrs in graph.nodes(data=True):
        assert attrs["state"] == "CALM"
        assert attrs["exposure_count"] == 0

    for _, _, edge_data in graph.edges(data=True):
        assert 0.0 <= edge_data["weight"] <= 1.0


def test_get_top_influencers_ranking() -> None:
    """Verify influencer ranking returns sorted descending weights."""
    personas = generate_personas(count=15, seed=99)
    graph = build_contagion_graph(personas, k_neighbors=4, seed=99)

    top_3 = get_top_influencers(graph, top_n=3)
    assert len(top_3) == 3
    assert top_3[0][1] >= top_3[1][1] >= top_3[2][1]


def test_summarize_network_and_validation() -> None:
    """Verify summary metrics and invalid input guards."""
    personas = generate_personas(count=10, seed=7)
    graph = build_contagion_graph(personas, k_neighbors=2, seed=7)
    summary = summarize_network(graph)

    assert summary["nodes"] == 10
    assert summary["directed_edges"] == 20
    assert summary["avg_out_degree"] == 2.0

    with pytest.raises(ValueError, match="at least 3"):
        build_contagion_graph(personas[:2])