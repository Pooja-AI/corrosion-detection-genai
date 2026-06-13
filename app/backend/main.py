"""
FastAPI backend for the corrosion-detection-genai service.

All settings (host, port, title, CORS origins, model thresholds, LLM
provider/model, plant/asset registry, chat prompts, etc.) are loaded
dynamically from `configs/config.yaml` via `utils.config_loader`, with
optional environment-variable overrides.

Endpoints
---------
GET  /health                          - basic health check
GET  /config                          - active (non-sensitive) configuration
GET  /plants                          - list of plants (id, name)
GET  /plants/{plant_id}/assets        - list of assets for a plant
POST /predict                         - run corrosion detection + report
POST /chat                            - ask the assistant a follow-up question
"""

import os
import tempfile
from typing import List, Optional

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from pipelines.inference_pipeline import InferencePipeline
from models.llm_module.llm_reasoning import CorrosionLLMReasoner
from utils.config_loader import get_config
from utils.logger import log

config = get_config()
backend_cfg = config.get("backend", {})
chat_cfg = config.get("chat", {})

app = FastAPI(
    title=backend_cfg.get("title", "Corrosion Detection GenAI API"),
    description=backend_cfg.get("description", ""),
    version=backend_cfg.get("version", config.get("project", {}).get("version", "0.1.0")),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=backend_cfg.get("cors_origins", ["*"]),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_pipeline = None
_chat_reasoner = None

# In-memory store of the most recent detection result per (plant_id, asset_id)
# key. This is intentionally simple - swap for a database/cache in production.
_session_store = {}


def get_pipeline() -> InferencePipeline:
    """Lazily initialize the inference pipeline (singleton)."""
    global _pipeline
    if _pipeline is None:
        _pipeline = InferencePipeline(config=get_config())
    return _pipeline


def get_chat_reasoner() -> CorrosionLLMReasoner:
    global _chat_reasoner
    if _chat_reasoner is None:
        llm_cfg = config["llm_module"]
        _chat_reasoner = CorrosionLLMReasoner(
            provider=llm_cfg["provider"],
            model_name=llm_cfg["model_name"],
            system_prompt=chat_cfg.get("system_prompt", llm_cfg["system_prompt"]),
            temperature=llm_cfg["temperature"],
            max_tokens=llm_cfg["max_tokens"],
        )
    return _chat_reasoner


def _session_key(plant_id: Optional[str], asset_id: Optional[str]) -> str:
    return f"{plant_id or 'unknown'}::{asset_id or 'unknown'}"


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/config")
def get_active_config():
    """Expose non-sensitive, dynamic configuration to clients (e.g., the
    React frontend can use this to discover supported classes, thresholds,
    and the chat welcome message without hardcoding them)."""
    return {
        "project": config.get("project", {}),
        "vision_model": {
            "type": config["vision_model"]["type"],
            "confidence_threshold": config["vision_model"]["confidence_threshold"],
            "classes": config["vision_model"]["classes"],
            "image_size": config["vision_model"]["image_size"],
        },
        "llm_module": {
            "provider": config["llm_module"]["provider"],
            "model_name": config["llm_module"]["model_name"],
        },
        "chat": {
            "welcome_message": chat_cfg.get("welcome_message", ""),
        },
    }


@app.get("/plants")
def list_plants():
    """Return the configured list of plants (id + name only)."""
    plants = config.get("plants", [])
    return [{"id": p["id"], "name": p.get("name", p["id"])} for p in plants]


@app.get("/plants/{plant_id}/assets")
def list_assets(plant_id: str):
    """Return the assets configured for a given plant id."""
    plants = config.get("plants", [])
    for plant in plants:
        if plant["id"] == plant_id:
            assets = plant.get("assets", [])
            return [{"id": a["id"], "name": a.get("name", a["id"])} for a in assets]

    raise HTTPException(status_code=404, detail=f"Plant '{plant_id}' not found")


@app.post("/predict")
async def predict(
    file: UploadFile = File(...),
    plant_id: Optional[str] = Form(None),
    asset_id: Optional[str] = Form(None),
):
    """
    Accepts an image file (plus optional plant_id/asset_id), runs corrosion
    detection + LLM reasoning, and returns the combined results as JSON.
    The result is cached in-memory so `/chat` can answer follow-up
    questions about it.
    """
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    suffix = os.path.splitext(file.filename or "upload.jpg")[1] or ".jpg"
    tmp_path = None

    try:
        contents = await file.read()
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(contents)
            tmp_path = tmp.name

        pipeline = get_pipeline()
        result = pipeline.run(tmp_path)
        result["plant_id"] = plant_id
        result["asset_id"] = asset_id

        _session_store[_session_key(plant_id, asset_id)] = result

        return result
    except Exception as e:
        log.exception("Error during prediction")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    plant_id: Optional[str] = None
    asset_id: Optional[str] = None
    history: Optional[List[ChatMessage]] = None


@app.post("/chat")
def chat(request: ChatRequest):
    """
    Ask the assistant a follow-up question. If a detection result exists
    for the given plant_id/asset_id, it is used as context so the assistant
    can answer questions grounded in the latest analysis.
    """
    reasoner = get_chat_reasoner()
    context = _session_store.get(_session_key(request.plant_id, request.asset_id))

    history = (
        [{"role": m.role, "content": m.content} for m in request.history]
        if request.history
        else None
    )

    reply = reasoner.chat(message=request.message, context=context, history=history)

    return {"reply": reply}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.backend.main:app",
        host=backend_cfg.get("host", "0.0.0.0"),
        port=backend_cfg.get("port", 8000),
        reload=backend_cfg.get("reload", True),
    )
