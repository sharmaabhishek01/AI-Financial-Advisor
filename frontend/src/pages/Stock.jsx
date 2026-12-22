import { useState } from "react";
import axios from "axios";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import "./Stock.css";

function Stock() {
  const [symbol, setSymbol] = useState("");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState("");
  const [reportLoading, setReportLoading] = useState(false);

  // Format a number in the stock's own currency (₹, $, £ ...)
  const money = (value) => {
    if (value == null) return "N/A";
    // London stocks are quoted in pence (GBp), not pounds
    if (data?.currency === "GBp") return `${value.toLocaleString("en-IN")} GBp`;
    return new Intl.NumberFormat("en-IN", {
      style: "currency",
      currency: data?.currency || "USD",
      maximumFractionDigits: 2,
    }).format(value);
  };

  const getStock = async () => {
    if (!symbol.trim()) {
      alert("Please enter a stock symbol or company name.");
      return;
    }

    try {
      setLoading(true);
      setReport("");

      const response = await axios.get(
        `http://127.0.0.1:8000/stock/${encodeURIComponent(symbol.trim())}`
      );

      setData(response.data);
    } catch (error) {
      console.log(error);
      alert(error.response?.data?.detail || "Unable to fetch stock details.");
      setData(null);
    } finally {
      setLoading(false);
    }
  };

  const getReport = async () => {
    try {
      setReportLoading(true);
      const response = await axios.get(
        `http://127.0.0.1:8000/stock-analysis/${encodeURIComponent(data.symbol)}`
      );
      setReport(response.data.analysis);
    } catch (error) {
      alert(error.response?.data?.detail || "Unable to generate the AI report.");
    } finally {
      setReportLoading(false);
    }
  };

  const items = data
    ? [
        { label: "Current Price", value: money(data.current_price) },
        { label: "Predicted Next-Day Price", value: money(data.predicted_price), highlight: true },
        { label: "Expected Change", change: data.expected_change_percent },
        { label: "Sector", value: data.sector || "N/A" },
        { label: "Industry", value: data.industry || "N/A", industry: true },
        { label: "PE Ratio", value: data.pe_ratio != null ? data.pe_ratio.toFixed(2) : "N/A" },
        { label: "Market Cap", value: money(data.market_cap) },
        { label: "Typical Model Error", value: data.model_mae != null ? money(data.model_mae) : "N/A" },
      ]
    : [];

  return (
    <div className="stock-container">

      <div className="stock-header">
        <h1>Stock Analyzer</h1>
        <p>Analyze stocks using machine learning and AI.</p>
      </div>

      <div className="search-box">
        <input
          type="text"
          aria-label="Stock symbol or company name"
          placeholder="Symbol or company name (e.g. INFY.NS, Apple)"
          value={symbol}
          onChange={(e) => setSymbol(e.target.value.toUpperCase())}
          onKeyDown={(e) => {
            if (e.key === "Enter") getStock();
          }}
        />

        <button onClick={getStock} disabled={loading}>
          {loading ? "Loading..." : "Analyze"}
        </button>
      </div>

      {data ? (
        <div className="stock-result-box">

          <div className="result-header">
            <div className="company-section">
              <h2>{data.company || "N/A"}</h2>
              <span>{data.symbol}</span>
            </div>

            <div className={`recommendation ${data.recommendation?.toLowerCase()}`}>
              {data.recommendation || "N/A"}
            </div>
          </div>

          <div className="result-divider"></div>

          <div className="stock-info-grid">
            {items.map((item) => (
              <div key={item.label} className={`info-item ${item.highlight ? "highlight" : ""}`}>
                <span className="info-label">{item.label}</span>

                {"change" in item ? (
                  <span className={`change-value ${item.change >= 0 ? "positive" : "negative"}`}>
                    {item.change != null ? `${item.change > 0 ? "+" : ""}${item.change}%` : "N/A"}
                  </span>
                ) : (
                  <span className={`info-value ${item.industry ? "industry-value" : ""}`}>
                    {item.value}
                  </span>
                )}
              </div>
            ))}
          </div>

          <div className="analysis-summary">
            <div className="summary-title">Analysis Summary</div>

            <p>
              Based on the machine learning prediction,{" "}
              <strong>{data.company || "this stock"}</strong> has an estimated next-day price of{" "}
              <strong>{money(data.predicted_price)}</strong> compared to the current price of{" "}
              <strong>{money(data.current_price)}</strong>. The model currently signals{" "}
              <strong>{data.recommendation || "N/A"}</strong>.
            </p>

            <button className="report-btn" onClick={getReport} disabled={reportLoading}>
              {reportLoading ? "Writing report..." : "Generate AI Report"}
            </button>

            {report && (
              <div className="report-body">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>{report}</ReactMarkdown>
              </div>
            )}

            <p className="stock-disclaimer">
              The prediction is a statistical estimate for the next trading day, not financial advice.
            </p>
          </div>

        </div>
      ) : (
        <div className="empty-stock">
          <div className="empty-icon">📈</div>

          <h2>Stock Analysis</h2>

          <p>
            Enter a stock symbol or company name above and click
            <strong> Analyze </strong>
            to get AI-powered stock insights.
          </p>
        </div>
      )}

    </div>
  );
}

export default Stock;
