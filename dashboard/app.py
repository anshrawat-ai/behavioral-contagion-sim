"""Interactive Streamlit + Plotly dashboard for behavioral-contagion-sim."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import networkx as nx
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from core.batch_runner import run_comparison_matrix
from core.game_theory import assign_network_strategies
from core.interventions import InterventionResult, compare_intervention
from core.network_graph import summarize_network
from core.sensitivity import run_monte_carlo_sweep, summarize_sweep
from core.simulation_runner import SimulationResult, run_simulation
from data.synthetic_generator import get_scenario

st.set_page_config(
    page_title="Behavioral Contagion Simulator",
    page_icon="🕸️",
    layout="wide",
)

@st.cache_data
def cached_comparison_matrix(
    trigger_tick: int,
    strength: float,
    top_k_hubs: int,
    agent_count: int,
    max_ticks: int,
    num_trials: int,
    base_seed: int,
) -> pd.DataFrame:
    """Run and cache the 3x3 cross-scenario intervention matrix."""
    return run_comparison_matrix(
        trigger_tick=trigger_tick,
        strength=strength,
        top_k_hubs=top_k_hubs,
        agent_count=agent_count,
        max_ticks=max_ticks,
        num_trials=num_trials,
        base_seed=base_seed,
    )
@st.cache_data
def cached_simulation(
    scenario_key: str,
    agent_count: int,
    max_ticks: int,
    k_neighbors: int,
    rewire_prob: float,
    seed: int,
) -> tuple[SimulationResult, dict[str, int], dict[str, int | float]]:
    """Run and cache simulation outputs for instant UI slider responsiveness."""
    res = run_simulation(
        scenario_key=scenario_key,
        agent_count=agent_count,
        max_ticks=max_ticks,
        k_neighbors=k_neighbors,
        rewire_prob=rewire_prob,
        seed=seed,
    )
    strategies = assign_network_strategies(res.final_graph, res.scenario)
    stats = summarize_network(res.final_graph)
    return res, strategies, stats


@st.cache_data
def cached_intervention(
    scenario_key: str,
    intervention_type: str,
    trigger_tick: int,
    strength: float,
    top_k_hubs: int,
    agent_count: int,
    max_ticks: int,
    k_neighbors: int,
    rewire_prob: float,
    seed: int,
) -> InterventionResult:
    """Run and cache paired baseline vs. intervened simulations."""
    return compare_intervention(
        scenario_key=scenario_key,
        intervention_type=intervention_type,
        trigger_tick=trigger_tick,
        strength=strength,
        top_k_hubs=top_k_hubs,
        agent_count=agent_count,
        max_ticks=max_ticks,
        k_neighbors=k_neighbors,
        rewire_prob=rewire_prob,
        seed=seed,
    )


@st.cache_data
def cached_sweep(
    scenario_key: str,
    intervention_type: str,
    trigger_tick: int,
    strength: float,
    top_k_hubs: int,
    agent_count: int,
    max_ticks: int,
    k_neighbors: int,
    rewire_prob: float,
    num_trials: int,
    base_seed: int,
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Run and cache multi-seed Monte Carlo sweep results."""
    df = run_monte_carlo_sweep(
        scenario_key=scenario_key,
        intervention_type=intervention_type,
        trigger_tick=trigger_tick,
        strength=strength,
        top_k_hubs=top_k_hubs,
        agent_count=agent_count,
        max_ticks=max_ticks,
        k_neighbors=k_neighbors,
        rewire_prob=rewire_prob,
        num_trials=num_trials,
        base_seed=base_seed,
    )
    return df, summarize_sweep(df)
@st.cache_data
def cached_comparison_matrix(
    trigger_tick: int,
    strength: float,
    top_k_hubs: int,
    agent_count: int,
    max_ticks: int,
    num_trials: int,
    base_seed: int,
) -> pd.DataFrame:
    """Run and cache the 3x3 cross-scenario intervention matrix."""
    return run_comparison_matrix(
        trigger_tick=trigger_tick,
        strength=strength,
        top_k_hubs=top_k_hubs,
        agent_count=agent_count,
        max_ticks=max_ticks,
        num_trials=num_trials,
        base_seed=base_seed,
    )
    


st.title("🕸️ Behavioral Contagion & Strategic Decision Simulator")
st.caption(
    "Offline multi-agent Bayesian belief updating, Watts–Strogatz small-world contagion, "
    "game-theoretic crisis response, intervention testing, and Monte Carlo robustness sweeps."
)

# Sidebar Controls — Base Simulation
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

