"""FastAPI web server and clean interactive UI for the IT Support Chatbot."""

from __future__ import annotations

import uvicorn
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from it_support_bot.agent import ITSupportAgent
from it_support_bot.config import Settings, get_settings
from it_support_bot.feedback import FeedbackStore
from it_support_bot.models import FeedbackEntry, SupportResponse


class ChatRequest(BaseModel):
    """Incoming chat message payload."""

    message: str = Field(min_length=1, max_length=2000)
    session_id: str = Field(default="web-default", min_length=1, max_length=64)


class ResetRequest(BaseModel):
    """Session reset payload."""

    session_id: str = Field(default="web-default", min_length=1, max_length=64)


_INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Enterprise IT Support AI</title>
  <style>
    :root {
      --bg: #0f172a;
      --panel: #1e293b;
      --border: #334155;
      --text: #f8fafc;
      --muted: #94a3b8;
      --accent: #38bdf8;
      --accent-dark: #0284c7;
      --user-bg: #1d4ed8;
      --bot-bg: #0f172a;
      --warn: #f59e0b;
      --ok: #22c55e;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      display: flex;
      justify-content: center;
      min-height: 100vh;
      padding: 24px;
    }
    .app {
      width: 100%;
      max-width: 860px;
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      display: flex;
      flex-direction: column;
      overflow: hidden;
      height: calc(100vh - 48px);
    }
    header {
      padding: 16px 20px;
      border-bottom: 1px solid var(--border);
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    header h1 { font-size: 1.05rem; font-weight: 600; }
    header span { font-size: 0.8rem; color: var(--muted); }
    .btn-secondary {
      background: transparent;
      color: var(--muted);
      border: 1px solid var(--border);
      padding: 6px 12px;
      border-radius: 6px;
      cursor: pointer;
      font-size: 0.8rem;
    }
    .btn-secondary:hover { color: var(--text); border-color: var(--accent); }
    .messages {
      flex: 1;
      overflow-y: auto;
      padding: 20px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }
    .msg {
      max-width: 82%;
      padding: 12px 16px;
      border-radius: 10px;
      line-height: 1.5;
      font-size: 0.92rem;
      white-space: pre-wrap;
    }
    .msg.user { align-self: flex-end; background: var(--user-bg); }
    .msg.bot { align-self: flex-start; background: var(--bot-bg); border: 1px solid var(--border); }
    .meta {
      margin-top: 8px;
      padding-top: 8px;
      border-top: 1px solid var(--border);
      font-size: 0.78rem;
      color: var(--muted);
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
    }
    .badge {
      padding: 2px 8px;
      border-radius: 999px;
      background: #1e293b;
      border: 1px solid var(--border);
      color: var(--accent);
    }
    .badge.ticket { color: var(--warn); border-color: var(--warn); }
    .fb-btn {
      background: transparent;
      border: 1px solid var(--border);
      color: var(--muted);
      border-radius: 4px;
      padding: 2px 7px;
      cursor: pointer;
      font-size: 0.75rem;
    }
    .fb-btn:hover { border-color: var(--accent); color: var(--text); }
    .quick-prompts {
      padding: 8px 20px;
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      border-top: 1px solid var(--border);
    }
    .chip {
      background: var(--bg);
      border: 1px solid var(--border);
      color: var(--muted);
      padding: 5px 10px;
      border-radius: 999px;
      font-size: 0.78rem;
      cursor: pointer;
    }
    .chip:hover { color: var(--text); border-color: var(--accent); }
    form {
      display: flex;
      gap: 10px;
      padding: 14px 20px;
      border-top: 1px solid var(--border);
    }
    input[type="text"] {
      flex: 1;
      background: var(--bg);
      border: 1px solid var(--border);
      color: var(--text);
      padding: 10px 14px;
      border-radius: 8px;
      font-size: 0.92rem;
    }
    button[type="submit"] {
      background: var(--accent-dark);
      color: white;
      border: none;
      padding: 10px 18px;
      border-radius: 8px;
      font-weight: 600;
      cursor: pointer;
    }
  </style>
</head>
<body>
  <div class="app">
    <header>
      <div>
        <h1>Enterprise IT Support AI</h1>
        <span>LangChain RAG &bull; Automated Triage &bull; Runbook Grounded</span>
      </div>
      <button class="btn-secondary" onclick="resetSession()">New Session</button>
    </header>
    <div id="messages" class="messages">
      <div class="msg bot">
        Hello! Describe your IT issue (VPN, password reset, access request, software, Wi-Fi,
        or hardware) and I will look up the enterprise runbook or open a triage ticket.
      </div>
    </div>
    <div class="quick-prompts">
      <button class="chip" onclick="sendQuick('My Cisco AnyConnect VPN is stuck with Error 412')">
        VPN Error 412
      </button>
      <button class="chip" onclick="sendQuick('I am locked out of my account after failed logins')">
        Account Lockout
      </button>
      <button class="chip" onclick="sendQuick('How do I install Docker Desktop?')">
        Install Docker
      </button>
      <button class="chip" onclick="sendQuick('My external monitor is not detected on the dock')">
        Monitor Issue
      </button>
    </div>
    <form id="chat-form">
      <input
        id="prompt"
        type="text"
        placeholder="Describe your IT issue..."
        autocomplete="off"
        required
      />
      <button type="submit">Send</button>
    </form>
  </div>
  <script>
    const sessionId = "web-" + Math.random().toString(36).slice(2, 8);
    const messagesEl = document.getElementById("messages");
    const form = document.getElementById("chat-form");
    const input = document.getElementById("prompt");

    function appendMsg(text, role, metaData) {
      const div = document.createElement("div");
      div.className = "msg " + role;
      div.textContent = text;
      if (metaData) {
        const meta = document.createElement("div");
        meta.className = "meta";
        const intentBadge = document.createElement("span");
        intentBadge.className = "badge";
        const pct = Math.round(metaData.confidence * 100);
        intentBadge.textContent = metaData.intent + " (" + pct + "%)";
        meta.appendChild(intentBadge);

        if (metaData.ticket) {
          const tBadge = document.createElement("span");
          tBadge.className = "badge ticket";
          tBadge.textContent = metaData.ticket.ticket_id + " -> " + metaData.ticket.assigned_queue;
          meta.appendChild(tBadge);
        }

        const up = document.createElement("button");
        up.className = "fb-btn";
        up.textContent = "Helpful";
        up.onclick = () => sendFeedback(
          metaData.interaction_id, "up", metaData.intent, metaData.escalated, up
        );

        const down = document.createElement("button");
        down.className = "fb-btn";
        down.textContent = "Not helpful";
        down.onclick = () => sendFeedback(
          metaData.interaction_id, "down", metaData.intent, metaData.escalated, down
        );

        meta.appendChild(up);
        meta.appendChild(down);
        div.appendChild(meta);
      }
      messagesEl.appendChild(div);
      messagesEl.scrollTop = messagesEl.scrollHeight;
    }

    async function sendFeedback(interactionId, rating, intent, escalated, btn) {
      await fetch("/api/feedback", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          interaction_id: interactionId,
          session_id: sessionId,
          rating,
          intent,
          escalated
        })
      });
      btn.textContent = rating === "up" ? "Saved (+)" : "Saved (-)";
      btn.disabled = true;
    }

    async function sendMessage(text) {
      appendMsg(text, "user");
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text, session_id: sessionId })
      });
      const data = await res.json();
      appendMsg(data.answer, "bot", data);
    }

    function sendQuick(text) { sendMessage(text); }

    async function resetSession() {
      await fetch("/api/reset", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId })
      });
      messagesEl.innerHTML = '<div class="msg bot">Session reset. How can I help you today?</div>';
    }

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const text = input.value.trim();
      if (!text) return;
      input.value = "";
      await sendMessage(text);
    });
  </script>
