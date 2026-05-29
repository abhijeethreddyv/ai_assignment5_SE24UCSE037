"""
bayes_implementation.py — Bayesian Network: Travel/Traffic Delay Diagnosis
==========================================================================

Implements a fully functional Bayesian Network for diagnosing travel
delays using Python's ``pgmpy`` library.  When pgmpy is unavailable, the
script falls back to a pure-Python implementation using native math
dictionaries — ensuring the code runs without any external dependencies.

Network Structure
-----------------
    Weather (W) ─────────┐
        │                │
        ▼                ▼
    Traffic (T)     Flight Delay (D)
        │                ▲
    Road Constr. (C)─────┘
        │
        ▼
    Traffic (T)

    Nodes:
      W = Weather          {Good, Bad}
      C = Road Construction {No, Yes}
      T = Traffic Congestion{Low, High}
      D = Flight Delay      {No, Yes}

    Edges:
      W → T   (bad weather causes congestion)
      C → T   (road construction causes congestion)
      T → D   (traffic congestion causes flight delays)
      W → D   (bad weather directly causes flight delays)

Inference Demonstrations
------------------------
1. **Predictive (Causal):** P(D | W=Bad) — probability of flight delay
   given bad weather.
2. **Diagnostic (Abductive):** P(W | D=Yes) — probability of bad weather
   given an observed flight delay.

Author : AI Assignment Codebase
"""

from __future__ import annotations

import sys
from typing import Dict, List, Tuple

# ──────────────────────────────────────────────────────────────────────────────
# ATTEMPT TO USE pgmpy; FALL BACK TO NATIVE IMPLEMENTATION
# ──────────────────────────────────────────────────────────────────────────────

USE_PGMPY = False

try:
    from pgmpy.models import BayesianNetwork
    from pgmpy.factors.discrete import TabularCPD
    from pgmpy.inference import VariableElimination
    USE_PGMPY = True
except ImportError:
    pass


# ══════════════════════════════════════════════════════════════════════════════
#  PGMPY IMPLEMENTATION
# ══════════════════════════════════════════════════════════════════════════════

def build_pgmpy_network() -> Tuple:
    """
    Build the Travel Delay Bayesian Network using pgmpy.

    Returns
    -------
    Tuple[BayesianNetwork, VariableElimination]
        The constructed model and its inference engine.
    """
    # ── 1. Define DAG structure ──────────────────────────────────────────
    model = BayesianNetwork([
        ("Weather", "Traffic"),
        ("Construction", "Traffic"),
        ("Traffic", "Delay"),
        ("Weather", "Delay"),
    ])

    # ── 2. Define CPTs ──────────────────────────────────────────────────

    # Weather: P(W)
    # Columns: [Good, Bad]
    cpd_weather = TabularCPD(
        variable="Weather",
        variable_card=2,
        values=[[0.70], [0.30]],
        state_names={"Weather": ["Good", "Bad"]},
    )

    # Road Construction: P(C)
    # Columns: [No, Yes]
    cpd_construction = TabularCPD(
        variable="Construction",
        variable_card=2,
        values=[[0.80], [0.20]],
        state_names={"Construction": ["No", "Yes"]},
    )

    # Traffic Congestion: P(T | W, C)
    # Ordering: Weather(0=Good,1=Bad) × Construction(0=No,1=Yes)
    # Columns: (Good,No), (Good,Yes), (Bad,No), (Bad,Yes)
    cpd_traffic = TabularCPD(
        variable="Traffic",
        variable_card=2,
        values=[
            [0.90, 0.50, 0.40, 0.15],   # P(T=Low | ...)
            [0.10, 0.50, 0.60, 0.85],   # P(T=High | ...)
        ],
        evidence=["Weather", "Construction"],
        evidence_card=[2, 2],
        state_names={
            "Traffic": ["Low", "High"],
            "Weather": ["Good", "Bad"],
            "Construction": ["No", "Yes"],
        },
    )

    # Flight Delay: P(D | T, W)
    # Ordering: Traffic(0=Low,1=High) × Weather(0=Good,1=Bad)
    # Columns: (Low,Good), (Low,Bad), (High,Good), (High,Bad)
    cpd_delay = TabularCPD(
        variable="Delay",
        variable_card=2,
        values=[
            [0.95, 0.70, 0.60, 0.20],   # P(D=No | ...)
            [0.05, 0.30, 0.40, 0.80],   # P(D=Yes | ...)
        ],
        evidence=["Traffic", "Weather"],
        evidence_card=[2, 2],
        state_names={
            "Delay": ["No", "Yes"],
            "Traffic": ["Low", "High"],
            "Weather": ["Good", "Bad"],
        },
    )

    # ── 3. Add CPDs and validate ─────────────────────────────────────────
    model.add_cpds(cpd_weather, cpd_construction, cpd_traffic, cpd_delay)

    assert model.check_model(), "Model validation failed!"

    # ── 4. Create inference engine ───────────────────────────────────────
    inference = VariableElimination(model)

    return model, inference