# Sidebar Controls — Intervention Testing
st.sidebar.divider()
st.sidebar.header("Intervention Testing")
intervention_labels = {
    "none": "None (Baseline Only)",
    "hub_deescalation": "Hub De-escalation",
    "trust_broadcast": "Trust Broadcast",
    "resource_buffer": "Resource Buffer",
}
intervention_type = st.sidebar.selectbox(
    "Counter-Measure Strategy",
    options=list(intervention_labels.keys()),
    format_func=lambda key: intervention_labels[key],
)
trigger_tick = st.sidebar.slider(
    "Intervention Trigger Tick",
    min_value=1,
    max_value=max_ticks,
    value=min(5, max_ticks),
    step=1,
)
strength = st.sidebar.slider("Intervention Strength", min_value=0.10, max_value=1.00, value=0.45, step=0.05)
top_k_hubs = st.sidebar.slider("Top-K Hubs (Hub De-escalation)", min_value=1, max_value=15, value=5, step=1)

# Sidebar Controls — Monte Carlo Sweep
st.sidebar.divider()
st.sidebar.header("Monte Carlo Robustness")
enable_sweep = st.sidebar.checkbox("Enable Robustness Report", value=False)
num_trials = st.sidebar.slider("Number of Seeds (Trials)", min_value=3, max_value=30, value=10, step=1)
show_matrix = st.sidebar.checkbox("Show 3×3 Cross-Scenario Matrix", value=False)

result, strategy_counts, net_stats = cached_simulation(
    scenario_key=scenario_key,
    agent_count=agent_count,
    max_ticks=max_ticks,
    k_neighbors=k_neighbors,
    rewire_prob=rewire_prob,
    seed=int(seed),
)

st.info(
    f"**Active Scenario:** {result.scenario.name} — {result.scenario.description}  \n"
    f"**Patient Zeros (Tick 0):** {', '.join(result.patient_zeros)}"
)

final_row = result.timeline.iloc[-1]
col1, col2, col3, col4 = st.columns(4)
col1.metric("Final Panicked Agents", f"{int(final_row['panicked_count'])} / {agent_count}")
col2.metric("Final Calm Agents", f"{int(final_row['calm_count'])} / {agent_count}")
col3.metric("Terminal Mean Stress", f"{float(final_row['mean_stress']):.3f}")
col4.metric("Network Density", f"{net_stats['density']:.4f}")

st.divider()

# Conditional Intervention Comparison Section
if intervention_type != "none":
    st.subheader(f"Intervention Impact: {intervention_labels[intervention_type]} (Tick {trigger_tick})")
    comp = cached_intervention(
        scenario_key=scenario_key,
        intervention_type=intervention_type,
        trigger_tick=trigger_tick,
        strength=strength,
        top_k_hubs=top_k_hubs,
        agent_count=agent_count,
        max_ticks=max_ticks,
        k_neighbors=k_neighbors,
        rewire_prob=rewire_prob,
        seed=int(seed),
    )

    base_final_panic = int(comp.baseline_timeline.iloc[-1]["panicked_count"])
    int_final_panic = int(comp.intervened_timeline.iloc[-1]["panicked_count"])
    base_final_stress = float(comp.baseline_timeline.iloc[-1]["mean_stress"])
    int_final_stress = float(comp.intervened_timeline.iloc[-1]["mean_stress"])

    m1, m2, m3 = st.columns(3)
    m1.metric(
        "Terminal Panicked (Intervened)",
        f"{int_final_panic} / {agent_count}",
        delta=f"{int_final_panic - base_final_panic} vs baseline",
        delta_color="inverse",
    )
    m2.metric(
        "Terminal Mean Stress (Intervened)",
        f"{int_final_stress:.3f}",
        delta=f"{int_final_stress - base_final_stress:+.3f} vs baseline",
        delta_color="inverse",
    )
    m3.metric("Targeted Nodes", f"{len(comp.targeted_nodes)} / {agent_count}")

    fig_comp = go.Figure()
    fig_comp.add_trace(
        go.Scatter(
            x=comp.baseline_timeline["tick"],
            y=comp.baseline_timeline["panicked_count"],
            mode="lines+markers",
            name="Baseline Panicked",
            line={"color": "#EF4444", "dash": "dash"},
        )
    )
    fig_comp.add_trace(
        go.Scatter(
            x=comp.intervened_timeline["tick"],
            y=comp.intervened_timeline["panicked_count"],
            mode="lines+markers",
            name="Intervened Panicked",
            line={"color": "#22C55E", "width": 3},
        )
    )
    fig_comp.add_vline(
        x=trigger_tick,
        line_dash="dot",
        line_color="#3B82F6",
        annotation_text=f"Intervention (Tick {trigger_tick})",
    )
    fig_comp.update_layout(
        xaxis_title="Simulation Tick",
        yaxis_title="Panicked Agent Count",
    )
    st.plotly_chart(fig_comp, use_container_width=True)
    st.divider()

