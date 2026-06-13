import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import {
  checkHealth,
  fetchConfig,
  fetchPlants,
  fetchAssets,
  predictImage,
  sendChatMessage,
} from "../api.js";

describe("api client", () => {
  const originalFetch = global.fetch;

  beforeEach(() => {
    global.fetch = vi.fn();
  });

  afterEach(() => {
    global.fetch = originalFetch;
  });

  it("checkHealth returns parsed JSON on success", async () => {
    global.fetch.mockResolvedValue({
      ok: true,
      json: async () => ({ status: "ok" }),
    });

    const result = await checkHealth();
    expect(result).toEqual({ status: "ok" });
  });

  it("fetchConfig throws on a non-ok response", async () => {
    global.fetch.mockResolvedValue({ ok: false, status: 500, json: async () => ({}) });

    await expect(fetchConfig()).rejects.toThrow(/Failed to fetch config/);
  });

  it("fetchPlants returns the plant list", async () => {
    const plants = [{ id: "PLANT-001", name: "Refinery Plant 1" }];
    global.fetch.mockResolvedValue({ ok: true, json: async () => plants });

    const result = await fetchPlants();
    expect(result).toEqual(plants);
  });

  it("fetchAssets requests the correct plant-scoped URL", async () => {
    const assets = [{ id: "ASSET-001", name: "Storage Tank A1" }];
    global.fetch.mockResolvedValue({ ok: true, json: async () => assets });

    const result = await fetchAssets("PLANT-001");
    expect(result).toEqual(assets);
    expect(global.fetch).toHaveBeenCalledWith(
      expect.stringContaining("/plants/PLANT-001/assets")
    );
  });

  it("predictImage posts a FormData with the file, plant_id, and asset_id", async () => {
    const mockResult = {
      detections: [],
      summary: { num_detections: 0, risk_level: "Low" },
      inspection_report: "No corrosion regions were detected in the image.",
    };

    global.fetch.mockResolvedValue({ ok: true, json: async () => mockResult });

    const file = new File(["dummy"], "sample.jpg", { type: "image/jpeg" });
    const result = await predictImage(file, "PLANT-001", "ASSET-001");

    expect(result).toEqual(mockResult);
    const [, options] = global.fetch.mock.calls[0];
    expect(options.method).toBe("POST");
    expect(options.body).toBeInstanceOf(FormData);
    expect(options.body.get("plant_id")).toBe("PLANT-001");
    expect(options.body.get("asset_id")).toBe("ASSET-001");
  });

  it("predictImage surfaces the backend error detail on failure", async () => {
    global.fetch.mockResolvedValue({
      ok: false,
      status: 400,
      json: async () => ({ detail: "File must be an image" }),
    });

    const file = new File(["dummy"], "sample.txt", { type: "text/plain" });
    await expect(predictImage(file)).rejects.toThrow("File must be an image");
  });

  it("sendChatMessage posts JSON with message, plant_id, asset_id, history", async () => {
    global.fetch.mockResolvedValue({ ok: true, json: async () => ({ reply: "Hello!" }) });

    const result = await sendChatMessage("Hi", "PLANT-001", "ASSET-001", []);
    expect(result).toEqual({ reply: "Hello!" });

    const [, options] = global.fetch.mock.calls[0];
    const body = JSON.parse(options.body);
    expect(body.message).toBe("Hi");
    expect(body.plant_id).toBe("PLANT-001");
    expect(body.asset_id).toBe("ASSET-001");
    expect(body.history).toEqual([]);
  });
});
