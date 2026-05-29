# AI Travel Planner — System Architecture & Design Document

## 1. Executive Summary

This document presents the comprehensive system architecture for an **AI-based Travel Planner** that leverages existing domain Knowledge Bases (KBs), ontologies, and intelligent reasoning to deliver hyper-personalised travel experiences. The system integrates structured knowledge from wine ontologies, culinary databases, geo-location services, and dynamic pricing engines to produce end-to-end travel itineraries tailored to each user's preferences, dietary needs, and budget constraints.

---

## 2. High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          AI TRAVEL PLANNER SYSTEM                          │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌──────────────┐   ┌──────────────────┐   ┌─────────────────────────────┐ │
│  │  USER INPUT   │   │  EXTERNAL APIs   │   │  STATIC KNOWLEDGE BASES   │ │
│  │  LAYER        │   │  (Live Data)     │   │  (Ontologies & KGs)       │ │
│  │               │   │                  │   │                           │ │
│  │ • Preferences │   │ • Google Maps    │   │ • Wine Ontology (OWL)    │ │
│  │ • Budget      │   │ • Booking.com    │   │ • Food Ontology (FoodOn) │ │
│  │ • Dates       │   │ • Skyscanner     │   │ • GeoNames DB            │ │
│  │ • Dietary     │   │ • OpenWeather    │   │ • DBpedia / Wikidata     │ │
│  │   Restrictions│   │ • Yelp Fusion    │   │ • Tourist Places KB      │ │
│  └──────┬───────┘   └────────┬─────────┘   └────────────┬──────────────┘ │
│         │                    │                           │                 │
│         ▼                    ▼                           ▼                 │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                     DATA INGESTION LAYER                            │  │
│  │                                                                      │  │
│  │  • REST API Connectors (rate-limited, cached)                       │  │
│  │  • OWL/RDF Ontology Parsers (Apache Jena, rdflib)                   │  │
│  │  • CSV/JSON Static Dataset Loaders                                  │  │
│  │  • User Profile Normaliser (schema alignment)                       │  │
│  └──────────────────────────────┬───────────────────────────────────────┘  │
│                                 │                                          │
│                                 ▼                                          │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │              KNOWLEDGE GRAPH / ONTOLOGY FUSION LAYER                │  │
│  │                                                                      │  │
│  │  ┌─────────────┐  ┌──────────────┐  ┌────────────────────────────┐  │  │
│  │  │ Wine & Food │  │ Tourist      │  │ Cost & Budget              │  │  │
│  │  │ Ontology    │  │ Places       │  │ Assessment                 │  │  │
│  │  │ Module      │  │ Module       │  │ Module                     │  │  │
│  │  │             │  │              │  │                            │  │  │
│  │  │ • Grape →   │  │ • POI Graph  │  │ • Hotel price ranges      │  │  │
│  │  │   Region →  │  │ • Route      │  │ • Flight cost estimates    │  │  │
│  │  │   Food pair │  │   Optimiser  │  │ • Daily meal budgets       │  │  │
│  │  │ • Cuisine   │  │ • Category   │  │ • Activity costs           │  │  │
│  │  │   matching  │  │   filters    │  │ • Currency conversion      │  │  │
│  │  └─────────────┘  └──────────────┘  └────────────────────────────┘  │  │
│  │                                                                      │  │
│  │  Unified Knowledge Graph (Neo4j / RDF Triple Store)                 │  │
│  │  Entity Resolution · Schema Alignment · Inference Rules             │  │
│  └──────────────────────────────┬───────────────────────────────────────┘  │
│                                 │                                          │
│                                 ▼                                          │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                REASONING / SEARCH ENGINE LAYER                      │  │
│  │                                                                      │  │
│  │  • Constraint Satisfaction Solver (CSP)                             │  │
│  │    → Budget feasibility, time-window fitting, dietary compliance    │  │
│  │  • SPARQL / Cypher Query Engine                                     │  │
│  │    → Semantic retrieval from unified KG                             │  │
│  │  • LLM-Based Orchestrator (GPT-4 / Gemini)                         │  │
│  │    → Natural language itinerary generation                          │  │
│  │    → Explanation of recommendations                                 │  │
│  │  • A* / TSP Solver for Route Optimisation                           │  │
│  │    → Minimise travel time between POIs                              │  │
│  └──────────────────────────────┬───────────────────────────────────────┘  │
│                                 │                                          │
│                                 ▼                                          │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                    PERSONALISATION API LAYER                        │  │
│  │                                                                      │  │
│  │  • RESTful API (FastAPI / Flask)                                    │  │
│  │  • User profile vector storage (embeddings)                         │  │
│  │  • Collaborative filtering (similar traveller patterns)             │  │
│  │  • Real-time re-ranking based on feedback                           │  │
│  │  • Output: JSON itinerary, cost breakdown, map links                │  │
│  └──────────────────────────────┬───────────────────────────────────────┘  │
│                                 │                                          │
│                                 ▼                                          │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                      PRESENTATION LAYER                             │  │
│  │                                                                      │  │
│  │  • Web Dashboard (React / Next.js)                                  │  │
│  │  • Mobile App (React Native / Flutter)                              │  │
│  │  • Conversational Agent (Chatbot interface)                         │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Module Specifications

