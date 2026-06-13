import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import AssistantPanel from "../components/AssistantPanel.jsx";

describe("AssistantPanel", () => {
  const messages = [
    { role: "assistant", content: "Hi! Upload an image to get started." },
    { role: "user", content: "What's the risk level?" },
  ];

  it("renders the title and conversation messages", () => {
    render(<AssistantPanel title="Assistant" messages={messages} onSend={vi.fn()} loading={false} />);

    expect(screen.getByText("Assistant")).toBeInTheDocument();
    expect(screen.getByText(/Upload an image to get started/)).toBeInTheDocument();
    expect(screen.getByText(/What's the risk level/)).toBeInTheDocument();
  });

  it("sends a message and clears the input", () => {
    const onSend = vi.fn();
    render(<AssistantPanel title="Assistant" messages={messages} onSend={onSend} loading={false} />);

    const input = screen.getByTestId("chat-input");
    fireEvent.change(input, { target: { value: "Is it severe?" } });
    fireEvent.click(screen.getByTestId("chat-send"));

    expect(onSend).toHaveBeenCalledWith("Is it severe?");
    expect(input.value).toBe("");
  });

  it("disables sending while loading", () => {
    render(<AssistantPanel title="Assistant" messages={messages} onSend={vi.fn()} loading={true} />);

    expect(screen.getByText(/Thinking/)).toBeInTheDocument();
    expect(screen.getByTestId("chat-send")).toBeDisabled();
  });

  it("does not send empty messages", () => {
    const onSend = vi.fn();
    render(<AssistantPanel title="Assistant" messages={messages} onSend={onSend} loading={false} />);

    expect(screen.getByTestId("chat-send")).toBeDisabled();
    fireEvent.click(screen.getByTestId("chat-send"));
    expect(onSend).not.toHaveBeenCalled();
  });
});
