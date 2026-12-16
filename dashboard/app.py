"""Interactive Streamlit + Plotly dashboard for behavioral-contagion-sim."""

import sys
from pathlib import Path

# Ensure repository root is importable when launched via `streamlit run dashboard/app.py`
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import networkx as nx
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from core.game_theory import assign_network_strategies
from core.network_graph import summarize_network
from core.simulation_runner import run_simulation
from data.synthetic_generator import get_scenario

st.set_page_config(
    page_title="Behavioral Contagion Simulator",
    page_icon="🕸️",
    layout="wide",
)

# High-contrast Charcoal, Sand, and Electric Blue theme styling
st.markdown(
    """
    <style>
    .stApp {
        background-color: #121417;
        color: #E8E4D9;
    }
    h1, h2, h3 {
        color: #3B82F6 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🕸️ Behavioral Contagion & Strategic Decision Simulator")
st.caption(
    "Offline multi-agent Bayesian belief updating, Watts–Strogatz small-world contagion, "
    "and game-theoretic crisis response modeling."
)

# Sidebar Controls
st.sidebar.header("Simulation Parameters")
scenario_keys = ["rumor_contagion", "resource_scarcity", "trust_collapse"]
scenario_key = st.sidebar.selectbox(
    "Crisis Scenario Preset",
    options=scenario_keys,
    format_func=lambda key: f"{get_scenario(key).name} ({key})",
)
agent_count = st.sidebar.slider("Population Size (Agents)", min_value=15, max_value=150, value=50, step=5)
max_ticks = st.sidebar.slider("Simulation Ticks", min_value=5, max_value=60, value=25, step=5)
k_neighbors = st.sidebar.slider("Initial Neighbors (k)", min_value=2, max_value=10, value=4, step=2)
rewire_prob = st.sidebar.slider("Small-World Rewire Probability", min_value=0.05, max_value=0.80, value=0.25, step=0.05)
seed = st.sidebar.number_input("Deterministic Random Seed", min_value=1, max_value=9999, value=42, step=1)

# Run Simulation & Assign Final Game-Theoretic Strategies
result = run_simulation(
    scenario_key=scenario_key,
    agent_count=agent_count,
    max_ticks=max_ticks,
    k_neighbors=k_neighbors,
    rewire_prob=rewire_prob,
    seed=int(seed),
)
strategy_counts = assign_network_strategies(result.final_graph, result.scenario)
net_stats = summarize_network(result.final_graph)

# Scenario Summary Banner
st.info(
    f"**Active Scenario:** {result.scenario.name} — {result.scenario.description}  \n"
    f"**Patient Zeros (Tick 0):** {', '.join(result.patient_zeros)}"
)

# Top KPI Row
final_row = result.timeline.iloc[-1]
col1, col2, col3, col4 = st.columns(4)
col1.metric("Final Panicked Agents", f"{int(final_row['panicked_count'])} / {agent_count}")
col2.metric("Final Calm Agents", f"{int(final_row['calm_count'])} / {agent_count}")
col3.metric("Terminal Mean Stress", f"{float(final_row['mean_stress']):.3f}")
col4.metric("Network Density", f"{net_stats['density']:.4f}")

st.divider()

# Row 1: Contagion Trajectory & Game-Theoretic Strategy Breakdown
left_chart, right_chart = st.columns([3, 2])

with left_chart:
    st.subheader("Contagion State Trajectory Over Time")
    melted_df = result.timeline.melt(
        id_vars=["tick"],
        value_vars=["calm_count", "alert_count", "panicked_count"],
        var_name="State",
        value_name="Agents",
    )
    state_labels = {
        "calm_count": "CALM",
        "alert_count": "ALERT",
        "panicked_count": "PANICKED",
    }
    melted_df["State"] = melted_df["State"].map(state_labels)

    fig_timeline = px.line(
        melted_df,
        x="tick",
        y="Agents",
        color="State",
        color_discrete_map={
            "CALM": "#22C55E",
            "ALERT": "#F59E0B",
            "PANICKED": "#EF4444",
        },
        markers=True,
    )
    fig_timeline.update_layout(
        paper_bgcolor="#181B20",
        plot_bgcolor="#181B20",
        font_color="#E8E4D9",
        xaxis_title="Simulation Tick",
        yaxis_title="Agent Count",
    )
    st.plotly_chart(fig_timeline, use_container_width=True)

with right_chart:
    st.subheader("Terminal Best-Response Strategies")
    strategy_df = pd.DataFrame(
        {
            "Strategy": list(strategy_counts.keys()),
            "Agents": list(strategy_counts.values()),
        }
    )
    fig_strategy = px.bar(
        strategy_df,
        x="Strategy",
        y="Agents",
        color="Strategy",
        color_discrete_map={
            "COOPERATE": "#3B82F6",
            "DEFECT_HOARD": "#F59E0B",
            "PANIC_FLEE": "#EF4444",
        },
    )
    fig_strategy.update_layout(
        paper_bgcolor="#181B20",
        plot_bgcolor="#181B20",
        font_color="#E8E4D9",
        showlegend=False,
    )
    st.plotly_chart(fig_strategy, use_container_width=True)

st.divider()

# Row 2: Interactive Social Network Topology & Top Influencer Hubs
net_col, hub_col = st.columns([3, 2])

with net_col:
    st.subheader("Terminal Network State Topology")
    pos = nx.spring_layout(result.final_graph, seed=int(seed))

    edge_x: list[float | None] = []
    edge_y: list[float | None] = []
    for u, v in result.final_graph.edges():
        x0, y0 = pos[u]
        x1, y1 = pos[v]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        line={"width": 0.6, "color": "#4B5563"},
        hoverinfo="none",
        mode="lines",
    )

    state_colors = {"CALM": "#22C55E", "ALERT": "#F59E0B", "PANICKED": "#EF4444"}
    node_x = [pos[n][0] for n in result.final_graph.nodes()]
    node_y = [pos[n][1] for n in result.final_graph.nodes()]
    node_colors = [state_colors[result.final_graph.nodes[n]["state"]] for n in result.final_graph.nodes()]
    node_text = [
        f"{n} ({result.final_graph.nodes[n]['archetype']})<br>"
        f"State: {result.final_graph.nodes[n]['state']} | "
        f"Strategy: {result.final_graph.nodes[n]['strategy']}<br>"
        f"Stress: {result.final_graph.nodes[n]['stress_level']:.2f} | "
        f"Trust: {result.final_graph.nodes[n]['trust_score']:.2f}"
        for n in result.final_graph.nodes()
    ]

    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers",
        hoverinfo="text",
        text=node_text,
        marker={
            "size": 12,
            "color": node_colors,
            "line": {"width": 1.2, "color": "#E8E4D9"},
        },
    )

    fig_net = go.Figure(data=[edge_trace, node_trace])
    fig_net.update_layout(
        paper_bgcolor="#181B20",
        plot_bgcolor="#181B20",
        font_color="#E8E4D9",
        showlegend=False,
        margin={"l": 10, "r": 10, "t": 10, "b": 10},
        xaxis={"showgrid": False, "zeroline": False, "showticklabels": False},
        yaxis={"showgrid": False, "zeroline": False, "showticklabels": False},
    )
    st.plotly_chart(fig_net, use_container_width=True)

with hub_col:
    st.subheader("Top Weighted Influencer Hubs")
    hub_df = pd.DataFrame(
        result.top_influencers,
        columns=["Agent ID", "Weighted Out-Degree"],
    )
    st.dataframe(hub_df, use_container_width=True, hide_index=True)

    st.subheader("Raw Telemetry Preview (Last 5 Ticks)")
    st.dataframe(result.timeline.tail(5), use_container_width=True, hide_index=True)