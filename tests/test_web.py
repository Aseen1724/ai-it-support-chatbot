"""API integration tests for the FastAPI web interface."""

from pathlib import Path

from fastapi.testclient import TestClient

from it_support_bot.config import Settings
from it_support_bot.web import create_app


def test_web_api_chat_and_feedback_flow(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    settings = Settings(
        llm_provider="offline",
        runbooks_dir=root / "data" / "runbooks",
        feedback_db_path=tmp_path / "feedback.db",
    )
    client = TestClient(create_app(settings))

    home = client.get("/")
    assert home.status_code == 200
    assert "Enterprise IT Support AI" in home.text

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    chat_res = client.post(
        "/api/chat",
        json={"message": "My VPN is stuck with Error 412", "session_id": "web-test"},
    )
    assert chat_res.status_code == 200
    body = chat_res.json()
    assert body["intent"] == "vpn_connectivity"

    fb_res = client.post(
        "/api/feedback",
        json={
            "interaction_id": body["interaction_id"],
            "session_id": "web-test",
            "rating": "up",
            "intent": body["intent"],
            "escalated": body["escalated"],
        },
    )
    assert fb_res.status_code == 200
    assert fb_res.json()["status"] == "recorded"

    summary_res = client.get("/api/feedback/summary")
    assert summary_res.status_code == 200
    assert summary_res.json()["total_feedback"] == 1

    reset_res = client.post("/api/reset", json={"session_id": "web-test"})
    assert reset_res.status_code == 200
    assert reset_res.json()["status"] == "reset"
