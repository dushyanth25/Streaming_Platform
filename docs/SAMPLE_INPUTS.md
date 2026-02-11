# AICoGOV – Sample Inputs for All Features

Use these as copy-paste or reference when filling forms or calling APIs.  
**Tip:** Run `python scripts/seed_example_data.py` from the `backend` folder first to create strategies and scenarios; then use their IDs in Analysis and Explainability.

---

## 1. Strategy Designer (Dashboard → Strategy Designer)

### Sample 1 – Open / Minimal Censorship
| Field | Value |
|-------|--------|
| **Name** | Open / Minimal Censorship |
| **Description** | Maximize user freedom; minimal content restrictions. Higher user satisfaction, higher legal and brand risk. |
| **Censorship level** | open |

### Sample 2 – Balanced / Adaptive
| Field | Value |
|-------|--------|
| **Name** | Balanced / Adaptive Censorship |
| **Description** | Moderate restrictions that adapt to region and context. Balance revenue, satisfaction, and risk. |
| **Censorship level** | balanced |

### Sample 3 – Strict / Risk-Averse
| Field | Value |
|-------|--------|
| **Name** | Strict / Risk-Averse Censorship |
| **Description** | Conservative content policy; prioritize legal compliance and brand safety over engagement. |
| **Censorship level** | strict |

### Sample 4 – Regional Strict (EU-style)
| Field | Value |
|-------|--------|
| **Name** | EU-Compliant Strict |
| **Description** | Content policy aligned with EU DSA and local laws; high compliance, lower engagement. |
| **Censorship level** | strict |

---

## 2. Scenario Simulator (Dashboard → Scenario Simulator)

### Sample 1 – EU Strict Regulation
| Field | Value |
|-------|--------|
| **Name** | EU Strict Regulation |
| **Description** | High regulatory pressure in EU; strict compliance required. |
| **Regulatory pressure** | strict |
| **Public sentiment** | neutral |
| **Regional context** | EU |
| **Criteria weights** | revenue: 0.2, user_satisfaction: 0.2, legal_risk: 0.35, brand_reputation: 0.25 |

### Sample 2 – APAC Balanced
| Field | Value |
|-------|--------|
| **Name** | APAC Balanced |
| **Description** | Mixed regulatory environments; balanced weights. |
| **Regulatory pressure** | neutral |
| **Public sentiment** | positive |
| **Regional context** | APAC |
| **Criteria weights** | revenue: 0.3, user_satisfaction: 0.3, legal_risk: 0.2, brand_reputation: 0.2 |

### Sample 3 – Lenient Market (US)
| Field | Value |
|-------|--------|
| **Name** | Lenient Market (US) |
| **Description** | Low regulatory pressure; growth-focused. |
| **Regulatory pressure** | lenient |
| **Public sentiment** | positive |
| **Regional context** | US |
| **Criteria weights** | revenue: 0.35, user_satisfaction: 0.35, legal_risk: 0.15, brand_reputation: 0.15 |

### Sample 4 – Crisis / Negative Sentiment
| Field | Value |
|-------|--------|
| **Name** | Crisis – Negative Sentiment |
| **Description** | Public backlash; need to protect brand and reduce legal risk. |
| **Regulatory pressure** | strict |
| **Public sentiment** | negative |
| **Regional context** | Global |
| **Criteria weights** | revenue: 0.15, user_satisfaction: 0.2, legal_risk: 0.35, brand_reputation: 0.3 |

---

## 3. Analysis Results (Dashboard → Analysis Results)

**Steps:** Pick one scenario, select one or more strategies, click **Run full analysis**.

- **Scenario:** Choose e.g. *EU Strict Regulation* (or any scenario from the dropdown).
- **Strategies:** Check at least one strategy (e.g. Open, Balanced, Strict).

No extra input needed; the backend uses scenario criteria weights and strategy censorship levels to build scores.  
Optional (API only): you can send `payoff_matrix` and `criteria_matrix` in the request body for custom values.

### Optional – Full analysis request body (API)

```json
{
  "scenario_id": "<paste scenario ID from Scenarios list>",
  "strategy_ids": ["<strategy ID 1>", "<strategy ID 2>", "<strategy ID 3>"]
}
```

Leave `payoff_matrix` and `criteria_matrix` out to use defaults derived from scenario and strategies.

---

## 4. Game Theory (API only – POST /api/v1/analysis/game-theory)

**Payoff matrix:** rows = our strategies, columns = nature/opponent outcomes. We maximize our payoff.

### Sample – 3 strategies × 3 outcomes

```json
{
  "payoff_matrix": [
    [0.5, 0.3, 0.2],
    [0.4, 0.5, 0.4],
    [0.3, 0.4, 0.6]
  ],
  "maximize": true
}
```

