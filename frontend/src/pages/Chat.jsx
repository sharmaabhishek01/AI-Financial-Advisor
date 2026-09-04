import { useState } from "react";
import axios from "axios";
import ReactMarkdown from "react-markdown";
import "./Chat.css";

function Chat() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const askAI = async () => {
    if (!question.trim() || loading) return;

    const userQuestion = question.trim();

    setMessages((prev) => [
      ...prev,
      {
        type: "user",
        text: userQuestion,
      },
    ]);

    setQuestion("");
    setLoading(true);

    try {
      const response = await axios.post(
        "http://127.0.0.1:8000/chat",
        {
          question: userQuestion,
        }
      );

      setMessages((prev) => [
        ...prev,
        {
          type: "ai",
          text: response.data.answer,
        },
      ]);
    } catch (error) {
      console.log("Chat API Error:", error);

      setMessages((prev) => [
        ...prev,
        {
          type: "ai",
          text:
            "Sorry, I couldn't process your request right now. Please try again.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleSuggestion = (text) => {
    setQuestion(text);
  };

  return (
    <div className="chat-container">

      {/* ================= HEADER ================= */}

      <div className="chat-header">

        <div className="header-left">

          <div className="ai-logo">
            🤖
          </div>

          <div>
            <h1>AI Financial Advisor</h1>

            <div className="online-status">
              <span className="status-dot"></span>
              AI Assistant • Online
            </div>
          </div>

        </div>

        <div className="header-badge">
          ✨ AI Powered
        </div>

      </div>


      {/* ================= CHAT AREA ================= */}

      <div className="chat-box">

        {/* ================= WELCOME SCREEN ================= */}

        {messages.length === 0 && (

          <div className="welcome-section">

            <div className="welcome-icon">
              ⏣
            </div>

            <h2>
              Your Personal Financial Assistant
            </h2>

            <p>
              Get intelligent insights about stocks, mutual funds,
              SIPs, taxes, investments and personal finance.
            </p>


            {/* ================= SUGGESTIONS ================= */}

            <div className="suggestion-title">
              Try asking
            </div>

            <div className="suggestions">

              <button
                onClick={() =>
                  handleSuggestion(
                    "Which stocks are good for long term investment?"
                  )
                }
              >
                ⇄
                <span>
                  Best stocks for long-term investment
                </span>
              </button>

              <button
                onClick={() =>
                  handleSuggestion(
                    "How does SIP investment work?"
                  )
                }
              >
                ˗ˋˏ$ˎˊ˗
                <span>
                  How does SIP work?
                </span>
              </button>

              <button
                onClick={() =>
                  handleSuggestion(
                    "What is the difference between mutual funds and stocks?"
                  )
                }
              >
                📚
                <span>
                  Mutual funds vs stocks
                </span>
              </button>

              <button
                onClick={() =>
                  handleSuggestion(
                    "How can I save tax through investments?"
                  )
                }
              >
                🏛️
                <span>
                  Ways to save tax
                </span>
              </button>

            </div>

          </div>

        )}


        {/* ================= MESSAGES ================= */}

        {messages.map((msg, index) => (

          <div
            key={index}
            className={`message-row ${msg.type}`}
          >

            {/* ================= AI AVATAR ================= */}

            {msg.type === "ai" && (
              <div className="message-avatar ai-avatar">
                🤖
              </div>
            )}


            <div className="message-content">

              <div className="message-name">
                {msg.type === "user"
                  ? "You"
                  : "AI Financial Advisor"}
              </div>


              {/* ================= MESSAGE BUBBLE ================= */}

              <div className="message-bubble">

                {msg.type === "ai" ? (

                  <ReactMarkdown
                    components={{
                      h1: ({ node, ...props }) => (
                        <h1 className="markdown-h1" {...props} />
                      ),

                      h2: ({ node, ...props }) => (
                        <h2 className="markdown-h2" {...props} />
                      ),

                      h3: ({ node, ...props }) => (
                        <h3 className="markdown-h3" {...props} />
                      ),

                      p: ({ node, ...props }) => (
                        <p className="markdown-p" {...props} />
                      ),

                      strong: ({ node, ...props }) => (
                        <strong
                          className="markdown-strong"
                          {...props}
                        />
                      ),

                      ul: ({ node, ...props }) => (
                        <ul
                          className="markdown-ul"
                          {...props}
                        />
                      ),

                      ol: ({ node, ...props }) => (
                        <ol
                          className="markdown-ol"
                          {...props}
                        />
                      ),

                      li: ({ node, ...props }) => (
                        <li
                          className="markdown-li"
                          {...props}
                        />
                      ),

                      blockquote: ({ node, ...props }) => (
                        <blockquote
                          className="markdown-blockquote"
                          {...props}
                        />
                      ),

                      code: ({ node, inline, ...props }) => (
                        <code
                          className="markdown-code"
                          {...props}
                        />
                      ),

                      table: ({ node, ...props }) => (
                        <div className="markdown-table-wrapper">
                          <table
                            className="markdown-table"
                            {...props}
                          />
                        </div>
                      ),

                      thead: ({ node, ...props }) => (
                        <thead
                          className="markdown-thead"
                          {...props}
                        />
                      ),

                      tbody: ({ node, ...props }) => (
                        <tbody
                          className="markdown-tbody"
                          {...props}
                        />
                      ),

                      tr: ({ node, ...props }) => (
                        <tr
                          className="markdown-tr"
                          {...props}
                        />
                      ),

                      th: ({ node, ...props }) => (
                        <th
                          className="markdown-th"
                          {...props}
                        />
                      ),

                      td: ({ node, ...props }) => (
                        <td
                          className="markdown-td"
                          {...props}
                        />
                      ),

                      hr: ({ node, ...props }) => (
                        <hr
                          className="markdown-hr"
                          {...props}
                        />
                      ),

                      a: ({ node, ...props }) => (
                        <a
                          className="markdown-link"
                          target="_blank"
                          rel="noopener noreferrer"
                          {...props}
                        />
                      ),
                    }}
                  >
                    {msg.text}
                  </ReactMarkdown>

                ) : (

                  <div className="user-message-text">
                    {msg.text}
                  </div>

                )}

              </div>

            </div>


            {/* ================= USER AVATAR ================= */}

            {msg.type === "user" && (
              <div className="message-avatar user-avatar">
                👤
              </div>
            )}

          </div>

        ))}


        {/* ================= LOADING ================= */}

        {loading && (

          <div className="message-row ai">

            <div className="message-avatar ai-avatar">
              🤖
            </div>

            <div className="message-content">

              <div className="message-name">
                AI Financial Advisor
              </div>

              <div className="message-bubble typing-bubble">

                <span></span>
                <span></span>
                <span></span>

              </div>

            </div>

          </div>

        )}

      </div>


      {/* ================= INPUT AREA ================= */}

      <div className="input-section">

        <div className="input-wrapper">

          <input
            type="text"
            value={question}
            placeholder="Ask anything about finance..."
            onChange={(e) =>
              setQuestion(e.target.value)
            }
            onKeyDown={(e) => {
              if (e.key === "Enter") {
                askAI();
              }
            }}
          />

          <button
            className="send-button"
            onClick={askAI}
            disabled={loading || !question.trim()}
          >
            {loading ? "..." : "➤"}
          </button>

        </div>

        <p className="disclaimer">
          AI-generated financial information is for educational purposes only.
          Please verify important decisions with a qualified financial professional.
        </p>

      </div>

    </div>
  );
}

export default Chat;