### 3.1 Wine Ontology & Food Recommendation Module

#### Purpose
Match local cuisines and vineyard data to a traveller's culinary preferences using semantic reasoning over established wine and food ontologies.

#### Knowledge Bases Reused

| Knowledge Base         | Format      | Coverage                                    |
|------------------------|-------------|---------------------------------------------|
| W3C Wine Ontology      | OWL/RDF     | Grape varieties, wine regions, flavour profiles, food pairings |
| FoodOn Ontology        | OWL         | 9,000+ food concepts, nutritional data, dietary categories    |
| DBpedia — Cuisine      | RDF/SPARQL  | Regional cuisines, restaurant types, culinary traditions       |
| Vivino / Wine.com API  | REST/JSON   | Real-time pricing, ratings, availability                       |

#### Semantic Pairing Pipeline

```
1. USER PROFILE EXTRACTION
   │  Dietary preferences: vegetarian, gluten-free, allergies
   │  Taste profile: bold reds, dry whites, sparkling
   │  Destination region: Tuscany, Bordeaux, Napa Valley
   ▼
2. ONTOLOGY QUERY (SPARQL)
   │  Query Wine Ontology for wines produced in the target region
   │  Filter by user taste profile (e.g., Sangiovese → bold red)
   ▼
3. FOOD PAIRING INFERENCE
   │  Use OWL reasoning (rdfs:subClassOf, owl:sameAs)
   │  Wine → Food pairing rules: Chianti pairs with aged cheese, grilled meats
   │  Filter pairings against dietary restrictions
   ▼
4. LOCAL RESTAURANT MATCHING
   │  Cross-reference food pairings with Yelp/Google Places data
   │  Rank by proximity, rating, and price range
   ▼
5. OUTPUT
      Personalised culinary itinerary:
      "Day 2 Lunch: Trattoria da Mario — Bistecca alla Fiorentina
       paired with Brunello di Montalcino 2018 (★ 4.6, $$$)"
```

#### Example SPARQL Query

```sparql
PREFIX wine: <http://www.w3.org/TR/2003/PR-owl-guide-20031209/wine#>
PREFIX food: <http://purl.obolibrary.org/obo/FOODON_>

SELECT ?wine ?grape ?foodPairing
WHERE {
    ?wine wine:locatedIn wine:TuscanyRegion .
    ?wine wine:madeFromGrape ?grape .
    ?wine wine:hasFlavor ?flavor .
    ?wine wine:pairsWith ?foodPairing .
    FILTER(?flavor IN (wine:Strong, wine:Moderate))
}
ORDER BY ?wine
LIMIT 20
```

---

### 3.2 Tourist Places & Personalised Tour Plans Module

#### Purpose
Combine geo-location databases with user profile vectors to generate optimised, personalised daily tour plans using constraint satisfaction and LLM orchestration.

#### Knowledge Bases Reused

| Knowledge Base              | Format        | Coverage                                        |
|-----------------------------|---------------|-------------------------------------------------|
| GeoNames                    | RDF / REST    | 11M+ place names, coordinates, admin boundaries |
| OpenStreetMap (Overpass API) | XML / JSON    | POIs, routes, accessibility data                |
| Wikidata Tourism Entities   | SPARQL        | Landmarks, museums, historical sites            |
| Google Places API           | REST/JSON     | Reviews, photos, opening hours, popularity      |

