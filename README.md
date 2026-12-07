# Behavioral Contagion & Game-Theoretic Decision Sandbox

![CI Status](https://github.com/anshrawat-ai/behavioral-contagion-sim/actions/workflows/ci.yml/badge.svg)
![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)

An offline, synthetic **Agent-Based Behavioral Simulation & Probabilistic Decision Engine** built to model how autonomous personas react to systemic stress, asymmetric information, and game-theoretic dilemmas across social networks.

> **Academic & Research Scope:** This repository operates exclusively on procedurally generated synthetic personas inside an isolated sandbox. It contains zero external data scraping, OSINT ingestion, or network surveillance capabilities.

---

## Architecture Overview

1. **Synthetic Graph World (`core/graph_world.py`)**
   - Generates scale-free and small-world social topologies via `NetworkX`.
   - Assigns each node normalized behavioral parameters (`risk_tolerance`, `cooperation_bias`, `stress_level`, `trust_score`) and directional influence weights.
2. **Probabilistic Decision Engine (`core/probability_engine.py`)**
   - Combines **Bayesian belief updating** with **Markov Decision Process (MDP)** utility payoffs to output calibrated action probabilities (`COOPERATE`, `DEFECT`, `PANIC`).
   - Tracks calibration drift and flags **Black Swan / Blind Spot** events where simulated agents defy deterministic predictions.
3. **State-Machine Orchestrator (`core/agent_orchestrator.py`)**
   - Steps through discrete simulation ticks, propagates local shocks across edges, and supports human-in-the-loop counterfactual overrides.
4. **Telemetry War-Room (`dashboard/app.py`)**
   - Interactive `Streamlit` + `Plotly` interface featuring live network stress heatmaps, probability calibration gauges, and tick-by-tick replay controls.

---

## Quickstart

### 1. Clone & Install
```bash
git clone [https://github.com/anshrawat-ai/behavioral-contagion-sim.git](https://github.com/anshrawat-ai/behavioral-contagion-sim.git)
cd behavioral-contagion-sim
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt