import { useState } from "react";
import axios from "axios";
import { Link, useNavigate } from "react-router-dom";
import "./Login.css";

function Login() {

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const navigate = useNavigate();

  const loginUser = async () => {

  if (!username.trim() || !password.trim()) {
    alert("Please enter username and password.");
    return;
  }

  try {

    const response = await axios.post(
      "http://127.0.0.1:8000/login",
      {
        username,
        password
      }
    );

    if (!response.data.access_token) {

      alert(response.data.message || "Login Failed");

      return;
    }

    localStorage.setItem(
      "token",
      response.data.access_token
    );

    alert("Login Successful");

    navigate("/chat");

  } catch (error) {

    alert("Invalid Username or Password");

    console.log(error);

  }

};

  return (
    <div className="login-container">

      <div className="left-section">

        <div className="left-content">

          <h1>
            AI Financial Advisor
          </h1>

          <p>
            Make smarter investment decisions using
            Artificial Intelligence. Analyze stocks,
            optimize portfolios, get real-time news,
            and chat with your personal financial AI.
          </p>

          <ul className="feature-list">
            <li>📊 AI Stock Prediction</li>
            <li>💼 Portfolio Analysis</li>
            <li>📰 Financial News Summary</li>
            <li>📊 Investment Insights</li>
          </ul>


        </div>

      </div>

      <div className="right-section">

        <div className="login-card">

          <div className="login-logo">
            💰
          </div>

          <h2 className="login-title">
            Welcome Back
          </h2>

          <p className="login-subtitle">
            Login to continue
          </p>

          <input
            className="login-input"
            placeholder="Username"
            value={username}
            onChange={(e) =>
              setUsername(e.target.value)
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
            onClick={loginUser}
          >
            Login
          </button>

          <p className="register-text">
            Don't have an account?
            <Link to="/register">
              {" "}Register
            </Link>
          </p>

        </div>

      </div>

    </div>
  );
}

export default Login;