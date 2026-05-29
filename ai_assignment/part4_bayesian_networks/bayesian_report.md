# Bayesian Networks — Theoretical Foundations & Tools Evaluation

## 1. Introduction

A **Bayesian Network (BN)**, also known as a *Belief Network* or *Bayes Net*, is a probabilistic graphical model that represents a set of random variables and their conditional dependencies via a **Directed Acyclic Graph (DAG)**. Bayesian Networks combine graph theory with probability theory to enable compact representation of joint probability distributions, efficient probabilistic inference, and principled reasoning under uncertainty.

This report covers the mathematical foundations, inference algorithms, and an evaluation of standard industry tools for constructing and querying Bayesian Networks.

---

## 2. Mathematical Foundations

### 2.1 Directed Acyclic Graphs (DAGs)

A Bayesian Network's qualitative structure is defined by a **DAG** $G = (V, E)$ where:

- **$V$** = set of nodes, each representing a random variable ($X_1, X_2, \ldots, X_n$)
- **$E$** = set of directed edges, where an edge $X_i \rightarrow X_j$ indicates that $X_i$ is a **parent** of $X_j$ (i.e., $X_j$ is conditionally dependent on $X_i$)
- **Acyclicity constraint**: No directed path from any node back to itself

**Key Terminology:**

| Term                 | Definition                                                     |
|----------------------|----------------------------------------------------------------|
| **Parent**           | Node $X_i$ such that $X_i \rightarrow X_j$ exists             |
| **Child**            | Node $X_j$ such that $X_i \rightarrow X_j$ exists             |
| **Ancestor**         | Any node on a directed path leading to a given node            |
| **Descendant**       | Any node reachable via a directed path from a given node       |
| **Root node**        | Node with no parents (unconditional probability)               |
| **Leaf node**        | Node with no children                                          |
| **Markov Blanket**   | A node's parents, children, and children's other parents       |

**Example DAG — Travel Delay Diagnosis:**

```
    Weather (W)        Road Construction (C)
       │                      │
       ▼                      ▼
    Traffic Congestion (T) ◄──┘
       │
       ▼
    Flight Delay (D) ◄── Weather (W)
```

In this network:
- Weather and Road Construction are root nodes
- Traffic Congestion depends on both Weather and Road Construction
- Flight Delay depends on Traffic Congestion and Weather

---

### 2.2 Conditional Probability Tables (CPTs)

Each node $X_i$ in a Bayesian Network is associated with a **Conditional Probability Table (CPT)** that quantifies the probabilistic relationship between the node and its parents:

$$P(X_i \mid \text{Parents}(X_i))$$

- For **root nodes** (no parents): the CPT is simply the **prior (marginal) probability** $P(X_i)$.
- For **non-root nodes**: the CPT specifies the probability of each value of $X_i$ for every combination of parent values.

**Example CPTs for the Travel Delay Network:**

**Weather (W)** — Root node:

| W     | P(W)  |
|-------|-------|
| Good  | 0.70  |
| Bad   | 0.30  |

**Road Construction (C)** — Root node:

| C     | P(C)  |
|-------|-------|
| No    | 0.80  |
| Yes   | 0.20  |

**Traffic Congestion (T)** — depends on W and C:

| W    | C   | P(T=High) | P(T=Low) |
|------|-----|-----------|----------|
| Good | No  | 0.10      | 0.90     |
| Good | Yes | 0.50      | 0.50     |
| Bad  | No  | 0.60      | 0.40     |
| Bad  | Yes | 0.85      | 0.15     |

**Flight Delay (D)** — depends on T and W:

| T    | W    | P(D=Yes) | P(D=No) |
|------|------|----------|---------|
| Low  | Good | 0.05     | 0.95    |
| Low  | Bad  | 0.30     | 0.70    |
| High | Good | 0.40     | 0.60    |
| High | Bad  | 0.80     | 0.20    |

---

### 2.3 Joint Probability Distribution

The **chain rule for Bayesian Networks** expresses the full joint probability distribution as a product of conditional probabilities:

$$P(X_1, X_2, \ldots, X_n) = \prod_{i=1}^{n} P(X_i \mid \text{Parents}(X_i))$$

This factorisation is what makes Bayesian Networks computationally efficient. Instead of storing $2^n$ probabilities for $n$ binary variables, the network only requires storing the CPTs, whose size depends on the number of parents per node.

**Space Complexity Comparison:**

| Representation               | Parameters Required (n binary vars)            |
|------------------------------|------------------------------------------------|
| Full Joint Distribution      | $2^n - 1$                                      |
| Bayesian Network (max k parents) | $n \cdot 2^k$ (where $k \ll n$)          |

For the Travel Delay network ($n = 4$, $k \leq 2$):
- Full joint: $2^4 - 1 = 15$ parameters
- BN: $2 + 2 + 4 \cdot 1 + 4 \cdot 1 = 12$ parameters (more efficient, and the savings grow exponentially with $n$)

---

### 2.4 Conditional Independence (d-Separation)

