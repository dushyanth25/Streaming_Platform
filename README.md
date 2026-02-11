# AICoGOV – Explainable AI-Driven Content Governance Intelligence Platform

Policy and governance decision support for streaming services. The platform **does not moderate content directly**; it operates at the **policy & governance level**, modeling censorship as a strategic game, evaluating strategies with MCDM, optimizing policy mix, and generating auditable explanations via Groq LLM.

## Tech stack

| Layer   | Stack |
|--------|--------|
| Frontend | React, Tailwind CSS, Recharts, Vite |
| Backend  | FastAPI, NumPy, Pandas, PuLP, SciPy |
| AI       | Groq LLM (reasoning only) |
| Database | SQLite, JSON |

## Requirements

- **Backend**: Python 3.10–3.12 recommended (NumPy/SciPy wheels). On Linux you may need `python3-devel` for building packages.
- **Frontend**: Node 18+.

## Quick start

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
python scripts/seed_example_data.py   # optional: seed example strategies & scenarios
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API docs: http://127.0.0.1:8000/docs

### Frontend

```bash
cd frontend
npm install
npm run dev
```

App: http://localhost:5173 (Vite proxies `/api` to the backend).

### Groq (optional)

Set `GROQ_API_KEY` in the environment or in `backend/.env` as `groq_api_key=...` to enable explainability. Without it, the Explainability view will show a message that the API key is not configured.

## Project structure

```
Game_theory_project/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, CORS, lifespan
│   │   ├── config.py            # Settings
│   │   ├── models/schemas.py    # Pydantic models
│   │   ├── db/database.py       # SQLite + JSON (strategies, scenarios, audit)
│   │   ├── services/
│   │   │   ├── game_theory.py   # Maximin, minimax, Nash
│   │   │   ├── mcdm.py          # WSM, WPM
│   │   │   ├── optimization.py  # PuLP LP
│   │   │   ├── sensitivity.py   # Weight variation
│   │   │   ├── full_analysis.py # Pipeline: GT + MCDM + Opt
│   │   │   ├── groq_explainability.py  # Groq prompts
│   │   │   ├── strategy_service.py
│   │   │   ├── scenario_service.py
│   │   │   └── audit_service.py
│   │   └── api/routes/          # strategies, scenarios, analysis, explainability, audit
│   ├── prompts/                 # Example Groq prompt template (doc)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── components/Layout.jsx
│   │   ├── pages/               # Dashboard, StrategyDesigner, ScenarioSimulator, AnalysisResults, ExplainabilityView, AuditHistory
│   │   └── services/api.js
│   ├── package.json
│   └── tailwind.config.js
└── README.md
```

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET    | /api/v1/strategies | List strategies |
| GET    | /api/v1/strategies/:id | Get strategy |
| POST   | /api/v1/strategies | Create strategy |
| PATCH  | /api/v1/strategies/:id | Update strategy |
| DELETE | /api/v1/strategies/:id | Delete strategy |
| GET    | /api/v1/scenarios | List scenarios |
| GET    | /api/v1/scenarios/:id | Get scenario |
| POST   | /api/v1/scenarios | Create scenario |
| PATCH  | /api/v1/scenarios/:id | Update scenario |
| DELETE | /api/v1/scenarios/:id | Delete scenario |
| POST   | /api/v1/analysis/game-theory | Game theory analysis |
| POST   | /api/v1/analysis/mcdm | MCDM analysis |
| POST   | /api/v1/analysis/optimization | LP optimization |
| POST   | /api/v1/analysis/full | Full pipeline (GT + MCDM + Opt) |
| POST   | /api/v1/analysis/sensitivity | Sensitivity analysis |
| POST   | /api/v1/explainability/groq | Groq explanation |
| GET    | /api/v1/audit/logs | Audit log list |
| GET    | /api/v1/audit/logs/:id | Get audit entry |

## Data flow

1. **User input** → Strategy & scenario selection  
2. **Game Theory + MCDM + Optimization** → Structured result  
3. **Groq** → Explanation (reasoning only)  
4. **Final recommendation + reasoning** → Stored in audit log  

## Roles (mocked)

- Policy Analyst  
- Compliance Officer  
- Decision Maker  

Roles can be extended later; the UI currently shows "Policy Analyst".

## License

Open-source friendly; use per your project license.
