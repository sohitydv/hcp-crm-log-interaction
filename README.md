# AI-First CRM — HCP Module: Log Interaction Screen

A field-rep tool for logging interactions with Healthcare Professionals (HCPs),
built for the Round 1 technical assignment. Reps can log an interaction either
through a **structured form** or by talking to an **AI assistant**, which is
powered by a **LangGraph agent** running on **Groq's gemma2-9b-it**.

## Stack

| Layer      | Technology                          |
|------------|--------------------------------------|
| Frontend   | React 18 + Redux Toolkit + Vite      |
| Backend    | Python 3.11 + FastAPI                 |
| AI Agent   | LangGraph + LangChain                |
| LLM        | Groq — `gemma2-9b-it`                |
| Database   | MySQL                                |
| Font       | Google Inter                          |

## Project Structure

```
hcp-crm/
├── backend/
│   ├── main.py                 # FastAPI app entrypoint
│   ├── database.py             # SQLAlchemy engine/session (MySQL)
│   ├── models.py                # Interaction table definition
│   ├── schemas.py                # Pydantic request/response schemas
│   ├── requirements.txt
│   ├── .env.example
│   ├── agent/
│   │   ├── llm.py                # Groq client setup
│   │   ├── tools.py                # The 5 LangGraph tools
│   │   └── graph.py                # LangGraph StateGraph wiring
│   └── routers/
│       ├── interactions.py        # REST CRUD for the structured form
│       └── chat.py                # Chat endpoint -> LangGraph agent
└── frontend/
    ├── src/
    │   ├── App.jsx
    │   ├── main.jsx
    │   ├── api.js                # Axios client
    │   ├── index.css
    │   ├── store/                # Redux Toolkit slices
    │   └── components/
    │       ├── LogInteractionForm.jsx
    │       ├── ChatAssistant.jsx
    │       └── InteractionList.jsx
    ├── index.html
    ├── vite.config.js
    └── package.json
```

## The LangGraph Agent

**Role:** The agent sits behind the chat panel and acts as the rep's assistant
for anything that requires reasoning over interaction data — recalling past
visits, summarizing notes, and suggesting next steps. It's a single-node
ReAct-style loop: an LLM node bound to 5 tools, and a tools node that executes
whichever tool the LLM decides to call. The graph loops `agent -> tools -> agent`
until the LLM has enough information to answer in plain text, then ends.

**The 5 tools** (`backend/agent/tools.py`):

1. **`log_interaction`** *(mandatory)* — Takes free-form text (typed or a
   voice transcript) and uses the LLM to extract structured fields: HCP name,
   interaction type, topics, materials/samples, sentiment, outcomes, and
   follow-ups. This is saved directly as a new row in the `interactions` table.
2. **`edit_interaction`** *(mandatory)* — Updates a single field on an
   existing interaction by ID (e.g. correcting the sentiment or appending to
   outcomes) after it's been logged.
3. **`summarize_interaction`** — Generates a 2–3 sentence recap of a past
   interaction, so a rep can refresh their memory before a follow-up visit.
4. **`suggest_followups`** — Reads an interaction's topics/outcomes and
   proposes 2–4 concrete next actions, appending them to the record.
5. **`search_interactions`** — Looks up past interactions by HCP name (partial
   match) so a rep can ask "what did we last discuss with Dr. Smith?" in chat.

> Note: in this build, the **chat assistant is advisory** — it can search,
> summarize, and suggest, but logging/editing from the structured form is the
> primary path for writes. `log_interaction` and `edit_interaction` are fully
> implemented and directly callable/testable (see below); wiring them into the
> chat's tool-call loop is a one-line change in `agent/graph.py` if you want
> the assistant to log on your behalf conversationally.

## Setup & Run Locally

### 1. Database (MySQL)

```sql
CREATE DATABASE hcp_crm;
```

### 2. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env:
#   GROQ_API_KEY=your key from https://console.groq.com/keys
#   DATABASE_URL=mysql+pymysql://<user>:<password>@localhost:3306/hcp_crm

uvicorn main:app --reload --port 8000
```

Backend runs at `http://localhost:8000`. Table creation is automatic on first
run (`Base.metadata.create_all`).

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`.

### 4. Try it out

- Fill out the form on the left and click **Log Interaction** — it POSTs
  straight to `/api/interactions/`.
- In the **AI Assistant** panel, try:
  - `"What did we discuss with Dr. Smith last time?"` → fires `search_interactions`
  - `"Summarize interaction 1"` → fires `summarize_interaction`
  - `"Suggest follow-ups for interaction 1"` → fires `suggest_followups`

You can also call `log_interaction` / `edit_interaction` directly via the
interactive API docs at `http://localhost:8000/docs` to demo them in the video.

## API Reference

| Method | Endpoint                        | Purpose                          |
|--------|----------------------------------|-----------------------------------|
| GET    | `/api/interactions/`             | List all interactions             |
| GET    | `/api/interactions/{id}`         | Get one interaction                |
| POST   | `/api/interactions/`             | Create (from structured form)      |
| PUT    | `/api/interactions/{id}`         | Update an interaction               |
| DELETE | `/api/interactions/{id}`         | Delete an interaction               |
| POST   | `/api/chat/`                     | Send a message to the LangGraph agent |

## Environment Variables (`backend/.env`)

```
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=gemma2-9b-it
DATABASE_URL=mysql+pymysql://root:yourpassword@localhost:3306/hcp_crm
FRONTEND_ORIGIN=http://localhost:5173
```
