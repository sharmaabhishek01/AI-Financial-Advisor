import { useState } from "react";
import axios from "axios";
import "./Stock.css";

function Stock() {
  const [symbol, setSymbol] = useState("");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);

  const getStock = async () => {
    if (!symbol.trim()) {
      alert("Please enter a stock symbol.");
      return;
    }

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
      setData(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="stock-container">

      {/* ================= HEADER ================= */}

      <div className="stock-header">
        <h1>ılılılılılılı Stock Analyzer</h1>

        <p>
          Analyze stocks using Machine Learning and AI.
        </p>
      </div>


      {/* ================= SEARCH ================= */}

      <div className="search-box">

        <input
          type="text"
          placeholder="Enter Stock Symbol (Example: INFY.NS)"
          value={symbol}
          onChange={(e) =>
            setSymbol(e.target.value.toUpperCase())
          }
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
          {loading ? "Loading..." : "Analyze"}
        </button>

      </div>


      {/* ================= STOCK RESULT ================= */}

      {data ? (

        <div className="stock-result-box">

          {/* COMPANY HEADER */}

          <div className="result-header">

            <div className="company-section">

              <h2>
                {data.company || "N/A"}
              </h2>

              <span>
                AI-Powered Stock Analysis
              </span>

            </div>


            {/* RECOMMENDATION */}

            <div
              className={`recommendation ${data.recommendation?.toLowerCase()
                }`}
            >
              {data.recommendation || "N/A"}
            </div>

          </div>


          {/* DIVIDER */}

          <div className="result-divider"></div>


          {/* ================= STOCK INFORMATION ================= */}

          <div className="stock-info-grid">

            {/* CURRENT PRICE */}

            <div className="info-item">

              <span className="info-label">
                ₹ Current Price
              </span>

              <span className="info-value">
                ₹{" "}
                {data.current_price != null
                  ? data.current_price.toLocaleString("en-IN")
                  : "N/A"}
              </span>

            </div>


            {/* PREDICTED PRICE */}

            <div className="info-item highlight">

              <span className="info-label">
                𖣠 Predicted Price
              </span>

              <span className="info-value">
                ₹{" "}
                {data.predicted_price != null
                  ? data.predicted_price.toLocaleString("en-IN")
                  : "N/A"}
              </span>

            </div>


            {/* EXPECTED CHANGE */}

            <div className="info-item">

              <span className="info-label">
                〽 Expected Change
              </span>

              <span
                className={`change-value ${data.expected_change_percent >= 0
                  ? "positive"
                  : "negative"
                  }`}
              >
                {data.expected_change_percent != null
                  ? `${data.expected_change_percent} %`
                  : "N/A"}
              </span>

            </div>


            {/* SECTOR */}

            <div className="info-item">

              <span className="info-label">
                𓊒 Sector
              </span>

              <span className="info-value">
                {data.sector || "N/A"}
              </span>

            </div>


            {/* INDUSTRY */}

            <div className="info-item">

              <span className="info-label">
                🏬 Industry
              </span>

              <span className="info-value industry-value">
                {data.industry || "N/A"}
              </span>

            </div>


            {/* PE RATIO */}

            <div className="info-item">

              <span className="info-label">
                ــــــــﮩ٨ـ PE Ratio
              </span>

              <span className="info-value">
                {data.pe_ratio != null
                  ? data.pe_ratio.toFixed(2)
                  : "N/A"}
              </span>

            </div>


            {/* MARKET CAP */}

            <div className="info-item">

              <span className="info-label">
                ⓘ Market Cap
              </span>

              <span className="info-value">

                {data.market_cap != null
                  ? `₹ ${data.market_cap.toLocaleString(
                    "en-IN"
                  )}`
                  : "N/A"}

              </span>

            </div>


            {/* MODEL MAE */}

            <div className="info-item">

              <span className="info-label">
                𖡎 Model MAE
              </span>

              <span className="info-value">
                {data.model_mae != null
                  ? data.model_mae
                  : "N/A"}
              </span>

            </div>

          </div>


          {/* ================= BOTTOM SUMMARY ================= */}

          <div className="analysis-summary">

            <div className="summary-title">
              𓂃🖋 Analysis Summary
            </div>

            <p>

              Based on the machine learning prediction,
              <strong>
                {" "}
                {data.company || "this stock"}
              </strong>{" "}
              has a predicted price of{" "}

              <strong>
                ₹{" "}
                {data.predicted_price != null
                  ? data.predicted_price.toLocaleString(
                    "en-IN"
                  )
                  : "N/A"}
              </strong>

              {" "}compared to the current price of{" "}

              <strong>
                ₹{" "}
                {data.current_price != null
                  ? data.current_price.toLocaleString(
                    "en-IN"
                  )
                  : "N/A"}
              </strong>

              . The model currently recommends{" "}

              <strong>
                {data.recommendation || "N/A"}
              </strong>

              .

            </p>

          </div>

        </div>

      ) : (

        /* ================= EMPTY STATE ================= */

        <div className="empty-stock">

          <div className="empty-icon">
            ﮩ٨ـﮩﮩ٨ـ
          </div>

          <h2>
            Stock Analysis
          </h2>

          <p>
            Enter a stock symbol above and click
            <strong> Analyze </strong>
            to get AI-powered stock insights.
          </p>

        </div>

      )}

    </div>
  );
}

export default Stock;