#### User Profile Vector Schema

```json
{
    "user_id": "u_8a3f2c",
    "travel_style": ["cultural", "adventure", "relaxation"],
    "interest_weights": {
        "museums": 0.85,
        "nature": 0.70,
        "nightlife": 0.30,
        "shopping": 0.20,
        "food_tours": 0.90
    },
    "mobility": "walking_preferred",
    "pace": "moderate",
    "group_size": 2,
    "visited_before": ["Colosseum", "Uffizi Gallery"]
}
```

#### Tour Generation Pipeline

```
1. DESTINATION KNOWLEDGE RETRIEVAL
   │  Query GeoNames + Wikidata for all POIs in the target city/region
   │  Enrich with Google Places data (ratings, hours, photos)
   ▼
2. CANDIDATE SCORING
   │  Compute cosine similarity between POI feature vectors
   │  and user interest_weights vector
   │  Penalise previously visited places
   ▼
3. CONSTRAINT SATISFACTION PROBLEM (CSP)
   │  Variables: daily_slots[day][slot] ∈ {POI candidates}
   │  Constraints:
   │    • Opening hours alignment
   │    • Travel time between consecutive POIs ≤ 45 min
   │    • Max 5 POIs per day (moderate pace)
   │    • Budget allocation per day
   │    • Include at least 1 meal slot per half-day
   ▼
4. ROUTE OPTIMISATION (TSP / A*)
   │  For each day's selected POIs, compute shortest route
   │  Factor in public transport schedules
   ▼
5. LLM ORCHESTRATION (Natural Language Output)
   │  Feed structured itinerary to GPT-4 / Gemini
   │  Generate human-readable descriptions
   │  Add contextual tips (e.g., "Visit early to avoid crowds")
   ▼
6. OUTPUT
      Day-by-day itinerary with map links, estimated timings,
      restaurant reservations, and transport instructions
```

---

### 3.3 Cost Assessment & Budgeting Module

#### Purpose
Provide dynamic, accurate cost estimates for the entire trip and enforce budget constraints during itinerary planning.

#### Logical Schema for Dynamic Pricing Evaluation

```
┌──────────────────────────────────────────────────────────────────────┐
│                    COST ASSESSMENT SCHEMA                           │
│                                                                      │
│  ENTITIES:                                                           │
│  ─────────                                                           │
│  CostItem(id, category, base_price, currency, source_api)           │
│  DynamicModifier(item_id, factor_type, multiplier, valid_from,      │
│                  valid_to)                                           │
│  UserBudget(user_id, total_budget, currency, allocation_strategy)   │
│  DailyBudget(user_id, day, accommodation, food, transport,          │
│              activities, buffer)                                     │
│                                                                      │
│  CATEGORIES:                                                         │
│  ───────────                                                         │
│  • accommodation : Hotels, hostels, Airbnb                          │
│  • transport     : Flights, trains, taxis, car rental               │
│  • food          : Meals, groceries, snacks                         │
│  • activities    : Tickets, tours, experiences                      │
│  • miscellaneous : Tips, souvenirs, insurance                       │
│                                                                      │
│  DYNAMIC MODIFIERS:                                                  │
│  ──────────────────                                                  │
│  • seasonal_surge    : 1.0x – 2.5x (peak vs off-peak)              │
│  • demand_pricing    : Real-time hotel/flight price fluctuation     │
│  • group_discount    : 0.8x – 1.0x based on group_size             │
│  • loyalty_discount  : 0.85x – 1.0x based on membership tiers      │
│  • currency_exchange : Live FX rates via Open Exchange Rates API    │
│                                                                      │
│  EVALUATION METRICS:                                                 │
│  ───────────────────                                                 │
│  • budget_utilisation = actual_spend / total_budget                  │
│  • category_variance  = |planned_spend - actual_spend| per category │
│  • value_score        = Σ(activity_rating × time_spent) / cost      │
│  • flexibility_index  = remaining_buffer / total_budget             │
└──────────────────────────────────────────────────────────────────────┘
```