A Bayesian Network encodes **conditional independence** relationships through the concept of **d-separation**:

Given three disjoint sets of nodes $A$, $B$, and $C$ in a DAG, $A$ is **d-separated** from $B$ given $C$ (written $A \perp\!\!\!\perp B \mid C$) if every undirected path between a node in $A$ and a node in $B$ is **blocked** by $C$.

A path is blocked if it contains a node $Z$ such that:

1. **Chain** ($X \rightarrow Z \rightarrow Y$): $Z \in C$ (observed)
2. **Fork** ($X \leftarrow Z \rightarrow Y$): $Z \in C$ (observed)
3. **Collider** ($X \rightarrow Z \leftarrow Y$): $Z \notin C$ and no descendant of $Z$ is in $C$

---

### 2.5 Inference in Bayesian Networks

#### 2.5.1 Exact Inference

**Variable Elimination:** Systematically marginalise out variables by summing over their values. Complexity depends on the **treewidth** of the graph.

$$P(Q \mid E = e) = \alpha \sum_{H} \prod_{i} P(X_i \mid \text{Parents}(X_i))$$

Where:
- $Q$ = query variable(s)
- $E$ = evidence variables (observed)
- $H$ = hidden (unobserved) variables
- $\alpha$ = normalisation constant

**Junction Tree Algorithm:** Transforms the BN into a tree of cliques for efficient message-passing inference. Guarantees exact results.

#### 2.5.2 Approximate Inference

For large networks where exact inference is intractable:

| Method                      | Description                                        |
|-----------------------------|----------------------------------------------------|
| **Rejection Sampling**      | Sample from prior, reject samples inconsistent with evidence |
| **Likelihood Weighting**    | Sample with evidence fixed, weight by likelihood    |
| **Gibbs Sampling (MCMC)**   | Iteratively resample each variable conditioned on its Markov blanket |
| **Loopy Belief Propagation** | Message-passing on graphs with cycles (approximate) |

#### 2.5.3 Types of Reasoning

| Reasoning Type          | Direction              | Example                                         |
|-------------------------|------------------------|-------------------------------------------------|
| **Predictive (Causal)** | Causes → Effects       | P(Delay \| Bad Weather) — predicting downstream effects |
| **Diagnostic (Abductive)** | Effects → Causes    | P(Bad Weather \| Delay observed) — inferring likely causes |
| **Intercausal**         | Between co-causes      | P(Construction \| Delay, Good Weather) — explaining away |

---

## 3. Industry Tools Evaluation

### 3.1 Netica

**Developer:** Norsys Software Corp.

**Overview:** Netica is a commercial desktop application for constructing, visualising, and performing inference on Bayesian Networks and influence diagrams. It is widely used in academic research and industry applications.

**Key Features:**
- Intuitive drag-and-drop GUI for network construction
- Exact inference using junction tree algorithm
- Support for continuous and discrete nodes
- Sensitivity analysis and parameter learning from data
- Decision networks (influence diagrams) for optimal decision-making
- Netica API available for C, Java, and Python integration

**Strengths:**
- Extremely user-friendly interface for non-programmers
- Fast, optimised inference engine (handles thousands of nodes)
- Built-in data learning (EM algorithm for CPT estimation)
- Excellent documentation and case studies

**Limitations:**
- Proprietary, paid licence (free version limited to 15 nodes)
- Desktop-only; no cloud/web deployment
- Limited scripting/automation compared to code-first tools
- Dated UI compared to modern alternatives

**Best For:** Academic research, healthcare decision support, risk analysis, rapid prototyping.

---

### 3.2 GeNIe / SMILE

**Developer:** BayesFusion, LLC (University of Pittsburgh spin-off)

**Overview:** GeNIe is a free graphical development environment for building Bayesian Networks, influence diagrams, and other probabilistic models. SMILE (Structural Modelling, Inference, and Learning Engine) is the underlying C++ reasoning engine, with wrappers for Python, Java, C#, and R.

**Key Features:**
- Rich graphical editor with real-time inference visualisation
- Support for dynamic Bayesian Networks (temporal reasoning)
- Structural learning algorithms (PC, Greedy Hill Climbing, K2)
- Parameter learning from complete and incomplete data (EM)
- SMILE engine supports exact and approximate inference
- Equation-based nodes for complex mathematical relationships

**Strengths:**
- Free for academic use (GeNIe Academic)
- Powerful structural + parameter learning from data
- Dynamic BNs for temporal/sequential modelling
- SMILE engine can be embedded in production applications
- Support for hybrid (continuous + discrete) networks

**Limitations:**
- Commercial licence required for non-academic use
- Learning curve for advanced features
- Less community support compared to open-source alternatives
- Windows-focused (GeNIe GUI); SMILE is cross-platform

**Best For:** Academic research, temporal modelling, production systems requiring an embeddable inference engine.

---

### 3.3 pgmpy (Python Library)

**Developer:** Open-source community (Ankur Ankan et al.)

