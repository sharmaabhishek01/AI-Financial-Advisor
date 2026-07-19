import { useState } from "react";
import axios from "axios";
import { Link, useNavigate } from "react-router-dom";
import "./Login.css";

function Register() {

  const navigate = useNavigate();

  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const registerUser = async () => {

    try {

      const response = await axios.post(
        "http://127.0.0.1:8000/register",
        {
          username,
          email,
          password
        }
      );

      alert(response.data.message);

      navigate("/login");

    } catch (error) {

      alert("Registration Failed");

      console.log(error);

    }
  };

  return (
    <div className="login-container">

      {/* Left Side */}
      <div className="left-section">

        <div className="left-content">

          <h1>
            Start Your Financial Journey
          </h1>

          <p>
            Create your account and unlock powerful AI tools
            for stock analysis, portfolio management,
            market predictions, and financial planning.
          </p>

          <ul className="feature-list">
            <li>📈 Real-Time Stock Analysis</li>
            <li>💼 AI Portfolio Recommendations</li>
            <li>🤖 Financial AI Assistant</li>
            <li>📰 Personalized Market News</li>
            <li>🔒 Secure User Authentication</li>
          </ul>

          <img
            src="/finance.png"
            alt="Finance"
            className="finance-image"
          />

        </div>

      </div>

      {/* Right Side */}
      <div className="right-section">

        <div className="login-card">

          <div className="login-logo">
            🚀
          </div>

          <h2 className="login-title">
            Create Account
          </h2>

          <p className="login-subtitle">
            Join AI Financial Advisor Today
          </p>

          <input
            className="login-input"
            type="text"
            placeholder="Username"
            value={username}
            onChange={(e) =>
              setUsername(e.target.value)
            }
          />

          <input
            className="login-input"
            type="email"
            placeholder="Email Address"
            value={email}
            onChange={(e) =>
              setEmail(e.target.value)
            }
          />

          <input
            className="login-input"
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) =>
              setPassword(e.target.value)
            }
          />

          <button
            className="login-btn"
            onClick={registerUser}
          >
            Create Account
          </button>

          <p className="register-text">
            Already have an account?
            <Link to="/login">
              {" "}Login
            </Link>
          </p>

        </div>

      </div>

    </div>
  );
}

export default Register;