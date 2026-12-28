import os
os.environ.setdefault("TELEGRAM_WEBHOOK_SECRET", "test-secret")
os.environ.setdefault("TELEGRAM_ADMIN_IDS", "12345")

import app as market_app
from briefings import save_briefing


def test_health_endpoint():
    response = market_app.app.test_client().get("/health")
    assert response.status_code == 200
    assert response.json["ok"] is True


def test_webhook_rejects_invalid_secret():
    response = market_app.app.test_client().post("/telegram/webhook", json={})
    assert response.status_code == 401


def test_market_endpoint_rejects_non_usdt_symbol():
    response = market_app.app.test_client().get("/api/market/BTC")
    assert response.status_code == 400


def test_sample_command_is_available_to_non_admin_and_persists(monkeypatch):
    saved = []
    sent = []
    monkeypatch.setattr(
        market_app, "make_report",
        lambda symbols: ("sample report", [{"symbol": symbol} for symbol in symbols])
    )
    monkeypatch.setattr(
        market_app, "save_briefing",
        lambda *args: saved.append(args)
    )
    monkeypatch.setattr(
        market_app, "telegram_call",
        lambda method, payload: sent.append((method, payload))
    )

    response = market_app.app.test_client().post(
        "/telegram/webhook",
        headers={"X-Telegram-Bot-Api-Secret-Token": "test-secret"},
        json={"message": {
            "from": {"id": 67890},
            "chat": {"id": 67890},
            "text": "/sample BTCUSDT ETHUSDT"
        }}
    )

    assert response.status_code == 200
    assert len(saved) == 1
    assert saved[0][1:4] == (67890, 67890, ["BTCUSDT", "ETHUSDT"])
    assert sent[0][0] == "sendMessage"
    assert "sample report" in sent[0][1]["text"]


def test_sample_command_rejects_unsupported_symbols(monkeypatch):
    sent = []
    monkeypatch.setattr(
        market_app, "telegram_call",
        lambda method, payload: sent.append((method, payload))
    )
    response = market_app.app.test_client().post(
        "/telegram/webhook",
        headers={"X-Telegram-Bot-Api-Secret-Token": "test-secret"},
        json={"message": {
            "from": {"id": 67890},
            "chat": {"id": 67890},
            "text": "/sample BTCUSDT UNKNOWNUSDT"
        }}
    )
    assert response.status_code == 200
    assert "حداکثر ۳ نماد" in sent[0][1]["text"]


def test_briefing_is_persisted_across_database_connections(tmp_path):
    database = str(tmp_path / "briefings.sqlite3")
    save_briefing(
        "brief-1", 123, 123, ["BTCUSDT"], "report",
        [{"symbol": "BTCUSDT", "price": 100}], "2026-12-28T00:00:00+00:00",
        database_path=database
    )

    import sqlite3
    with sqlite3.connect(database) as connection:
        row = connection.execute(
            "SELECT id, user_id, symbols_json, report_text FROM briefings WHERE id = ?",
            ("brief-1",)
        ).fetchone()

    assert row == ("brief-1", "123", '["BTCUSDT"]', "report")
