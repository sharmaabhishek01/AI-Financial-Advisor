import { useEffect, useRef, useState } from "react";
import axios from "axios";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { FaArrowUp, FaRegClock, FaRegCopy, FaTrash } from "react-icons/fa";
import "./Chat.css";

const SUGGESTIONS = [
  "Which stocks are good for long term investment?",
  "How does SIP investment work?",
  "What is the difference between mutual funds and stocks?",
  "How can I save tax through investments?",
];

const markdownComponents = {
  a: ({ node, ...props }) => <a target="_blank" rel="noopener noreferrer" {...props} />,
  table: ({ node, ...props }) => (
    <div className="table-scroll">
      <table {...props} />
    </div>
  ),
};

// 0.8 -> "0.8 s", 3.42 -> "3.4 s", 75 -> "1 min 15 s"
function formatSeconds(seconds) {
  if (seconds < 10) return `${seconds.toFixed(1)} s`;
  if (seconds < 60) return `${Math.round(seconds)} s`;
  return `${Math.floor(seconds / 60)} min ${Math.round(seconds % 60)} s`;
}

function loadMessages() {
  try {
    return JSON.parse(sessionStorage.getItem("chat")) || [];
  } catch {
    return [];
  }
}

function Chat() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState(loadMessages);
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(null);
  const endRef = useRef(null);

  // Keep the chat while moving between pages, and follow the newest message
  useEffect(() => {
    sessionStorage.setItem("chat", JSON.stringify(messages));
  }, [messages]);

  useEffect(() => {
    if (messages.length) endRef.current?.scrollIntoView({ block: "end" });
  }, [messages, loading]);

  const ask = async (text) => {
    const userQuestion = text.trim();
    if (!userQuestion || loading) return;

    // Recent conversation, so follow-up questions make sense
    const history = messages
      .filter((m) => m.type === "user" || m.type === "ai")
      .slice(-6)
      .map((m) => ({ role: m.type === "user" ? "user" : "assistant", text: m.text }));

    setMessages((prev) => [...prev, { type: "user", text: userQuestion }]);
    setQuestion("");
    setLoading(true);

    try {
      const startedAt = performance.now();
      const { data } = await axios.post("/chat", { question: userQuestion, history });
      const roundTrip = (performance.now() - startedAt) / 1000;

      setMessages((prev) => [
        ...prev,
        {
          type: "ai",
          text: data.answer,
          // Time the AI model took; live-price answers have no model, so show the total
          seconds: data.model_seconds ?? data.total_seconds ?? roundTrip,
          model: data.model ?? null,
        },
      ]);
    } catch (error) {
      const text = error.response?.status === 502
        ? error.response.data.detail
        : error.response
          ? "The advisor couldn't answer that. Check the backend terminal for the error."
          : "Can't reach the server. Make sure the backend is running.";
      setMessages((prev) => [...prev, { type: "error", text, retry: userQuestion }]);
    } finally {
      setLoading(false);
    }
  };

  const copy = async (text, index) => {
    await navigator.clipboard.writeText(text);
    setCopied(index);
  };

  const onKeyDown = (event) => {
    // Enter sends, Shift+Enter starts a new line
    if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
      event.preventDefault();
      ask(question);
    }
  };

  return (
    <div className="chat">
      <div className="chat-scroll">
        <div className="chat-column">
          {messages.length === 0 ? (
            <div className="chat-welcome">
              <h1>Hi, I'm your AI Finance Advisor</h1>
              <p>Ask about stocks, mutual funds, SIPs, tax or personal finance.</p>
              <div className="chat-suggestions">
                {SUGGESTIONS.map((s) => (
                  <button key={s} type="button" onClick={() => ask(s)}>
                    {s}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <button type="button" className="chat-clear" onClick={() => setMessages([])} disabled={loading}>
              <FaTrash /> Clear chat
            </button>
          )}

          {messages.map((msg, index) => (
            <div key={index} className={`msg ${msg.type}`}>
              {msg.type === "ai" ? (
                <>
                  <ReactMarkdown remarkPlugins={[remarkGfm]} components={markdownComponents}>
                    {msg.text}
                  </ReactMarkdown>
                  <div className="msg-footer">
                    <button type="button" className="msg-action" onClick={() => copy(msg.text, index)}>
                      <FaRegCopy /> {copied === index ? "Copied" : "Copy"}
                    </button>

                    {msg.seconds != null && (
                      <span className="msg-meta" title="Time taken to produce this answer">
                        <FaRegClock /> Response time: {formatSeconds(msg.seconds)}
                        {msg.model ? ` · ${msg.model}` : " · live market data"}
                      </span>
                    )}
                  </div>
                </>
              ) : (
                <>
                  <p>{msg.text}</p>
                  {msg.type === "error" && (
                    <button type="button" className="msg-action" onClick={() => ask(msg.retry)} disabled={loading}>
                      Try again
                    </button>
                  )}
                </>
              )}
            </div>
          ))}

          {loading && (
            <div className="msg ai typing" role="status" aria-label="The advisor is writing">
              <span />
              <span />
              <span />
            </div>
          )}
          <div ref={endRef} />
        </div>
      </div>

      <div className="chat-footer">
        <div className="chat-column">
          <div className="chat-input">
            <textarea
              rows={2}
              value={question}
              aria-label="Your question"
              placeholder="Ask anything about finance"
              onChange={(e) => setQuestion(e.target.value)}
              onKeyDown={onKeyDown}
            />
            <button type="button" aria-label="Send" onClick={() => ask(question)} disabled={loading || !question.trim()}>
              <FaArrowUp />
            </button>
          </div>
          <p className="chat-note">
            For education only. Verify important decisions with a qualified financial professional.
          </p>
        </div>
      </div>
    </div>
  );
}

export default Chat;