# Conditional Monte Carlo Robustness Report Section
if enable_sweep:
    active_intervention = intervention_type if intervention_type != "none" else "hub_deescalation"
    st.subheader(
        f"Monte Carlo Robustness Report ({num_trials} Seeds) — {intervention_labels[active_intervention]}"
    )
    sweep_df, sweep_summary = cached_sweep(
        scenario_key=scenario_key,
        intervention_type=active_intervention,
        trigger_tick=trigger_tick,
        strength=strength,
        top_k_hubs=top_k_hubs,
        agent_count=agent_count,
        max_ticks=max_ticks,
        k_neighbors=k_neighbors,
        rewire_prob=rewire_prob,
        num_trials=num_trials,
        base_seed=int(seed),
    )

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Mean Baseline Panicked", f"{sweep_summary['mean_baseline_panicked']:.2f}")
    s2.metric("Mean Intervened Panicked", f"{sweep_summary['mean_intervened_panicked']:.2f}")
    s3.metric(
        "Mean Panicked Prevented",
        f"{sweep_summary['mean_panicked_prevented']:.2f}",
        delta=f"±{sweep_summary['std_panicked_prevented']:.2f} std",
        delta_color="off",
    )
    s4.metric("Mean Stress Reduction", f"{sweep_summary['mean_stress_reduction']:.4f}")

    fig_sweep = px.bar(
        sweep_df,
        x="seed",
        y=["baseline_panicked", "intervened_panicked"],
        barmode="group",
        color_discrete_map={
            "baseline_panicked": "#EF4444",
            "intervened_panicked": "#22C55E",
        },
        labels={"value": "Terminal Panicked Agents", "seed": "Random Seed", "variable": "Run"},
    )
    st.plotly_chart(fig_sweep, use_container_width=True)

    st.download_button(
        label="Download Monte Carlo Sweep (CSV)",
        data=sweep_df.to_csv(index=False).encode("utf-8"),
        file_name=f"sweep_{scenario_key}_{active_intervention}_{num_trials}trials.csv",
        mime="text/csv",
    )
    st.divider()

left_chart, right_chart = st.columns([3, 2])
# Conditional Cross-Scenario Comparison Matrix Section
if show_matrix:
    st.subheader("3×3 Cross-Scenario Intervention Heatmap")
    matrix_df = cached_comparison_matrix(
        trigger_tick=trigger_tick,
        strength=strength,
        top_k_hubs=top_k_hubs,
        agent_count=agent_count,
        max_ticks=max_ticks,
        num_trials=min(num_trials, 5),
        base_seed=int(seed),
    )

    pivot_df = matrix_df.pivot(
        index="scenario",
        columns="intervention",
        values="mean_panicked_prevented",
    )
    fig_heat = px.imshow(
        pivot_df,
        text_auto=".2f",
        color_continuous_scale="Viridis",
        labels={
            "x": "Intervention",
            "y": "Crisis Scenario",
            "color": "Panicked Prevented",
        },
        aspect="auto",
    )
    st.plotly_chart(fig_heat, use_container_width=True)
    st.dataframe(matrix_df, use_container_width=True, hide_index=True)
    st.divider()

with left_chart:
    st.subheader("Contagion State Trajectory Over Time")
    melted_df = result.timeline.melt(
        id_vars=["tick"],
        value_vars=["calm_count", "alert_count", "panicked_count"],
        var_name="State",
        value_name="Agents",
    )
    melted_df["State"] = melted_df["State"].map(
        {"calm_count": "CALM", "alert_count": "ALERT", "panicked_count": "PANICKED"}
    )
    fig_timeline = px.line(
        melted_df,
        x="tick",
        y="Agents",
        color="State",
        color_discrete_map={"CALM": "#22C55E", "ALERT": "#F59E0B", "PANICKED": "#EF4444"},
        markers=True,
    )
    fig_timeline.update_layout(xaxis_title="Simulation Tick", yaxis_title="Agent Count")
    st.plotly_chart(fig_timeline, use_container_width=True)

with right_chart:
    st.subheader("Terminal Best-Response Strategies")
    strategy_df = pd.DataFrame(
        {"Strategy": list(strategy_counts.keys()), "Agents": list(strategy_counts.values())}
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
    fig_strategy.update_layout(showlegend=False)
    st.plotly_chart(fig_strategy, use_container_width=True)

st.divider()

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
        line={"width": 0.6, "color": "#6B7280"},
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
        marker={"size": 12, "color": node_colors, "line": {"width": 1.2, "color": "#FFFFFF"}},
    )

    fig_net = go.Figure(data=[edge_trace, node_trace])
    fig_net.update_layout(
        showlegend=False,
        margin={"l": 10, "r": 10, "t": 10, "b": 10},
        xaxis={"showgrid": False, "zeroline": False, "showticklabels": False},
        yaxis={"showgrid": False, "zeroline": False, "showticklabels": False},
    )
    st.plotly_chart(fig_net, use_container_width=True)

with hub_col:
    st.subheader("Top Weighted Influencer Hubs")
    hub_df = pd.DataFrame(result.top_influencers, columns=["Agent ID", "Weighted Out-Degree"])
    st.dataframe(hub_df, use_container_width=True, hide_index=True)

    st.subheader("Raw Telemetry Preview (Last 5 Ticks)")
    st.dataframe(result.timeline.tail(5), use_container_width=True, hide_index=True)