import { useState } from "react";
import axios from "axios";
import "./Portfolio.css";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

function Portfolio() {

  const [holdings, setHoldings] = useState([
    {
      symbol: "",
      amount: ""
    }
  ]);

  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const updateHolding = (index, field, value) => {

    const updated = holdings.map((item, i) =>
      i === index ? { ...item, [field]: value } : item
    );

    setHoldings(updated);
  };

  const addHolding = () => {

    setHoldings([
      ...holdings,
      {
        symbol: "",
        amount: ""
      }
    ]);

  };

  const removeHolding = (index) => {

    const updated = holdings.filter((_, i) => i !== index);

    setHoldings(updated);

  };

  const analyzePortfolio = async () => {

    try {

      setLoading(true);

      const portfolio = {};

      holdings.forEach((item) => {

        if (item.symbol !== "" && item.amount !== "") {

          portfolio[item.symbol.trim()] = Number(item.amount);

        }

      });

      const response = await axios.post(
        "http://127.0.0.1:8000/portfolio-analysis",
        {
          holdings: portfolio
        }
      );

      setResult(response.data);

    } catch (error) {

      console.log(error);

      alert(error.response?.data?.detail || "Unable to analyze portfolio.");

    } finally {

      setLoading(false);

    }

  };

  return (

    <div className="portfolio-container">

      <div className="portfolio-header">

        <h1>Portfolio Analyzer</h1>

        <p>
          Analyze your investments using AI.
        </p>

      </div>

      <div className="portfolio-form">

        <h3>Add Your Holdings</h3>

        {

          holdings.map((item, index) => (

            <div
              className="holding-row"
              key={index}
            >

              <input
                type="text"
                placeholder="Symbol or company (AAPL, TCS.NS, Tesla)"
                value={item.symbol}
                onChange={(e) =>
                  updateHolding(
                    index,
                    "symbol",
                    e.target.value
                  )
                }
              />

              <input
                type="number"
                placeholder="Investment Amount"
                value={item.amount}
                onChange={(e) =>
                  updateHolding(
                    index,
                    "amount",
                    e.target.value
                  )
                }
              />

              {

                holdings.length > 1 && (

                  <button
                    className="remove-btn"
                    aria-label="Remove stock"
                    onClick={() => removeHolding(index)}
                  >
                    ✕
                  </button>

                )

              }

            </div>

          ))

        }

        <button
          className="add-btn"
          onClick={addHolding}
        >
          + Add Stock
        </button>

      </div>

      <button
        className="analyze-btn"
        onClick={analyzePortfolio}
        disabled={loading}
      >

        {
          loading
            ? "Analyzing..."
            : "Analyze Portfolio"
        }

      </button>

      {

        result && (

          <>

            <div className="stats-grid">

              <div className="stat-card">

                <h3>Total Investment</h3>

                <p>
                  {result.portfolio.total_investment.toLocaleString("en-IN")}
                </p>

              </div>

              <div className="stat-card">

                <h3>Total Holdings</h3>

                <p>
                  {result.portfolio.stocks.length}
                </p>

              </div>

            </div>

            <div className="ai-review-card">

              <h2>🤖 AI Portfolio Review</h2>

              <div className="markdown-body">

                <ReactMarkdown
                  remarkPlugins={[remarkGfm]}
                >

                  {result.ai_review}

                </ReactMarkdown>

              </div>

            </div>

          </>

        )

      }

      {

        !result && !loading && (

          <div className="empty-state">

            <h3>No Portfolio Analysis Yet</h3>

            <p>

              Add your holdings and click Analyze Portfolio.

            </p>

          </div>

        )

      }

    </div>

  );

}

export default Portfolio;