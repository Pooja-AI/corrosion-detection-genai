import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import ImagePreview from "../components/ImagePreview.jsx";

describe("ImagePreview", () => {
  it("shows a placeholder when no image has been uploaded", () => {
    render(<ImagePreview previewUrl={null} detections={[]} imageSize={[640, 640]} />);
    expect(screen.getByText(/No image uploaded yet/i)).toBeInTheDocument();
  });

  it("renders the uploaded image", () => {
    render(
      <ImagePreview previewUrl="blob:mock-url" detections={[]} imageSize={[640, 640]} />
    );
    expect(screen.getByTestId("preview-image")).toHaveAttribute("src", "blob:mock-url");
  });

  it("renders a detection overlay with bounding boxes", () => {
    const detections = [
      { bbox: [10, 20, 100, 200], label: "moderate_corrosion", confidence: 0.8 },
    ];

    render(
      <ImagePreview previewUrl="blob:mock-url" detections={detections} imageSize={[640, 640]} />
    );

    expect(screen.getByTestId("detection-overlay")).toBeInTheDocument();
    expect(screen.getByText(/moderate corrosion/i)).toBeInTheDocument();
  });
});
