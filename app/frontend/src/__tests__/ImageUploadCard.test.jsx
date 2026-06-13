import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import ImageUploadCard from "../components/ImageUploadCard.jsx";

describe("ImageUploadCard", () => {
  it("renders the browse button and upload label", () => {
    render(<ImageUploadCard onFileSelect={vi.fn()} />);
    expect(screen.getByText(/Upload the Image/i)).toBeInTheDocument();
    expect(screen.getByTestId("browse-button")).toBeInTheDocument();
  });

  it("calls onFileSelect when a file is chosen", () => {
    const onFileSelect = vi.fn();
    render(<ImageUploadCard onFileSelect={onFileSelect} />);

    const file = new File(["dummy"], "sample.jpg", { type: "image/jpeg" });
    const input = screen.getByTestId("file-input");

    fireEvent.change(input, { target: { files: [file] } });

    expect(onFileSelect).toHaveBeenCalledWith(file);
  });

  it("disables the browse button when disabled prop is set", () => {
    render(<ImageUploadCard onFileSelect={vi.fn()} disabled />);
    expect(screen.getByTestId("browse-button")).toBeDisabled();
    expect(screen.getByText(/Select a plant and asset first/i)).toBeInTheDocument();
  });
});