#### Budget Allocation Strategy

| Strategy        | Description                                                    |
|-----------------|----------------------------------------------------------------|
| **Balanced**    | Equal distribution across all categories                       |
| **Experience**  | 50% to activities, 25% accommodation, 15% food, 10% transport |
| **Comfort**     | 45% accommodation, 25% food, 20% activities, 10% transport    |
| **Budget**      | Minimise all categories; prioritise free/cheap attractions     |

#### Cost Evaluation Pipeline

```
1. INITIAL ESTIMATE
   │  Query Skyscanner API for flights
   │  Query Booking.com / Airbnb for accommodation
   │  Estimate daily meal costs from destination food price index
   ▼
2. DYNAMIC ADJUSTMENT
   │  Apply seasonal_surge modifiers based on travel dates
   │  Apply demand_pricing from real-time API responses
   │  Apply group and loyalty discounts
   ▼
3. CONSTRAINT ENFORCEMENT
   │  If total_estimate > user_budget:
   │    → Suggest cheaper alternatives
   │    → Adjust allocation strategy
   │    → Flag over-budget categories
   ▼
4. DAILY BREAKDOWN
   │  Distribute budget across trip days
   │  Allocate per-category daily limits
   │  Include 10% buffer for contingencies
   ▼
5. OUTPUT
      Detailed cost breakdown table, budget alerts,
      savings suggestions, and alternative options
```

---

## 4. Technology Stack

| Layer                    | Technology                                              |
|--------------------------|---------------------------------------------------------|
| Knowledge Graph Store    | Neo4j (Cypher) or Apache Jena Fuseki (SPARQL)           |
| Ontology Editing         | Protégé (OWL authoring and reasoning)                   |
| Backend API              | Python (FastAPI) with async support                     |
| LLM Orchestration        | LangChain / LlamaIndex with GPT-4 or Gemini            |
| CSP Solver               | Google OR-Tools or python-constraint                    |
| Route Optimisation       | NetworkX (A*), or Google Directions API                 |
| User Profile Store       | PostgreSQL (structured) + Pinecone (vector embeddings)  |
| Caching                  | Redis (API response caching, session management)        |
| Frontend                 | React / Next.js (web), React Native (mobile)            |
| CI/CD & Deployment       | Docker + Kubernetes on GCP / AWS                        |

---

## 5. Data Flow Summary

```
  User Input (preferences, budget, dates)
       │
       ▼
  ┌─ Data Ingestion ─────────────────────────────────────────────┐
  │  Parse user input → Query external APIs → Load ontologies   │
  └──────────────────────────┬──────────────────────────────────┘
                             │
                             ▼
  ┌─ KG / Ontology Fusion ───────────────────────────────────────┐
  │  Entity resolution → Schema alignment → Unified KG build    │
  │  Wine ↔ Food pairings │ POI rankings │ Cost estimates       │
  └──────────────────────────┬──────────────────────────────────┘
                             │
                             ▼
  ┌─ Reasoning / Search ─────────────────────────────────────────┐
  │  CSP solving → Route optimisation → LLM itinerary writing   │
  └──────────────────────────┬──────────────────────────────────┘
                             │
                             ▼
  ┌─ Personalisation API ────────────────────────────────────────┐
  │  Re-rank based on collaborative filtering & feedback         │
  │  Return structured JSON itinerary                            │
  └──────────────────────────┬──────────────────────────────────┘
                             │
                             ▼
  ┌─ Presentation ───────────────────────────────────────────────┐
  │  Web/mobile UI │ Chatbot │ Email summary                    │
  └─────────────────────────────────────────────────────────────┘
```

---

## 6. Integration Points & API Contracts

### 6.1 Personalisation API — Endpoint Design

| Endpoint                       | Method | Description                                   |
|--------------------------------|--------|-----------------------------------------------|
| `/api/v1/plan`                 | POST   | Generate a new travel itinerary               |
| `/api/v1/plan/{id}/refine`     | PATCH  | Refine an existing plan with new constraints   |
| `/api/v1/wine-pairing`        | GET    | Get wine & food recommendations for a region  |
| `/api/v1/budget/estimate`     | POST   | Get cost breakdown for proposed trip           |
| `/api/v1/user/profile`        | PUT    | Update user preferences and interest vectors   |
| `/api/v1/feedback`            | POST   | Submit feedback for recommendation re-ranking  |

