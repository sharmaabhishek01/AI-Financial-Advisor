import { useEffect, useState } from "react";
import axios from "axios";
import { Link } from "react-router-dom";
import { FaChartLine, FaComments, FaNewspaper, FaWallet } from "react-icons/fa";
import "./Dashboard.css";

const ACTIONS = [
  { to: "/chat", icon: <FaComments />, title: "Ask the Advisor", text: "Get answers on investing, SIPs, tax and more." },
  { to: "/stock", icon: <FaChartLine />, title: "Analyze a Stock", text: "See a next-day estimate and an AI report." },
  { to: "/portfolio", icon: <FaWallet />, title: "Review Portfolio", text: "Check risk and diversification." },
  { to: "/news", icon: <FaNewspaper />, title: "Market News", text: "Read an AI summary of today's headlines." },
];

function Dashboard() {
  const [markets, setMarkets] = useState([]);
  const [status, setStatus] = useState("loading");

  useEffect(() => {
    let cancelled = false;
    axios
      .get("http://127.0.0.1:8000/market-overview")
      .then(({ data }) => {
        if (cancelled) return;
        setMarkets(data.markets);
        setStatus(data.markets.length ? "ready" : "empty");
      })
      .catch(() => !cancelled && setStatus("error"));
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <div className="dash">
      <div className="dash-inner">
        <header className="dash-hero">
          <h1>Welcome to Stoxup</h1>
          <p>Your AI finance advisor: market data, insights and portfolio guidance in one place.</p>
        </header>

        <section>
          <h2 className="dash-title">Markets</h2>

          {status === "loading" && <p className="dash-note">Loading market data...</p>}
          {status === "error" && <p className="dash-note">Couldn't load market data. Is the backend running?</p>}
          {status === "empty" && <p className="dash-note">Market data isn't available right now.</p>}

          <div className="dash-markets">
            {markets.map((m) => (
              <div key={m.symbol} className="dash-market">
                <span className="dash-market-name">{m.name}</span>
                <strong>
                  {m.prefix}
                  {m.price.toLocaleString("en-IN")}
                </strong>
                <span className={m.change_percent >= 0 ? "up" : "down"}>
                  {m.change_percent >= 0 ? "▲" : "▼"} {Math.abs(m.change_percent)}%
                </span>
              </div>
            ))}
          </div>
        </section>

        <section>
          <h2 className="dash-title">What would you like to do?</h2>
          <div className="dash-actions">
            {ACTIONS.map((a) => (
              <Link key={a.to} to={a.to} className="dash-action">
                <span className="dash-action-icon">{a.icon}</span>
                <strong>{a.title}</strong>
                <span>{a.text}</span>
              </Link>
            ))}
          </div>
        </section>

        <p className="dash-note">
          Market data may be delayed. Predictions and AI answers are for education, not financial advice.
        </p>
      </div>
    </div>
  );
}

export default Dashboard;
