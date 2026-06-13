# Corrosion Detection GenAI

An end-to-end multimodal system that combines a computer-vision model (CNN / YOLO / ViT)
for detecting corrosion in images of metal structures with a Generative AI / LLM
reasoning layer that produces human-readable inspection reports, severity
assessments, maintenance recommendations, and an interactive chat **Assistant**.

## UI Overview

The frontend is a single-page React app with three panels:

1. **Sidebar (left)** – "Select Plant ID" / "Select Asset ID" dropdowns
   (populated dynamically from `/plants` and `/plants/{id}/assets`) and an
   "Upload the Image" card with a "Browse here" button.
2. **Image panel (center)** – shows the uploaded inspection image with
   detected corrosion regions overlaid as bounding boxes.
3. **Assistant (right)** – a chat panel that automatically summarizes the
   detection results after an image is analyzed, and lets the user ask
   follow-up questions grounded in that result.

## Project Structure

```
corrosion-detection-genai/
│
├── app/
│   ├── frontend/                  # React (Vite) UI
│   │   ├── src/
│   │   │   ├── components/        # Header, PlantAssetSelector, ImageUploadCard,
│   │   │   │                       # ImagePreview, AssistantPanel
│   │   │   ├── __tests__/          # Vitest + React Testing Library tests
│   │   │   ├── api.js              # Backend API client (dynamic VITE_API_URL)
│   │   │   ├── App.jsx
│   │   │   └── index.css
│   │   ├── .env.example
│   │   ├── package.json
│   │   ├── vite.config.js
│   │   └── Dockerfile
│   └── backend/                   # FastAPI service
│       └── main.py
│
├── models/
│   ├── vision_model/              # CNN / YOLO / ViT for corrosion detection
│   ├── llm_module/                 # GenAI / LLM prompts + chat reasoning
│
├── data/
│   ├── raw_images/
│   ├── processed/
│
├── pipelines/
│   ├── preprocessing.py
│   ├── inference_pipeline.py
│   ├── multimodal_fusion.py
│
├── utils/
│   ├── config_loader.py            # Central, dynamic config (+ env overrides)
│   ├── image_utils.py
│   ├── text_utils.py
│   ├── logger.py
│
├── configs/
│   ├── config.yaml                 # All dynamic values: paths, model, LLM,
│   │                                # backend, plants/assets, chat prompts
│
├── tests/                          # pytest unit tests (backend + pipeline)
│   ├── conftest.py
│   ├── test_api.py
│   ├── test_config_loader.py
│   ├── test_image_utils.py
│   ├── test_text_utils.py
│   ├── test_vision_model.py
│   ├── test_llm_reasoning.py
│   ├── test_multimodal_fusion.py
│   └── test_inference_pipeline.py
│
├── notebooks/
│   ├── exploration.ipynb
│
├── docs/
│   ├── architecture.png
│   ├── api_docs.md
│
├── pytest.ini
├── requirements.txt
├── Dockerfile                       # Backend image
├── docker-compose.yml               # Backend + frontend
└── main.py                          # CLI entrypoint
```

## Configuration (everything is dynamic)

All runtime values live in `configs/config.yaml`:

- `vision_model` – model type/weights/thresholds/classes/image size
- `llm_module` – LLM provider, model name, temperature, system prompt
- `backend` – host, port, title, CORS origins
- `plants` – the plant/asset registry shown in the UI dropdowns
- `chat` – the assistant's welcome message and system prompt

Any value can be overridden via environment variables using the
`CDG_<SECTION>_<KEY>` convention (see `utils/config_loader.py`), e.g.:

```bash
export CDG_BACKEND_PORT=9000
export CDG_VISION_MODEL_DEVICE=cuda
export CDG_LLM_MODULE_MODEL_NAME=claude-opus-4-7
export ANTHROPIC_API_KEY=sk-ant-...
```

The React frontend reads its backend URL from `VITE_API_URL`
(`app/frontend/.env.example`), and also calls `GET /config` at startup to
pick up the welcome message, model name, classes, etc.

## Local Development

### 1. Backend (FastAPI)

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

uvicorn app.backend.main:app --reload --port 8000
```

The API docs are available at `http://localhost:8000/docs`.

### 2. Frontend (React + Vite)

```bash
cd app/frontend
cp .env.example .env       # adjust VITE_API_URL if needed
npm install
npm run dev
```

Open `http://localhost:5173`.

### 3. CLI (no UI)

```bash
python main.py --image data/raw_images/sample.jpg
```

## Testing

### Backend / pipeline unit tests (pytest)

```bash
pip install -r requirements.txt
pytest
```

Runs fully offline: the vision model uses a stub (no detections) if no
weights file is present, and the LLM module uses a deterministic offline
fallback if no API key is configured.

### Frontend unit tests (Vitest + React Testing Library)

```bash
cd app/frontend
npm install
npm test
```

## Deployment

### Docker Compose (backend + frontend)

```bash
docker compose up --build
```

- Backend: `http://localhost:8000`
- Frontend: `http://localhost:5173`

### Individual images

```bash
# Backend
docker build -t corrosion-backend .
docker run -p 8000:8000 --env-file .env corrosion-backend

# Frontend
docker build -t corrosion-frontend ./app/frontend \
  --build-arg VITE_API_URL=https://your-backend-host
docker run -p 5173:5173 corrosion-frontend
```

## API Reference

See `docs/api_docs.md` for full endpoint documentation:

- `GET  /health` – health check
- `GET  /config` – active configuration (models, classes, chat welcome message)
- `GET  /plants` – list of plants
- `GET  /plants/{plant_id}/assets` – assets for a plant
- `POST /predict` – upload an image (+ optional `plant_id`/`asset_id`) →
  detections, risk level, AI inspection report
- `POST /chat` – ask the assistant a follow-up question, grounded in the
  latest `/predict` result for that plant/asset

## How It Works

1. **Preprocessing** (`pipelines/preprocessing.py`) – resizes/normalizes images.
2. **Vision Model** (`models/vision_model/`) – detects corrosion regions,
   classifies severity, outputs bounding boxes + confidence scores.
3. **LLM Reasoning** (`models/llm_module/`) – generates a structured
   inspection report and powers the conversational Assistant.
4. **Multimodal Fusion** (`pipelines/multimodal_fusion.py`) – combines
   vision + LLM outputs into a single response.
5. **FastAPI Backend** – exposes `/predict`, `/chat`, `/plants`, `/config`.
6. **React Frontend** – three-panel UI (plant/asset selection + upload,
   image preview with overlay, assistant chat).

## License
MIT
