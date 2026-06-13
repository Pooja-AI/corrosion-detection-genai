import { useEffect, useRef, useState } from "react";

/**
 * AssistantPanel
 *
 * Right-hand chat panel. Renders the conversation (`messages`) and a text
 * input for follow-up questions. The welcome message and title text are
 * passed in dynamically from the backend `/config` response.
 */
export default function AssistantPanel({ title, messages, onSend, loading }) {
  const [input, setInput] = useState("");
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSubmit = (event) => {
    event.preventDefault();
    const trimmed = input.trim();
    if (!trimmed || loading) return;
    onSend(trimmed);
    setInput("");
  };

  return (
    <div className="assistant-panel">
      <div className="assistant-header">
        <h2>{title || "Assistant"}</h2>
      </div>

      <div className="assistant-messages" data-testid="chat-messages">
        {messages.map((msg, idx) => (
          <div key={idx} className={`chat-message chat-${msg.role}`}>
            <pre>{msg.content}</pre>
          </div>
        ))}
        {loading && (
          <div className="chat-message chat-assistant chat-loading">
            <pre>Thinking…</pre>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form className="assistant-input" onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder="Enter your query"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          data-testid="chat-input"
        />
        <button type="submit" disabled={loading || !input.trim()} data-testid="chat-send">
          Send
        </button>
      </form>
    </div>
  );
}
