"""
Unit tests for the FastAPI backend (app/backend/main.py).

Uses FastAPI's TestClient. The vision model runs in stub mode (no trained
weights present) and the LLM reasoner runs in offline-fallback mode (no API
key configured), so these tests run fully offline.
"""

import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image


@pytest.fixture
def client(monkeypatch):
    # Ensure offline fallback for the LLM module during API tests
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    from app.backend import main as backend_main

    # Reset cached singletons / session store between tests
    backend_main._pipeline = None
    backend_main._chat_reasoner = None
    backend_main._session_store.clear()

    return TestClient(backend_main.app)


def _make_image_bytes():
    image = Image.new("RGB", (320, 240), color=(100, 100, 100))
    buf = io.BytesIO()
    image.save(buf, format="JPEG")
    buf.seek(0)
    return buf


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_get_config(client, config):
    response = client.get("/config")
    assert response.status_code == 200

    data = response.json()
    assert data["vision_model"]["type"] == config["vision_model"]["type"]
    assert data["vision_model"]["classes"] == config["vision_model"]["classes"]
    assert data["llm_module"]["provider"] == config["llm_module"]["provider"]
    assert "welcome_message" in data["chat"]


def test_list_plants(client, config):
    response = client.get("/plants")
    assert response.status_code == 200

    data = response.json()
    expected_ids = [p["id"] for p in config.get("plants", [])]
    assert [p["id"] for p in data] == expected_ids


def test_list_assets_for_plant(client, config):
    first_plant = config["plants"][0]
    response = client.get(f"/plants/{first_plant['id']}/assets")
    assert response.status_code == 200

    data = response.json()
    expected_ids = [a["id"] for a in first_plant.get("assets", [])]
    assert [a["id"] for a in data] == expected_ids


def test_list_assets_unknown_plant(client):
    response = client.get("/plants/DOES-NOT-EXIST/assets")
    assert response.status_code == 404


def test_predict_with_valid_image(client, config):
    image_bytes = _make_image_bytes()
    plant_id = config["plants"][0]["id"]
    asset_id = config["plants"][0]["assets"][0]["id"]

    response = client.post(
        "/predict",
        files={"file": ("sample.jpg", image_bytes, "image/jpeg")},
        data={"plant_id": plant_id, "asset_id": asset_id},
    )

    assert response.status_code == 200
    data = response.json()

    assert "detections" in data
    assert "summary" in data
    assert "inspection_report" in data
    assert "risk_level" in data["summary"]
    assert data["plant_id"] == plant_id
    assert data["asset_id"] == asset_id


def test_predict_rejects_non_image_file(client):
    response = client.post(
        "/predict",
        files={"file": ("not_an_image.txt", io.BytesIO(b"hello"), "text/plain")},
    )

    assert response.status_code == 400
    assert "image" in response.json()["detail"].lower()


def test_chat_without_prior_prediction(client):
    response = client.post(
        "/chat",
        json={"message": "What's the corrosion status?", "plant_id": "PLANT-001", "asset_id": "ASSET-001"},
    )

    assert response.status_code == 200
    data = response.json()
    assert "reply" in data
    assert "upload an inspection image" in data["reply"].lower()


def test_chat_with_prior_prediction(client, config):
    plant_id = config["plants"][0]["id"]
    asset_id = config["plants"][0]["assets"][0]["id"]

    # Run a prediction first to populate the session store
    image_bytes = _make_image_bytes()
    client.post(
        "/predict",
        files={"file": ("sample.jpg", image_bytes, "image/jpeg")},
        data={"plant_id": plant_id, "asset_id": asset_id},
    )

    response = client.post(
        "/chat",
        json={"message": "What's the risk level?", "plant_id": plant_id, "asset_id": asset_id},
    )

    assert response.status_code == 200
    data = response.json()
    assert "reply" in data
    assert len(data["reply"]) > 0
