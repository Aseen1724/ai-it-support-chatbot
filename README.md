# AI Chatbot for Enterprise IT Support Automation

An intelligent, LangChain-powered conversational IT support assistant designed to automate enterprise technical support, resolve common IT & business issues via Retrieval-Augmented Generation (RAG) over internal runbooks, triage/escalate complex incidents, and continuously improve through prompt evaluation and user feedback logging.

## Architecture

```mermaid
flowchart LR
    User["User (CLI / Web UI)"] --> Agent["ITSupportAgent (LangChain LCEL)"]
    Agent --> Classifier["Intent & Urgency Classifier"]
    Agent --> Memory["Conversation Memory Store"]
    Agent --> KB["Runbook Knowledge Base (BM25 RAG)"]
    KB --> Runbooks["Enterprise IT Runbooks (Markdown)"]
    Classifier --> Triage["Ticket Triage & Escalation Engine"]
    KB --> Triage
    Agent --> LLM["LangChain ChatModel (Offline / OpenAI / Ollama)"]
    Agent --> Feedback["SQLite Feedback & CSAT Store"]
    Eval["Prompt Evaluation Harness (eval/test_cases.json)"] --> Agent
```

## Key Features

- **LangChain Orchestration (`LCEL`)**: Uses `ChatPromptTemplate`, `MessagesPlaceholder`, `BaseChatModel`, `Document`, and `StrOutputParser` for modular prompt composition and provider-agnostic execution.
- **Zero-Config Offline Mode + Cloud/Local LLMs**: Ships with `OfflineDeterministicChatModel` (works out of the box with zero API keys for demos and CI/CD) alongside drop-in support for **OpenAI** (`ChatOpenAI`) and **Ollama** (`ChatOllama`).
- **Enterprise Runbook RAG**: Indexes internal IT markdown runbooks (VPN, Password Reset, Access Requests, Software Provisioning, Corporate Wi-Fi, Hardware Troubleshooting) and returns ranked section citations.
- **Automated Ticket Triage**: Detects urgent security incidents (e.g., lost/stolen laptop, revoked certificates), explicit escalation requests, or low-confidence queries and drafts structured ITSM tickets (`P1`–`P3`) routed to the appropriate engineering queue.
- **Prompt Evaluation Harness**: Evaluates intent classification accuracy, escalation accuracy, keyword recall, and P95 latency against `eval/test_cases.json`.
- **Feedback & CSAT Telemetry**: Logs user ratings (`up`/`down`) and interaction metadata to SQLite (`data/feedback.db`) for continuous prompt tuning.
- **Interactive CLI & FastAPI Web UI**: Includes both a terminal chat interface and a responsive web interface with quick-prompt chips, runbook citations, ticket badges, and feedback buttons.

## Repository Structure

```text
ai-it-support-chatbot/
├── data/
│   └── runbooks/               # Enterprise IT markdown runbooks (6 domains)
├── eval/
│   └── test_cases.json         # Prompt evaluation test suite
├── src/
│   └── it_support_bot/
│       ├── agent.py            # Main LangChain LCEL conversational agent
│       ├── classifier.py       # Weighted-keyword intent & urgency classifier
│       ├── cli.py              # Interactive CLI (chat, eval, feedback-stats)
│       ├── config.py           # Environment-based configuration
│       ├── feedback.py         # SQLite feedback & CSAT telemetry store
│       ├── knowledge_base.py   # Runbook section splitter & BM25 RAG retriever
│       ├── llm_provider.py     # OfflineDeterministicChatModel + OpenAI/Ollama factory
│       ├── memory.py           # Windowed session conversation memory
│       ├── models.py           # Pydantic schemas for intents, tickets, evals
│       ├── prompt_eval.py      # Prompt testing & evaluation harness
│       ├── triage.py           # ITSM ticket triage & escalation engine
│       └── web.py              # FastAPI server + embedded HTML/CSS/JS UI
├── tests/                      # Pytest unit, integration, and E2E tests
├── .env.example
├── LICENSE                     # MIT License
├── pyproject.toml
└── requirements.txt
```

## Setup & Installation

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/ai-it-support-chatbot.git
cd ai-it-support-chatbot

# 2. Create and activate a virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

# 3. Install dependencies and package in editable mode
pip install -r requirements.txt
pip install -e .

# 4. (Optional) Configure OpenAI or Ollama
cp .env.example .env
# Edit .env to set LLM_PROVIDER=openai (with OPENAI_API_KEY) or LLM_PROVIDER=ollama
```

## Usage

### 1. Web UI (FastAPI)
```bash
python -m it_support_bot.web
# Open http://127.0.0.1:8000 in your browser
```

### 2. Interactive CLI
```bash
python -m it_support_bot.cli chat
```

### 3. Prompt Evaluation & Feedback Telemetry
```bash
python -m it_support_bot.cli eval
python -m it_support_bot.cli feedback-stats
```

### 4. Run Automated Tests & Linter
```bash
pytest
ruff check src tests
```

## Prompt Evaluation Results (Offline Baseline)

Evaluated against the 12-case enterprise IT suite (`eval/test_cases.json`):

| Metric | Score |
| --- | --- |
| Intent Classification Accuracy | 100.0% (12/12) |
| Escalation Accuracy | 100.0% (12/12) |
| Average Keyword Recall | 91.7% |
| Average / P95 Latency | 12.19 ms / 86.13 ms |

## License

MIT License — Copyright (c) 2024 Bokka Aseen. See [LICENSE](LICENSE).
