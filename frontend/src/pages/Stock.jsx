import { useState } from "react";
import axios from "axios";
import "./Stock.css";

function Stock() {

  const [symbol, setSymbol] = useState("");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);

  const getStock = async () => {

    if (!symbol.trim()) return;

    try {

      setLoading(true);

      const response = await axios.get(
        `http://127.0.0.1:8000/stock/${symbol}`
      );

      console.log(response.data);

      setData(response.data);

    } catch (error) {

      console.log(error);

      alert("Unable to fetch stock details.");

    } finally {

      setLoading(false);

    }

  };

  return (

    <div className="stock-container">

      <div className="stock-header">

        <h1>📈 Stock Analyzer</h1>

        <p>

          Analyze stocks using Machine Learning and AI.

        </p>

      </div>

      <div className="search-box">

        <input
          type="text"
          placeholder="Enter Stock Symbol (Example: INFY.NS)"
          value={symbol}
          onChange={(e) => setSymbol(e.target.value.toUpperCase())}
          onKeyDown={(e) => {
            if (e.key === "Enter") {
              getStock();
            }
          }}
        />

        <button
          onClick={getStock}
          disabled={loading}
        >

          {
            loading
              ? "Loading..."
              : "Analyze"
          }

        </button>

      </div>

      {

        data ? (

          <>

            <div className="stock-grid">

              <div className="stock-card">

                <h3>🏢 Company</h3>

                <p>{data.company || "N/A"}</p>

              </div>

              <div className="stock-card">

                <h3>💰 Current Price</h3>

                <p>

                  ₹ {data.current_price?.toLocaleString("en-IN") || "N/A"}

                </p>

              </div>

              <div className="stock-card">

                <h3>🎯 Predicted Price</h3>

                <p>

                  ₹ {data.predicted_price?.toLocaleString("en-IN") || "N/A"}

                </p>

              </div>

              <div className="stock-card">

                <h3>📈 Expected Change</h3>

                <p>

                  {data.expected_change_percent} %

                </p>

              </div>

              <div className="stock-card">

                <h3>🟢 Recommendation</h3>

                <p
                  style={{
                    color:
                      data.recommendation === "BUY"
                        ? "#16a34a"
                        : data.recommendation === "SELL"
                        ? "#dc2626"
                        : "#f59e0b",
                    fontWeight: "700",
                    fontSize: "22px"
                  }}
                >
                  {data.recommendation}
                </p>

              </div>

              <div className="stock-card">

                <h3>🏭 Sector</h3>

                <p>{data.sector || "N/A"}</p>

              </div>

              <div className="stock-card">

                <h3>💼 Industry</h3>

                <p>{data.industry || "N/A"}</p>

              </div>

              <div className="stock-card">

                <h3>📊 PE Ratio</h3>

                <p>{data.pe_ratio?.toFixed(2) || "N/A"}</p>

              </div>

              <div className="stock-card">

                <h3>💹 Market Cap</h3>

                <p>

                  ₹ {data.market_cap?.toLocaleString("en-IN") || "N/A"}

                </p>

              </div>

              <div className="stock-card">

                <h3>📉 Model MAE</h3>

                <p>{data.model_mae}</p>

              </div>

            </div>

          </>

        ) : (

          <div className="empty-stock">

            <h2>📊 Stock Analysis</h2>

            <p>

              Enter a stock symbol above and click
              <strong> Analyze </strong>
              to get AI-powered stock insights.

            </p>

          </div>

        )

      }

    </div>

  );

}

export default Stock;