</body>
</html>
"""


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the FastAPI application."""
    cfg = settings or get_settings()
    agent = ITSupportAgent(settings=cfg)
    feedback_store = FeedbackStore(cfg.feedback_db_path)

    app = FastAPI(title="Enterprise IT Support Chatbot API", version="1.0.0")

    @app.get("/", response_class=HTMLResponse)
    def index() -> str:
        return _INDEX_HTML

    @app.get("/health")
    def health() -> dict[str, object]:
        return {
            "status": "ok",
            "provider": cfg.llm_provider,
            "runbook_chunks": len(agent.kb.documents),
        }

    @app.post("/api/chat", response_model=SupportResponse)
    def chat(payload: ChatRequest) -> SupportResponse:
        return agent.ask(payload.message, session_id=payload.session_id)

    @app.post("/api/reset")
    def reset(payload: ResetRequest) -> dict[str, str]:
        agent.reset_session(payload.session_id)
        return {"status": "reset", "session_id": payload.session_id}

    @app.post("/api/feedback")
    def submit_feedback(entry: FeedbackEntry) -> dict[str, object]:
        row_id = feedback_store.log_feedback(entry)
        return {"status": "recorded", "id": row_id}

    @app.get("/api/feedback/summary")
    def feedback_summary() -> dict[str, object]:
        return feedback_store.get_summary()

    return app


def run_server() -> None:
    """Run the FastAPI web server using Uvicorn."""
    cfg = get_settings()
    uvicorn.run(create_app(cfg), host=cfg.app_host, port=cfg.app_port)