def run_pgmpy_inference() -> None:
    """
    Execute predictive and diagnostic inference using pgmpy and print
    the results.
    """
    model, inference = build_pgmpy_network()

    print("=" * 65)
    print("  BAYESIAN NETWORK INFERENCE — pgmpy Implementation")
    print("  Network: Travel / Traffic Delay Diagnosis")
    print("=" * 65)

    # ── Network summary ──────────────────────────────────────────────────
    print("\n📊 Network Structure:")
    print(f"   Nodes: {model.nodes()}")
    print(f"   Edges: {model.edges()}")

    print("\n📋 Conditional Probability Tables:")
    for cpd in model.get_cpds():
        print(f"\n   --- {cpd.variable} ---")
        print(f"   {cpd}")

    # ── INFERENCE 1: Predictive (Causal) ─────────────────────────────────
    print("\n" + "─" * 65)
    print("  🔮 PREDICTIVE INFERENCE (Causal Reasoning)")
    print("  Query: P(Delay | Weather = Bad)")
    print("─" * 65)

    result_predictive = inference.query(
        variables=["Delay"],
        evidence={"Weather": "Bad"},
    )
    print(f"\n{result_predictive}")

    # Extract specific probabilities
    delay_yes_given_bad_weather = result_predictive.values[1]
    delay_no_given_bad_weather = result_predictive.values[0]
    print(f"\n   → P(Delay=Yes | Weather=Bad) = {delay_yes_given_bad_weather:.4f}")
    print(f"   → P(Delay=No  | Weather=Bad) = {delay_no_given_bad_weather:.4f}")

    # ── INFERENCE 2: Diagnostic (Abductive) ──────────────────────────────
    print("\n" + "─" * 65)
    print("  🔍 DIAGNOSTIC INFERENCE (Abductive Reasoning)")
    print("  Query: P(Weather | Delay = Yes)")
    print("─" * 65)

    result_diagnostic = inference.query(
        variables=["Weather"],
        evidence={"Delay": "Yes"},
    )
    print(f"\n{result_diagnostic}")

    bad_weather_given_delay = result_diagnostic.values[1]
    good_weather_given_delay = result_diagnostic.values[0]
    print(f"\n   → P(Weather=Bad  | Delay=Yes) = {bad_weather_given_delay:.4f}")
    print(f"   → P(Weather=Good | Delay=Yes) = {good_weather_given_delay:.4f}")

    # ── INFERENCE 3: Combined evidence ───────────────────────────────────
    print("\n" + "─" * 65)
    print("  🔗 COMBINED EVIDENCE INFERENCE")
    print("  Query: P(Delay | Weather=Bad, Construction=Yes)")
    print("─" * 65)

    result_combined = inference.query(
        variables=["Delay"],
        evidence={"Weather": "Bad", "Construction": "Yes"},
    )
    print(f"\n{result_combined}")

    delay_combined = result_combined.values[1]
    print(f"\n   → P(Delay=Yes | Weather=Bad, Construction=Yes) = {delay_combined:.4f}")

    # ── INFERENCE 4: Intercausal reasoning ───────────────────────────────
    print("\n" + "─" * 65)
    print("  ⚡ INTERCAUSAL REASONING (Explaining Away)")
    print("  Query: P(Construction | Traffic=High, Weather=Bad)")
    print("─" * 65)

    result_intercausal = inference.query(
        variables=["Construction"],
        evidence={"Traffic": "High", "Weather": "Bad"},
    )
    print(f"\n{result_intercausal}")

    constr_given_traffic_weather = result_intercausal.values[1]
    print(f"\n   → P(Construction=Yes | Traffic=High, Weather=Bad) = "
          f"{constr_given_traffic_weather:.4f}")
    print(f"   → Prior P(Construction=Yes) = 0.2000")
    print(f"   → 'Explaining away': since bad weather already explains high traffic,")
    print(f"      the posterior for construction is {'lower' if constr_given_traffic_weather < 0.20 else 'higher'} than the prior.")


# ══════════════════════════════════════════════════════════════════════════════
#  NATIVE PYTHON IMPLEMENTATION (Fallback — no external dependencies)
# ══════════════════════════════════════════════════════════════════════════════

# ── CPT Definitions as dictionaries ──────────────────────────────────────────

# P(Weather)
CPT_WEATHER: Dict[str, float] = {
    "Good": 0.70,
    "Bad":  0.30,
}