- Row 1: strategy A payoffs in each outcome.
- Row 2: strategy B.
- Row 3: strategy C.
- Engine returns maximin strategy, minimax, saddle point, and Nash (if any).

---

## 5. MCDM (API only – POST /api/v1/analysis/mcdm)

**Criteria order:** revenue, user_satisfaction, legal_risk, brand_reputation.  
Scores per alternative are 0–1 (higher = better; for legal_risk you can use “1 − risk”).

### Sample – 3 alternatives, 4 criteria, WSM

```json
{
  "alternatives": ["Open", "Balanced", "Strict"],
  "criteria_matrix": [
    [0.8, 0.9, 0.4, 0.5],
    [0.7, 0.7, 0.7, 0.7],
    [0.5, 0.5, 0.9, 0.9]
  ],
  "weights": [0.25, 0.25, 0.25, 0.25],
  "method": "wsm"
}
```

- Row 1: Open (high revenue/satisfaction, lower legal/brand).
- Row 2: Balanced (mid scores).
- Row 3: Strict (lower revenue/satisfaction, higher legal/brand).

Use `"method": "wpm"` for Weighted Product Model.

---

## 6. Optimization (API only – POST /api/v1/analysis/optimization)

**Objective:** maximize weighted sum of coefficients; constraint: weights sum to 1.

### Sample – 3 strategies, coefficients = MCDM scores

```json
{
  "strategy_ids": ["<id-open>", "<id-balanced>", "<id-strict>"],
  "objective_coefficients": [0.65, 0.70, 0.70]
}
```

Replace `<id-...>` with actual strategy IDs from your Strategies list.

---

## 7. Sensitivity Analysis (API only – POST /api/v1/analysis/sensitivity)

Vary criteria weights and see how rankings change.

### Sample

```json
{
  "alternatives": ["Open", "Balanced", "Strict"],
  "criteria_matrix": [
    [0.8, 0.9, 0.4, 0.5],
    [0.7, 0.7, 0.7, 0.7],
    [0.5, 0.5, 0.9, 0.9]
  ],
  "base_weights": [0.25, 0.25, 0.25, 0.25],
  "variations": [
    {
      "name": "Legal-heavy",
      "weights": [0.2, 0.2, 0.4, 0.2]
    },
    {
      "name": "Revenue-heavy",
      "weights": [0.4, 0.3, 0.15, 0.15]
    }
  ]
}
```

---

## 8. Explainability (Dashboard → Explainability)

**Steps:** Same as Analysis – pick one scenario and one or more strategies, then click **Run analysis & get explanation**.

- **Scenario:** e.g. *EU Strict Regulation*.
- **Strategies:** e.g. Open, Balanced, Strict.

The app runs full analysis, then sends the result + scenario summary to Groq and shows the explanation, trade-offs, and risks of alternatives.

### Optional – Explainability API (POST /api/v1/explainability/groq)

```json
{
  "analysis_result": {
    "recommended_strategy_id": "<strategy-id>",
    "recommended_weights": [0.2, 0.5, 0.3],
    "strategy_ids": ["<id1>", "<id2>", "<id3>"],
    "mcdm_rankings": [
      {"alternative": "<id1>", "score": 0.65, "rank": 2},
      {"alternative": "<id2>", "score": 0.70, "rank": 1},
      {"alternative": "<id3>", "score": 0.70, "rank": 1}
    ]
  },
  "scenario_summary": "EU Strict Regulation: regulatory strict, sentiment neutral, region EU. Weights: revenue 0.2, user_satisfaction 0.2, legal_risk 0.35, brand_reputation 0.25.",
  "question": "Why was this strategy chosen and what are the trade-offs?"
}
```

---

## 9. Audit History (Dashboard → Audit History)

No input needed. The list shows recent actions (e.g. full_analysis) with scenario, strategies, recommendation, and optional explanation snippet.  
Use **GET /api/v1/audit/logs?limit=100** for the same list via API.

---

## Quick checklist

| Feature | Where | Sample action |
|--------|--------|----------------|
| Strategies | Strategy Designer | Create "Open / Minimal Censorship", level **open** |
| Scenarios | Scenario Simulator | Create "EU Strict Regulation", pressure **strict**, weights 0.2, 0.2, 0.35, 0.25 |
| Full analysis | Analysis Results | Select scenario "EU Strict", strategies Open + Balanced + Strict → Run full analysis |
| Explainability | Explainability | Same scenario + strategies → Run analysis & get explanation |
| Audit | Audit History | Open list after running at least one full analysis |

After seeding, use the scenario and strategy **IDs** shown in the UI (or from GET /api/v1/scenarios and GET /api/v1/strategies) in Analysis and Explainability.
