# AI Assignment — Comprehensive Workspace

## Overview

This workspace contains a complete, production-ready codebase for an advanced AI assignment covering four major areas:

| Part | Topic | Directory |
|------|-------|-----------|
| 1 | Adversarial & Monte Carlo Search | `part1_search/` |
| 2 | AI Travel Planner Design | `part2_travel_planner/` |
| 3 | Knowledge Graphs Research | `part3_knowledge_graphs/` |
| 4 | Bayesian Networks | `part4_bayesian_networks/` |

---

## Directory Structure

```
ai_assignment/
│
├── README.md                              ← You are here
│
├── part1_search/
│   ├── __init__.py                        # Package initialiser
│   ├── search_algos.py                    # Minimax, Alpha-Beta, Heuristic AB, MCTS
│   └── test_search.py                     # Unit tests for all four algorithms
│
├── part2_travel_planner/
│   └── architecture_design.md             # System design, architecture, KB schemas
│
├── part3_knowledge_graphs/
│   └── kg_report.md                       # KG concepts, tools comparison, pipeline
│
└── part4_bayesian_networks/
    ├── bayesian_report.md                 # Theoretical foundations & tools evaluation
    └── bayes_implementation.py            # pgmpy / native Python BN implementation
```

---

## Part 1: Search Algorithms

### Algorithms Implemented

1. **Minimax Search** — Vanilla recursive game-tree search
2. **Alpha-Beta Pruning** — Minimax with α-β bounds to prune dominated branches
3. **Heuristic Alpha-Beta** — Depth-limited search with a custom evaluation function
4. **Monte-Carlo Tree Search (MCTS)** — UCT-based selection, expansion, simulation, backpropagation

All algorithms are demonstrated on a **Tic-Tac-Toe** game engine.

### Running the Demo

```bash
cd ai_assignment
python -m part1_search.search_algos
```

**Expected Output:**
```
============================================================
  Adversarial Search Algorithms — Tic-Tac-Toe Demo
============================================================

[Minimax]  Value = 0, Best Move = 0, Nodes Visited = 549946
[Alpha-Beta]  Value = 0, Best Move = 0, Nodes Visited = 29437
[Heuristic AB (d=4)]  Value = 2.00, Best Move = 4, Nodes Visited = 1625
[MCTS (2000 iter)]  Win-Rate = 0.XXX, Best Move = 4

✓  Alpha-Beta visited 520509 fewer nodes than Minimax.
✓  Both returned optimal value = 0 (verified: True)
```

> **Note:** MCTS win-rates and move choices involve randomness and may vary slightly between runs.

### Running the Tests

```bash
# Using unittest
cd ai_assignment
python -m unittest part1_search.test_search -v

# Or using pytest (if installed)
python -m pytest part1_search/test_search.py -v
```

**Key Test Assertions:**
- Alpha-Beta returns the **same optimal value** as Minimax
- Alpha-Beta visits **strictly fewer nodes** (>30% pruning verified)
- Heuristic AB with full depth matches exact Minimax
- MCTS converges toward optimal moves given sufficient iterations
- MCTS finds immediate winning moves and blocks opponent threats

---

## Part 2: AI Travel Planner Architecture

📄 **File:** `part2_travel_planner/architecture_design.md`

A comprehensive system design document covering:
- ASCII architecture diagram (Data Ingestion → KG Fusion → Reasoning → Personalisation API)
- Wine Ontology & Food Recommendation module with SPARQL examples
- Tourist Places & Personalised Tour Plans with CSP-based itinerary generation
- Cost Assessment & Budgeting with dynamic pricing schema
- Technology stack and API contracts

---

## Part 3: Knowledge Graphs Report

📄 **File:** `part3_knowledge_graphs/kg_report.md`

A rigorous academic overview covering:
- Core concepts: nodes, edges, properties, RDF triples, ontologies
- Industry tools comparison: Neo4j (Cypher), Apache Jena (SPARQL), AWS Neptune, Protégé
- 5-step knowledge ingestion pipeline: Extraction → Entity Resolution → Schema Mapping → Storage → Inference

---

## Part 4: Bayesian Networks

### Report

📄 **File:** `part4_bayesian_networks/bayesian_report.md`

Mathematical foundations covering:
- Directed Acyclic Graphs (DAGs) and conditional independence
- Conditional Probability Tables (CPTs) and joint distributions
- Exact & approximate inference algorithms
- Tools evaluation: Netica, GeNIe/SMILE, pgmpy

### Implementation

📄 **File:** `part4_bayesian_networks/bayes_implementation.py`

A Travel/Traffic Delay Diagnosis network with:
- **Nodes:** Weather, Road Construction, Traffic Congestion, Flight Delay
- **Full CPTs** defined for every node
- **Dual implementation:** pgmpy (when available) + native Python fallback

### Running the Bayesian Network

```bash
cd ai_assignment

# With pgmpy installed:
pip install pgmpy
python -m part4_bayesian_networks.bayes_implementation

# Without pgmpy (uses native Python fallback):
python -m part4_bayesian_networks.bayes_implementation
```

**Expected Output (key results):**
```
🔮 PREDICTIVE INFERENCE (Causal Reasoning)
  Query: P(Delay | Weather = Bad)
    Delay = No   →  0.4480
    Delay = Yes  →  0.5520

🔍 DIAGNOSTIC INFERENCE (Abductive Reasoning)
  Query: P(Weather | Delay = Yes)
    Weather = Good  →  0.3356
    Weather = Bad   →  0.6644

🔗 COMBINED EVIDENCE INFERENCE
  Query: P(Delay | Weather=Bad, Construction=Yes)
    Delay = No   →  0.2600
    Delay = Yes  →  0.7400

⚡ INTERCAUSAL REASONING (Explaining Away)
  Query: P(Construction | Traffic=High, Weather=Bad)
    Construction = No   →  0.6575
    Construction = Yes  →  0.3425
```

---

## Prerequisites

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | ≥ 3.8 | All code |
| pgmpy | ≥ 0.1.23 | Bayesian Network (optional — native fallback available) |

### Install Dependencies

```bash
pip install pgmpy    # Optional — for pgmpy-based Bayesian Network inference
```

No other external libraries are required. The search algorithms and native Bayesian Network implementation use only Python standard library modules.

---

## Quick Start — Run Everything

```bash
cd ai_assignment

# 1. Run search algorithm demo
python -m part1_search.search_algos

# 2. Run search algorithm tests
python -m unittest part1_search.test_search -v

# 3. Run Bayesian Network inference
python -m part4_bayesian_networks.bayes_implementation
```

---

## Author

AI Assignment Codebase — Advanced AI: Search, Knowledge Representation & Probabilistic Reasoning
