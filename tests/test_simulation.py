"""Baseline smoke tests for repository setup."""


def test_environment_sanity() -> None:
    """Verify core scientific packages import cleanly."""
    import networkx as nx
    import numpy as np
    import pandas as pd

    graph = nx.erdos_renyi_graph(n=10, p=0.3, seed=42)
    assert graph.number_of_nodes() == 10
    assert np.isclose(0.1 + 0.2, 0.3)
    assert not pd.DataFrame({"a": [1, 2]}).empty