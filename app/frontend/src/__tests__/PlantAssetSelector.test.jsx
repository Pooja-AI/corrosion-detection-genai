import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import PlantAssetSelector from "../components/PlantAssetSelector.jsx";

const plants = [
  { id: "PLANT-001", name: "Refinery Plant 1" },
  { id: "PLANT-002", name: "Refinery Plant 2" },
];

const assets = [
  { id: "ASSET-001", name: "Storage Tank A1" },
  { id: "ASSET-002", name: "Pipeline Segment B2" },
];

describe("PlantAssetSelector", () => {
  it("renders plant options dynamically", () => {
    render(
      <PlantAssetSelector
        plants={plants}
        assets={[]}
        selectedPlant=""
        selectedAsset=""
        onPlantChange={vi.fn()}
        onAssetChange={vi.fn()}
      />
    );

    expect(screen.getByText(/Refinery Plant 1/)).toBeInTheDocument();
    expect(screen.getByText(/Refinery Plant 2/)).toBeInTheDocument();
  });

  it("disables the asset select until a plant is chosen", () => {
    render(
      <PlantAssetSelector
        plants={plants}
        assets={[]}
        selectedPlant=""
        selectedAsset=""
        onPlantChange={vi.fn()}
        onAssetChange={vi.fn()}
      />
    );

    expect(screen.getByTestId("asset-select")).toBeDisabled();
  });

  it("calls onPlantChange and renders assets once a plant is selected", () => {
    const onPlantChange = vi.fn();

    render(
      <PlantAssetSelector
        plants={plants}
        assets={assets}
        selectedPlant="PLANT-001"
        selectedAsset=""
        onPlantChange={onPlantChange}
        onAssetChange={vi.fn()}
      />
    );

    fireEvent.change(screen.getByTestId("plant-select"), {
      target: { value: "PLANT-002" },
    });
    expect(onPlantChange).toHaveBeenCalledWith("PLANT-002");

    expect(screen.getByTestId("asset-select")).not.toBeDisabled();
    expect(screen.getByText(/Storage Tank A1/)).toBeInTheDocument();
  });
});