### 6.2 Example API Request & Response

**Request:**
```json
POST /api/v1/plan
{
    "destination": "Florence, Italy",
    "dates": {"start": "2025-09-15", "end": "2025-09-20"},
    "budget": {"amount": 3000, "currency": "USD"},
    "travellers": 2,
    "preferences": {
        "interests": ["art", "wine", "cuisine"],
        "dietary": ["vegetarian"],
        "pace": "moderate"
    }
}
```

**Response (abbreviated):**
```json
{
    "plan_id": "p_f7a2e1",
    "destination": "Florence, Italy",
    "total_cost_estimate": {"amount": 2780, "currency": "USD"},
    "days": [
        {
            "date": "2025-09-15",
            "activities": [
                {
                    "time": "09:00–12:00",
                    "place": "Uffizi Gallery",
                    "type": "museum",
                    "cost": 40,
                    "note": "Book skip-the-line tickets in advance"
                },
                {
                    "time": "12:30–14:00",
                    "place": "Trattoria Mario",
                    "type": "restaurant",
                    "cuisine": "Tuscan vegetarian",
                    "wine_pairing": "Vernaccia di San Gimignano 2022",
                    "cost": 55
                }
            ],
            "daily_cost": 280
        }
    ],
    "wine_recommendations": [
        {
            "wine": "Brunello di Montalcino 2019",
            "region": "Tuscany",
            "pairs_with": ["aged pecorino", "truffle pasta"],
            "rating": 4.7
        }
    ]
}
```

---

## 7. Ontology Integration Patterns

### 7.1 Schema Alignment Strategy

When merging multiple ontologies (Wine, Food, Tourism), the system uses the following alignment approach:

1. **Upper Ontology Anchoring**: Map all domain ontologies to a shared upper ontology (e.g., DOLCE or SUMO) for consistent top-level categories.
2. **Entity Resolution**: Use string similarity (Jaro-Winkler) + semantic embedding similarity (Sentence-BERT) to identify equivalent entities across KBs.
3. **Property Mapping**: Create explicit `owl:equivalentProperty` and `rdfs:subPropertyOf` assertions between ontology properties.
4. **Conflict Resolution**: When ontologies disagree (e.g., differing cuisine classifications), prefer the more specific/authoritative source.

### 7.2 Inference Rules (Sample)

```
# Rule 1: Wine-Region-Cuisine Transitivity
IF wine:producedIn(?w, ?region) AND region:hasCuisine(?region, ?cuisine)
THEN recommendation:pairWith(?w, ?cuisine)

# Rule 2: Budget Constraint Filtering
IF trip:hasBudget(?trip, ?budget) AND item:hasCost(?item, ?cost)
   AND ?cost > ?budget * 0.3
THEN flag:expensive(?item) AND suggest:alternative(?item)

# Rule 3: Dietary Compliance
IF user:hasDiet(?user, "vegetarian") AND food:containsMeat(?food, true)
THEN exclude:fromPlan(?food)
```

---

## 8. Non-Functional Requirements

| Requirement         | Target                                                  |
|---------------------|---------------------------------------------------------|
| Response Time       | < 3 seconds for plan generation (cached KG queries)     |
| Availability        | 99.5% uptime (health checks, auto-restart)              |
| Scalability         | Horizontal scaling via Kubernetes pod auto-scaling       |
| Data Freshness      | API data refreshed every 6 hours; ontologies monthly     |
| Security            | OAuth 2.0 for user auth; encrypted API keys at rest     |
| Privacy             | GDPR-compliant user data handling; opt-in profiling     |

---

## 9. Future Extensions

- **Multi-modal Transport Optimisation**: Integrate real-time transit data for seamless multi-modal route planning.
- **Social Features**: Group trip planning with preference negotiation algorithms.
- **AR/VR Integration**: Augmented reality guides linked to KG entities at landmarks.
- **Reinforcement Learning**: Adaptive recommendation tuning based on long-term user behaviour.
- **Offline Mode**: Pre-cached KG subsets for areas with limited connectivity.