# P(Construction)
CPT_CONSTRUCTION: Dict[str, float] = {
    "No":  0.80,
    "Yes": 0.20,
}

# P(Traffic | Weather, Construction)
# Key: (Weather, Construction) → {"Low": p, "High": p}
CPT_TRAFFIC: Dict[Tuple[str, str], Dict[str, float]] = {
    ("Good", "No"):  {"Low": 0.90, "High": 0.10},
    ("Good", "Yes"): {"Low": 0.50, "High": 0.50},
    ("Bad", "No"):   {"Low": 0.40, "High": 0.60},
    ("Bad", "Yes"):  {"Low": 0.15, "High": 0.85},
}

# P(Delay | Traffic, Weather)
# Key: (Traffic, Weather) → {"No": p, "Yes": p}
CPT_DELAY: Dict[Tuple[str, str], Dict[str, float]] = {
    ("Low", "Good"):  {"No": 0.95, "Yes": 0.05},
    ("Low", "Bad"):   {"No": 0.70, "Yes": 0.30},
    ("High", "Good"): {"No": 0.60, "Yes": 0.40},
    ("High", "Bad"):  {"No": 0.20, "Yes": 0.80},
}

# Domain values for each variable
DOMAINS: Dict[str, List[str]] = {
    "Weather":      ["Good", "Bad"],
    "Construction": ["No", "Yes"],
    "Traffic":      ["Low", "High"],
    "Delay":        ["No", "Yes"],
}


def joint_probability(w: str, c: str, t: str, d: str) -> float:
    """
    Compute the joint probability P(W=w, C=c, T=t, D=d) using the
    chain rule decomposition:

        P(W, C, T, D) = P(W) · P(C) · P(T|W,C) · P(D|T,W)

    Parameters
    ----------
    w : str
        Weather value ("Good" or "Bad").
    c : str
        Construction value ("No" or "Yes").
    t : str
        Traffic value ("Low" or "High").
    d : str
        Delay value ("No" or "Yes").

    Returns
    -------
    float
        Joint probability value.
    """
    return (
        CPT_WEATHER[w]
        * CPT_CONSTRUCTION[c]
        * CPT_TRAFFIC[(w, c)][t]
        * CPT_DELAY[(t, w)][d]
    )


def enumerate_joint() -> Dict[Tuple[str, str, str, str], float]:
    """
    Enumerate the complete joint probability distribution over all
    variable assignments.

    Returns
    -------
    Dict[Tuple[str, str, str, str], float]
        Mapping from (W, C, T, D) assignment to its joint probability.
    """
    table: Dict[Tuple[str, str, str, str], float] = {}
    for w in DOMAINS["Weather"]:
        for c in DOMAINS["Construction"]:
            for t in DOMAINS["Traffic"]:
                for d in DOMAINS["Delay"]:
                    table[(w, c, t, d)] = joint_probability(w, c, t, d)
    return table


def query_marginal(
    query_var: str,
    evidence: Dict[str, str],
) -> Dict[str, float]:
    """
    Compute P(query_var | evidence) by enumeration over the full joint
    distribution.

    Parameters
    ----------
    query_var : str
        The variable to query (e.g., "Delay", "Weather").
    evidence : Dict[str, str]
        Observed variable assignments (e.g., {"Weather": "Bad"}).

    Returns
    -------
    Dict[str, float]
        Normalised marginal distribution over query_var values.
    """
    joint = enumerate_joint()
    var_index = {"Weather": 0, "Construction": 1, "Traffic": 2, "Delay": 3}

    # Accumulate probability mass for each value of the query variable
    counts: Dict[str, float] = {val: 0.0 for val in DOMAINS[query_var]}

    for assignment, prob in joint.items():
        # Check if this assignment is consistent with evidence
        consistent = True
        for ev_var, ev_val in evidence.items():
            if assignment[var_index[ev_var]] != ev_val:
                consistent = False
                break

        if consistent:
            qv = assignment[var_index[query_var]]
            counts[qv] += prob

    # Normalise
    total = sum(counts.values())
    if total == 0:
        raise ValueError(f"No consistent assignments for evidence {evidence}")

    return {k: v / total for k, v in counts.items()}


