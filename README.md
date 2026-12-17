# LeadFlow AI — Agentic Lead Qualification & Follow-up

LeadFlow AI is a prototype agentic workflow that captures inbound business leads, extracts qualification information using an LLM, validates structured data, scores leads deterministically, stores CRM records, and routes follow-up actions.

## Workflow

Capture → Qualify → Store → Score → Act

### Key capabilities

- Instagram-style and website-style webhook endpoints.
- LLM-based structured extraction using Groq.
- Pydantic schema validation and retry/repair handling.
- Deterministic Hot, Warm and Cold lead scoring.
- SQLite CRM with lead activity history.
- Cross-channel duplicate detection and webhook idempotency.
- Automated follow-up message generation.
- Opt-out enforcement and human escalation for sensitive cases.
- Error queue for failed processing.
- Synthetic evaluation dataset and live prompt comparison.

## Architecture

- **API:** FastAPI
- **LLM:** Groq API (`openai/gpt-oss-20b` configured in the development environment)
- **Validation:** Pydantic
- **Database:** SQLite and SQLAlchemy
- **Retries:** Tenacity
- **Testing:** Pytest
- **Evaluation:** Python evaluation scripts
- **Dashboard:** Streamlit prototype

## Project structure

```text
LEADFLOW-AI/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── api/
│   │   ├── core/
│   │   ├── database/
│   │   ├── schemas/
│   │   └── services/
│   └── tests/
├── dashboard/
├── docs/
├── evaluation/
├── prompts/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/LEADFLOW-AI.git
cd LEADFLOW-AI
```

### 2. Create and activate a virtual environment

Windows CMD:

```cmd
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```cmd
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and configure:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
DATABASE_URL=sqlite:///./leadflow.db
```

Never commit `.env` or expose API keys.

### 5. Start the API

```cmd
cd backend
python -m uvicorn app.main:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/health

## Webhook endpoints

| Source | Endpoint |
|---|---|
| Website | `/api/v1/webhooks/website` |
| Instagram-style | `/api/v1/webhooks/instagram` |

Both endpoints accept simulated webhook payloads. Real Instagram or website platform integrations are outside this prototype.

## Lead scoring

| Signal | Points |
|---|---:|
| Specific business need | 25 |
| Budget disclosed | 20 |
| Urgent timeline | 20 |
| Near-term timeline | 12 |
| Future timeline disclosed | 5 |
| Decision-maker confirmed | 15 |
| Company identified | 10 |
| Contact details available | 10 |

Classification:
- Hot: 70–100
- Warm: 40–69
- Cold: 0–39

The maximum score is capped at 100.

## Routing

- **Hot:** Generate a consultation invitation asking for preferred meeting times.
- **Warm:** Generate a personalized follow-up and clarify missing information.
- **Cold:** Generate a low-pressure nurture message.
- **Low confidence or sensitive cases:** Escalate to human review.
- **Opted-out contacts:** Suppress automated follow-ups.

Meeting invitations are simulated. No actual Teams or Google Meet booking is performed.

## Evaluation

Run unit tests:

```cmd
cd backend
python -m pytest tests -v
```

Run offline evaluation:

```cmd
python ..\evaluation\run_evaluation.py
```

Run live prompt comparison:

```cmd
python ..\evaluation\run_prompt_comparison.py
```

The synthetic offline evaluation includes 32 cases. The live prompt comparison uses six curated examples per prompt. See `evaluation/evaluation_report.md` and `evaluation/prompt_comparison_report.md` for methodology and limitations.

## Security and limitations

- Customer messages are treated as untrusted input.
- Opt-out and sensitive-case guardrails are applied before normal automated processing.
- Secrets are configured through environment variables.
- Synthetic data is used for evaluation.
- SQLite is used for this prototype, not a production multi-tenant CRM.
- Message delivery, meeting booking and social-media integrations are simulated.
- The offline evaluation measures deterministic workflow behavior, not production LLM accuracy.

## Documentation

- `docs/workflow_diagram.md` — Workflow architecture
- `docs/scoring_rubric.md` — Scoring methodology
- `docs/mini_prd.md` — Product requirements
- `docs/prompt_design.md` — Prompt comparison and regression
- `docs/reflection.md` — Development reflection

## AI assistance disclosure

AI coding assistance was used during development for implementation guidance, code drafting, debugging and documentation. The project was tested and evaluated by the developer.

## License

Add an appropriate license before distributing this project.