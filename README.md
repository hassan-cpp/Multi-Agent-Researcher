# Multi-Agent Research Assistant

A full-stack application for company and business research, built on a coordinated team of four specialized agents.

- **Backend:** FastAPI · LangGraph · LangChain · Tavily
- **Frontend:** React · TypeScript · Vite · Tailwind
- **LLM:** Anthropic, OpenAI, or any OpenAI-compatible endpoint (Groq, OpenRouter, etc.) — selected by env var
- **Memory:** LangGraph `MemorySaver` checkpointer keyed by `thread_id`
- **Human-in-the-loop:** `interrupt_before` + `update_state` resume pattern

---

## 1. Architecture

```
React + Vite UI
      │  POST /chat, /resume
      ▼
FastAPI (routes → graph_runner)
      │
      ▼
LangGraph
  START → clarity ─ needs_clarification ─▶ ask_user (pause) ─▶ clarity (re-check)
            │
            └─ clear ─▶ research ─ conf ≥ 6 ─▶ synthesis ─▶ END
                            │
                            └─ conf < 6 ─▶ validator
                                              │
                                              ├─ insufficient & retries < 3 ─▶ research
                                              └─ sufficient or retries exhausted ─▶ synthesis
```

Routing is data-driven via LangGraph conditional edges. Tavily and the LLM provider are isolated behind service modules so agents do not import provider SDKs directly.

---

## 2. Folder structure

```
intern_proj/
├── README.md
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── .env.example
│   └── app/
│       ├── agents/        clarity.py · research.py · validator.py · synthesis.py · prompts.py
│       ├── graph/         state.py · builder.py
│       ├── models/        schemas.py
│       ├── services/      llm.py · search.py · graph_runner.py
│       ├── routes/        chat.py · health.py
│       ├── utils/         logging.py
│       └── config/        settings.py
└── frontend/
    ├── package.json · vite.config.ts · tsconfig.json · tailwind.config.js · postcss.config.js
    ├── index.html · .env.example
    └── src/
        ├── App.tsx · main.tsx · index.css · vite-env.d.ts
        ├── components/    ChatWindow · MessageList · MessageInput · ClarificationPrompt · LoadingIndicator
        ├── hooks/         useChat.ts
        ├── services/      api.ts
        └── types/         chat.ts
```

---

## 3. Agents

| Agent     | Responsibility                                                                                                             | Routing                                                                 |
| --------- | -------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| Clarity   | Classify `clear` / `needs_clarification`; resolve pronouns against prior turns; emit a single clarification question when ambiguous. | `needs_clarification → ask_user` (pause) · `clear → research`           |
| Research  | Run Tavily `advanced` search; produce structured `ResearchFindings` + `confidence_score` (0–10) + sources.                 | `score ≥ CONFIDENCE_THRESHOLD → synthesis` · else `validator`           |
| Validator | Evaluate completeness; emit `sufficient` / `insufficient` + `missing_areas`.                                               | `insufficient & retry_count < MAX_RESEARCH_RETRIES → research` · else `synthesis` |
| Synthesis | Compose the final markdown answer with sections: Executive Summary / Key Findings / Recent Developments / Leadership / Competitors / Sources. | `END`                                                                   |

---

## 4. State schema

```python
class ResearchState(TypedDict, total=False):
    messages: Annotated[list, add_messages]
    current_query: str
    company_name: Optional[str]
    clarity_status: Optional[Literal["clear", "needs_clarification"]]
    clarification_question: Optional[str]
    research_findings: Optional[dict]
    confidence_score: Optional[float]
    sources: list[str]
    validation_result: Optional[Literal["sufficient", "insufficient"]]
    missing_areas: list[str]
    retry_count: int
    final_response: Optional[str]
```

`messages` uses the `add_messages` reducer so conversation history accumulates across invocations on the same `thread_id`. All other fields are overwritten per turn.

---

## 5. Human-in-the-loop

1. Client calls `POST /chat { thread_id, message }`.
2. Graph runs `clarity`; if the query is ambiguous it routes to `ask_user`.
3. The graph is compiled with `interrupt_before=["ask_user"]`, so it pauses before that node and the state is checkpointed.
4. `graph_runner` reads the clarification question from state and returns `{ type: "clarification", content }`.
5. Client calls `POST /resume { thread_id, response }`.
6. `graph_runner` calls `graph.update_state(..., as_node="ask_user")` to inject the user's reply, then `graph.ainvoke(None, config)` to continue. The graph loops back into `clarity` and proceeds normally.

---

## 6. API

| Method | Path     | Body                          | Response                                                                 |
| ------ | -------- | ----------------------------- | ------------------------------------------------------------------------ |
| GET    | /health  | —                             | `{ status, llm_provider, llm_configured, tavily_configured }`            |
| POST   | /chat    | `{ thread_id, message }`      | `{ thread_id, type: "message" \| "clarification", content, sources[] }`  |
| POST   | /resume  | `{ thread_id, response }`     | same shape as `/chat`                                                    |

The frontend treats `type` as the control signal: `clarification` puts the UI into reply-to-question mode; `message` renders the final markdown.

---

## 7. Setup

### Backend

```powershell
cd backend
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python -m uvicorn main:app --reload --port 8000
```

Required environment variables:

- `LLM_PROVIDER` — `anthropic` or `openai`
- One of `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` (with optional `OPENAI_BASE_URL` for OpenAI-compatible endpoints such as Groq)
- `TAVILY_API_KEY`

Verify the service: `curl http://localhost:8000/health`.

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The Vite dev server proxies `/api/*` to `http://localhost:8000`.

---

## 8. Example flows

**Happy path**

```
User: Research OpenAI
  Clarity → clear, company_name="OpenAI"
  Research → confidence 8.5
  Synthesis → final markdown

User: What about competitors?
  Clarity → clear (resolves to OpenAI)
  Research → biased query "OpenAI competitors"
  Synthesis → focused competitor brief
```

**Clarification**

```
User: Tell me about the company
  Clarity → needs_clarification
  ask_user → "Which company would you like me to research?"

User: Stripe
  Resume → clarity (re-check) → research → synthesis
```

**Validator retry**

```
User: Research <obscure company>
  Clarity → clear
  Research (attempt 1) → confidence 4.0
  Validator → insufficient, missing_areas=["leadership", "funding"]
  Research (attempt 2) → confidence 6.8
  Synthesis → final answer
```

---

## 9. Configuration knobs

- `CONFIDENCE_THRESHOLD` — score at or above which research skips the validator.
- `MAX_RESEARCH_RETRIES` — cap on validator-driven re-research loops.
- `OPENAI_BASE_URL` — set to any OpenAI-compatible endpoint to use alternative providers without code changes.
- Checkpointer can be swapped from `MemorySaver` to `SqliteSaver` or `PostgresSaver` for durable conversation state.