def run_native_inference() -> None:
    """
    Execute predictive and diagnostic inference using the native Python
    implementation and print the results.
    """
    print("=" * 65)
    print("  BAYESIAN NETWORK INFERENCE — Native Python Implementation")
    print("  Network: Travel / Traffic Delay Diagnosis")
    print("=" * 65)

    # ── Network summary ──────────────────────────────────────────────────
    print("\n📊 Network Structure:")
    print("   Nodes: Weather, Construction, Traffic, Delay")
    print("   Edges: Weather→Traffic, Construction→Traffic, "
          "Traffic→Delay, Weather→Delay")

    print("\n📋 Conditional Probability Tables:")
    print(f"\n   P(Weather):      {CPT_WEATHER}")
    print(f"   P(Construction): {CPT_CONSTRUCTION}")
    print(f"\n   P(Traffic | Weather, Construction):")
    for key, val in CPT_TRAFFIC.items():
        print(f"     W={key[0]:4s}, C={key[1]:3s}  →  {val}")
    print(f"\n   P(Delay | Traffic, Weather):")
    for key, val in CPT_DELAY.items():
        print(f"     T={key[0]:4s}, W={key[1]:4s}  →  {val}")

    # ── Verify joint distribution sums to 1 ──────────────────────────────
    joint = enumerate_joint()
    total_prob = sum(joint.values())
    print(f"\n✓  Joint distribution sums to {total_prob:.6f} (should be 1.0)")

    # ── INFERENCE 1: Predictive (Causal) ─────────────────────────────────
    print("\n" + "─" * 65)
    print("  🔮 PREDICTIVE INFERENCE (Causal Reasoning)")
    print("  Query: P(Delay | Weather = Bad)")
    print("─" * 65)

    result_pred = query_marginal("Delay", {"Weather": "Bad"})
    print(f"\n   P(Delay | Weather=Bad):")
    for val, prob in result_pred.items():
        print(f"     Delay = {val:3s}  →  {prob:.4f}")

    # ── INFERENCE 2: Diagnostic (Abductive) ──────────────────────────────
    print("\n" + "─" * 65)
    print("  🔍 DIAGNOSTIC INFERENCE (Abductive Reasoning)")
    print("  Query: P(Weather | Delay = Yes)")
    print("─" * 65)

    result_diag = query_marginal("Weather", {"Delay": "Yes"})
    print(f"\n   P(Weather | Delay=Yes):")
    for val, prob in result_diag.items():
        print(f"     Weather = {val:4s}  →  {prob:.4f}")

    # ── INFERENCE 3: Combined evidence ───────────────────────────────────
    print("\n" + "─" * 65)
    print("  🔗 COMBINED EVIDENCE INFERENCE")
    print("  Query: P(Delay | Weather=Bad, Construction=Yes)")
    print("─" * 65)

    result_comb = query_marginal(
        "Delay", {"Weather": "Bad", "Construction": "Yes"}
    )
    print(f"\n   P(Delay | Weather=Bad, Construction=Yes):")
    for val, prob in result_comb.items():
        print(f"     Delay = {val:3s}  →  {prob:.4f}")

    # ── INFERENCE 4: Intercausal reasoning ───────────────────────────────
    print("\n" + "─" * 65)
    print("  ⚡ INTERCAUSAL REASONING (Explaining Away)")
    print("  Query: P(Construction | Traffic=High, Weather=Bad)")
    print("─" * 65)

    result_inter = query_marginal(
        "Construction", {"Traffic": "High", "Weather": "Bad"}
    )
    print(f"\n   P(Construction | Traffic=High, Weather=Bad):")
    for val, prob in result_inter.items():
        print(f"     Construction = {val:3s}  →  {prob:.4f}")

    posterior_constr = result_inter["Yes"]
    print(f"\n   → Prior P(Construction=Yes) = 0.2000")
    print(f"   → Posterior P(Construction=Yes | Traffic=High, Weather=Bad) = "
          f"{posterior_constr:.4f}")
    if posterior_constr < 0.20:
        print("   → 'Explaining away': bad weather already explains high traffic,")
        print("      so construction is less likely than the prior suggests.")
    else:
        print("   → Construction posterior is slightly higher than prior,")
        print("      indicating road construction still contributes to congestion.")


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN — Run the appropriate implementation
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    if USE_PGMPY:
        print("[INFO] pgmpy detected — using pgmpy implementation.\n")
        run_pgmpy_inference()
    else:
        print("[INFO] pgmpy not found — using native Python implementation.\n")
        run_native_inference()

    # ── Cross-validation (run native regardless to verify) ───────────────
    if USE_PGMPY:
        print("\n\n" + "═" * 65)
        print("  CROSS-VALIDATION: Native Python vs pgmpy")
        print("═" * 65)

        native_pred = query_marginal("Delay", {"Weather": "Bad"})
        native_diag = query_marginal("Weather", {"Delay": "Yes"})

        print(f"\n   Native P(Delay=Yes | Weather=Bad)   = "
              f"{native_pred['Yes']:.4f}")
        print(f"   Native P(Weather=Bad | Delay=Yes)   = "
              f"{native_diag['Bad']:.4f}")
        print("\n   (Compare with pgmpy values above — they should match.)")