**Overview:** `pgmpy` is an open-source Python library for working with Probabilistic Graphical Models (PGMs) including Bayesian Networks, Markov Networks, and Dynamic Bayesian Networks.

**Key Features:**
- Programmatic BN construction with full Python API
- Exact inference: Variable Elimination, Belief Propagation
- Approximate inference: Gibbs Sampling, Likelihood Weighting
- Structural learning: Hill Climb, PC, MMHC, Exhaustive Search
- Parameter learning: MLE, Bayesian Estimation (BDeu prior)
- Causal reasoning and do-calculus support
- Integration with pandas DataFrames for data-driven modelling

**Strengths:**
- Free and open-source (MIT licence)
- Seamless integration with Python's data science ecosystem (NumPy, pandas, scikit-learn)
- Ideal for automation, scripting, and reproducible research
- Active development with regular releases
- Supports causal inference and interventional queries
- No GUI dependency — pure code-based workflow

**Limitations:**
- No built-in visualisation (requires matplotlib/networkx for plotting)
- Performance slower than compiled engines (Netica, SMILE) for very large networks
- Documentation could be more comprehensive for advanced features
- Less intuitive for users who prefer graphical interfaces

**Best For:** Python developers, data scientists, automated pipelines, reproducible research, education.

---

### 3.4 Comparative Summary Table

| Feature                  | Netica               | GeNIe / SMILE        | pgmpy                |
|--------------------------|----------------------|-----------------------|-----------------------|
| **Interface**            | GUI (Desktop)        | GUI (Desktop) + API   | Python API only       |
| **Licence**              | Commercial           | Free (Academic)       | MIT (Open Source)     |
| **Inference**            | Exact (Junction Tree)| Exact + Approximate   | Exact + Approximate   |
| **Structural Learning**  | Limited              | PC, K2, Hill Climb    | PC, Hill Climb, MMHC  |
| **Parameter Learning**   | EM, MLE              | EM, MLE               | MLE, Bayesian Est.    |
| **Dynamic BNs**          | No                   | Yes                   | Yes                   |
| **Causal Inference**     | No                   | Limited               | Yes (do-calculus)     |
| **Language/Platform**    | Windows, Mac         | Windows (GUI), Cross-platform (SMILE) | Python (Cross-platform) |
| **Scalability**          | ~10K nodes           | ~50K nodes            | ~5K nodes             |
| **Visualisation**        | Built-in             | Built-in              | External (matplotlib) |
| **Learning Curve**       | Low                  | Medium                | Medium                |
| **Production Ready**     | Yes (via API)        | Yes (SMILE engine)    | Yes (for Python apps) |

---

## 4. Applications of Bayesian Networks

| Domain                | Application                                                      |
|-----------------------|------------------------------------------------------------------|
| **Medical Diagnosis** | Disease diagnosis from symptoms (e.g., QMR-DT network)          |
| **Risk Assessment**   | Financial risk modelling, insurance underwriting                 |
| **Fault Diagnosis**   | Root cause analysis in manufacturing, IT systems                 |
| **Natural Language**   | Spam filtering, sentiment analysis, language models              |
| **Robotics**          | Sensor fusion, localisation, SLAM                                |
| **Bioinformatics**    | Gene regulatory networks, protein interaction modelling          |
| **Legal Reasoning**   | Evidence evaluation, forensic identification                     |
| **Environmental**     | Weather forecasting, ecological modelling                        |

---

## 5. Conclusion

Bayesian Networks provide a mathematically rigorous framework for reasoning under uncertainty. Their ability to compactly represent joint probability distributions through the chain rule decomposition, combined with efficient inference algorithms, makes them indispensable in domains ranging from medical diagnosis to autonomous systems.

The choice of tool depends on the use case:
- **Netica** excels in rapid prototyping with its intuitive GUI.
- **GeNIe/SMILE** offers the best balance of graphical editing and programmatic embedding.
- **pgmpy** is the optimal choice for Python-native workflows, automation, and research requiring full programmatic control.

---

## 6. References

1. Pearl, J. (1988). *Probabilistic Reasoning in Intelligent Systems*. Morgan Kaufmann.
2. Koller, D. & Friedman, N. (2009). *Probabilistic Graphical Models: Principles and Techniques*. MIT Press.
3. Russell, S. & Norvig, P. (2021). *Artificial Intelligence: A Modern Approach* (4th ed.). Pearson. Chapters 12–14.
4. Norsys Software Corp. (2024). *Netica Application Documentation*. https://www.norsys.com/netica.html
5. BayesFusion, LLC. (2024). *GeNIe Modeler Documentation*. https://www.bayesfusion.com/genie/
6. Ankan, A. & Panda, A. (2015). "pgmpy: Probabilistic Graphical Models using Python." *Proceedings of the 14th Python in Science Conference (SciPy)*. pp. 6–11.
7. Murphy, K. P. (2012). *Machine Learning: A Probabilistic Perspective*. MIT Press. Chapters 10, 20.
8. Darwiche, A. (2009). *Modeling and Reasoning with Bayesian Networks*. Cambridge University Press.
