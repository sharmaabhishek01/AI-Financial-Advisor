import { useState } from "react";
import axios from "axios";
import "./Chat.css";

function Chat() {

  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const askAI = async () => {

    if (!question.trim()) return;

    const userQuestion = question;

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

      setMessages((prev) => [
        ...prev,
        {
          type: "ai",
          text: "Something went wrong.",
        },
      ]);

    }

    setLoading(false);
  };

  return (
    <div className="chat-container">

      <div className="chat-header">
        
        <h1>AI Financial Advisor</h1>
        <p>Ask about stocks, mutual funds, SIPs, taxes, and investments.</p>
      </div>

      <div className="chat-box">

        {messages.length === 0 && (
          <div className="welcome-card">
            <h2>Welcome </h2>
            <p>
              Ask financial questions and get AI-powered insights.
            </p>
          </div>
        )}

        {messages.map((msg, index) => (

          <div
            key={index}
            className={
              msg.type === "user"
                ? "message user"
                : "message ai"
            }
          >
            {msg.text}
          </div>

        ))}

        {loading && (
          <div className="message ai">
            Thinking...
          </div>
        )}

      </div>

      <div className="input-area">

        <input
          type="text"
          value={question}
          placeholder="Ask your financial question..."
          onChange={(e) =>
            setQuestion(e.target.value)
          }
          onKeyDown={(e) =>
            e.key === "Enter" && askAI()
          }
        />

        <button onClick={askAI}>
          Send
        </button>

      </div>

    </div>
  );
}

export default Chat;