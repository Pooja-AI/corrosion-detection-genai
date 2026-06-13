/**
 * Centralized API client for the corrosion-detection-genai backend.
 *
 * The backend base URL is read dynamically from the `VITE_API_URL`
 * environment variable (see `.env.example`), so it is never hardcoded.
 */

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function handleJsonResponse(response, fallbackError) {
  if (!response.ok) {
    let detail = fallbackError;
    try {
      const errorBody = await response.json();
      detail = errorBody.detail || detail;
    } catch {
      // ignore JSON parse errors
    }
    throw new Error(detail);
  }
  return response.json();
}

export async function checkHealth() {
  const response = await fetch(`${API_URL}/health`);
  return handleJsonResponse(response, `Health check failed with status ${response.status}`);
}

export async function fetchConfig() {
  const response = await fetch(`${API_URL}/config`);
  return handleJsonResponse(response, `Failed to fetch config: ${response.status}`);
}

export async function fetchPlants() {
  const response = await fetch(`${API_URL}/plants`);
  return handleJsonResponse(response, `Failed to fetch plants: ${response.status}`);
}

export async function fetchAssets(plantId) {
  const response = await fetch(`${API_URL}/plants/${encodeURIComponent(plantId)}/assets`);
  return handleJsonResponse(response, `Failed to fetch assets: ${response.status}`);
}

export async function predictImage(file, plantId, assetId) {
  const formData = new FormData();
  formData.append("file", file);
  if (plantId) formData.append("plant_id", plantId);
  if (assetId) formData.append("asset_id", assetId);

  const response = await fetch(`${API_URL}/predict`, {
    method: "POST",
    body: formData,
  });

  return handleJsonResponse(response, `Prediction request failed with status ${response.status}`);
}

export async function sendChatMessage(message, plantId, assetId, history) {
  const response = await fetch(`${API_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message,
      plant_id: plantId || null,
      asset_id: assetId || null,
      history: history || [],
    }),
  });

  return handleJsonResponse(response, `Chat request failed with status ${response.status}`);
}

export { API_URL };
