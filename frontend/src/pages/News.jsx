import { useState } from "react";
import axios from "axios";
import "./News.css";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

function News() {

  const [summary, setSummary] = useState("");
  const [sources, setSources] = useState([]);
  const [loading, setLoading] = useState(false);

  const getNews = async () => {

    try {

      setLoading(true);

      const response = await axios.get(
        "http://127.0.0.1:8000/financial-news"
      );

      setSummary(response.data.summary);
      setSources(response.data.sources || []);

    } catch (error) {

      console.log(error);

      setSources([]);

      setSummary(
        `# Unable to fetch financial news.\n\n${error.response?.data?.detail || "Please try again later."}`
      );

    } finally {

      setLoading(false);

    }

  };

  return (

    <div className="news-container">

      <div className="news-header">

        <h1>📰 Financial News</h1>

        <p>

          Stay updated with the latest market trends,
          stock movements, investment insights and
          AI-powered financial summaries.

        </p>

      </div>

      <div className="news-action">

        <button
          className="news-btn"
          onClick={getNews}
          disabled={loading}
        >

          {
            loading
              ? "Fetching News..."
              : "Get Latest News"
          }

        </button>

      </div>

      {

        summary ? (

          <div className="news-card">

            <h2>🤖 AI News Summary</h2>

            <div className="markdown-body">

              <ReactMarkdown
                remarkPlugins={[remarkGfm]}
              >

                {summary}

              </ReactMarkdown>

            </div>

            {sources.length > 0 && (
              <div className="news-sources">
                <h3>Sources</h3>
                <ul>
                  {sources.map((s) => (
                    <li key={s.url}>
                      <a href={s.url} target="_blank" rel="noopener noreferrer">
                        {s.title}
                      </a>
                      {s.source && <span> — {s.source}</span>}
                    </li>
                  ))}
                </ul>
              </div>
            )}

          </div>

        ) : (

          <div className="empty-state">

            <h3>📰 No News Loaded</h3>

            <p>

              Click the button above to fetch
              today's financial news and AI summary.

            </p>

          </div>

        )

      }

    </div>

  );

}

export default News;