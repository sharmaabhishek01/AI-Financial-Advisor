import { useState } from "react";
import axios from "axios";
import "./News.css";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

function News() {

  const [summary, setSummary] = useState("");
  const [loading, setLoading] = useState(false);

  const getNews = async () => {

    try {

      setLoading(true);

      const response = await axios.get(
        "http://127.0.0.1:8000/financial-news"
      );

      setSummary(response.data.summary);

    } catch (error) {

      console.log(error);

      setSummary(
        "# Unable to fetch financial news.\n\nPlease try again later."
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