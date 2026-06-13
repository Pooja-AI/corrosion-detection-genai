import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import App from "../App.jsx";

const mockConfig = {
  project: { name: "corrosion-detection-genai", version: "0.1.0" },
  vision_model: {
    type: "yolo",
    confidence_threshold: 0.35,
    classes: ["no_corrosion", "mild_corrosion", "moderate_corrosion", "severe_corrosion"],
    image_size: 640,
  },
  llm_module: { provider: "anthropic", model_name: "claude-sonnet-4-6" },
  chat: { welcome_message: "Hi! Select a plant and asset, then upload an image." },
};

const mockPlants = [
  { id: "PLANT-001", name: "Refinery Plant 1" },
  { id: "PLANT-002", name: "Refinery Plant 2" },
];

const mockAssets = [{ id: "ASSET-001", name: "Storage Tank A1" }];

const mockPredictResult = {
  image_path: "/tmp/sample.jpg",
  timestamp: "2026-06-13T00:00:00Z",
  detections: [
    { bbox: [10, 20, 100, 200], label: "moderate_corrosion", confidence: 0.8 },
  ],
  summary: { num_detections: 1, risk_level: "High" },
  inspection_report: "1. Summary\nSome corrosion was found.",
  plant_id: "PLANT-001",
  asset_id: "ASSET-001",
};

describe("App", () => {
  const originalFetch = global.fetch;

  beforeEach(() => {
    global.fetch = vi.fn((url) => {
      const u = String(url);
      if (u.includes("/config")) {
        return Promise.resolve({ ok: true, json: async () => mockConfig });
      }
      if (u.includes("/plants/PLANT-001/assets")) {
        return Promise.resolve({ ok: true, json: async () => mockAssets });
      }
      if (u.endsWith("/plants")) {
        return Promise.resolve({ ok: true, json: async () => mockPlants });
      }
      if (u.includes("/predict")) {
        return Promise.resolve({ ok: true, json: async () => mockPredictResult });
      }
      if (u.includes("/chat")) {
        return Promise.resolve({ ok: true, json: async () => ({ reply: "It's High risk." }) });
      }
      return Promise.resolve({ ok: true, json: async () => ({}) });
    });
  });

  afterEach(() => {
    global.fetch = originalFetch;
  });

  it("loads config, plants, and shows the welcome message", async () => {
    render(<App />);

    expect(await screen.findByText(/Hi! Select a plant and asset/i)).toBeInTheDocument();
    expect(await screen.findByText(/Refinery Plant 1/)).toBeInTheDocument();
  });

  it("loads assets dynamically when a plant is selected", async () => {
    render(<App />);

    await screen.findByText(/Refinery Plant 1/);

    fireEvent.change(screen.getByTestId("plant-select"), {
      target: { value: "PLANT-001" },
    });

    expect(await screen.findByText(/Storage Tank A1/)).toBeInTheDocument();
  });

  it("uploads an image and shows the analysis result in the assistant panel", async () => {
    render(<App />);
    await screen.findByText(/Hi! Select a plant and asset/i);

    const file = new File(["dummy"], "sample.jpg", { type: "image/jpeg" });
    fireEvent.change(screen.getByTestId("file-input"), { target: { files: [file] } });

    await waitFor(() => {
      expect(screen.getByTestId("preview-image")).toHaveAttribute("src");
    });

    expect(await screen.findByText(/Detected 1 region\(s\) of interest/)).toBeInTheDocument();
    expect(await screen.findByText(/High/)).toBeInTheDocument();
  });

  it("sends a chat message and displays the assistant's reply", async () => {
    render(<App />);
    await screen.findByText(/Hi! Select a plant and asset/i);

    fireEvent.change(screen.getByTestId("chat-input"), {
      target: { value: "What's the risk level?" },
    });
    fireEvent.click(screen.getByTestId("chat-send"));

    expect(await screen.findByText(/It's High risk\./)).toBeInTheDocument();
  });
});
