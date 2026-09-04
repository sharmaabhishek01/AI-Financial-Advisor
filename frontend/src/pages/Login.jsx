
import { useState } from "react";
import axios from "axios";
import { Link, useNavigate } from "react-router-dom";
import "./Login.css";

function Login() {

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [rememberMe, setRememberMe] = useState(false);
  const [loading, setLoading] = useState(false);

  const navigate = useNavigate();

  const loginUser = async () => {

    if (!username.trim() || !password.trim()) {
      alert("Please enter username and password.");
      return;
    }

    try {

      setLoading(true);

      const response = await axios.post(
        "http://127.0.0.1:8000/login",
        {
          username: username.trim(),
          password: password
        }
      );

      if (!response.data.access_token) {

        alert(
          response.data.message ||
          "Invalid username or password."
        );

        return;
      }

      // Store login token
      localStorage.setItem(
        "token",
        response.data.access_token
      );

      // Optional remember username
      if (rememberMe) {
        localStorage.setItem(
          "rememberedUsername",
          username
        );
      } else {
        localStorage.removeItem(
          "rememberedUsername"
        );
      }

      alert("Login Successful");

      navigate("/chat");

    } catch (error) {

      console.log("Login Error:", error);

      if (error.response) {

        alert(
          error.response.data?.message ||
          "Invalid username or password."
        );

      } else {

        alert(
          "Unable to connect to the server."
        );

      }

    } finally {

      setLoading(false);

    }
  };


  const handleKeyDown = (event) => {

    if (event.key === "Enter") {
      loginUser();
    }

  };


  return (

    <div className="login-page">

      <div className="login-left">

        <div className="left-content">

          {/* Logo */}

          <div className="brand">

            <div className="brand-icon">
              ╋━
            </div>

            <div className="brand-name">
              AI Financial
              <span> Advisor</span>
            </div>

          </div>


          {/* Main Heading */}

          <div className="hero-text">

            <h1>
              Smarter
              <br />

              <span>
                Investments
              </span>
            </h1>

            <h2>
              AI-Powered Insights
            </h2>

            <p>
              Your intelligent financial companion
              for smarter decisions, better returns,
              and a secure financial future.
            </p>

          </div>


          {/* Features */}

          <div className="features">

            <div className="feature">

              <div className="feature-icon blue">
                📈
              </div>

              <div>
                <h3>
                  AI Stock Prediction
                </h3>

                <p>
                  Predict stock trends using
                  advanced machine learning models.
                </p>
              </div>

            </div>


            <div className="feature">

              <div className="feature-icon green">
                💼
              </div>

              <div>
                <h3>
                  Portfolio Analysis
                </h3>

                <p>
                  Analyze and optimize your
                  portfolio for better decisions.
                </p>
              </div>

            </div>


            <div className="feature">

              <div className="feature-icon orange">
                📰
              </div>

              <div>
                <h3>
                  Financial News Summary
                </h3>

                <p>
                  Stay updated with financial
                  news and market trends.
                </p>
              </div>

            </div>


            <div className="feature">

              <div className="feature-icon purple">
                💡
              </div>

              <div>
                <h3>
                  Investment Insights
                </h3>

                <p>
                  Get AI-powered insights to
                  support your investment research.
                </p>
              </div>

            </div>

          </div>


          {/* Finance Illustration */}

          <div className="finance-illustration">

            <div className="chart-background">

              <div className="chart-line"></div>

              <div className="chart-bars">

                <span></span>
                <span></span>
                <span></span>
                <span></span>
                <span></span>
                <span></span>
                <span></span>

              </div>

            </div>

            <img
              src="/finance.png"
              alt="AI Finance"
            />

          </div>


          {/* Quote */}

          <div className="quote-box">

            <span className="quote-icon">
              “
            </span>

            <div>

              <p>
                The best investment you can
                make is in yourself.
              </p>

              <span>
                — Warren Buffett
              </span>

            </div>

          </div>

        </div>

      </div>

      <div className="login-right">

        <div className="login-card">


          {/* Lock Icon */}

          <div className="lock-wrapper">

            <div className="lock-icon">
              🔒
            </div>

          </div>


          {/* Heading */}

          <h2>
            Welcome Back!
          </h2>

          <p className="login-subtitle">
            Login to continue to your account
          </p>


          {/* Username */}

          <div className="input-group">

            <span className="input-icon">
              👤
            </span>

            <input
              type="text"
              placeholder="Username"
              value={username}
              onChange={(e) =>
                setUsername(e.target.value)
              }
              onKeyDown={handleKeyDown}
            />

          </div>


          {/* Password */}

          <div className="input-group">

            <span className="input-icon">
              🔒
            </span>

            <input
              type={
                showPassword
                  ? "text"
                  : "password"
              }
              placeholder="Password"
              value={password}
              onChange={(e) =>
                setPassword(e.target.value)
              }
              onKeyDown={handleKeyDown}
            />

            <button
              type="button"
              className="password-toggle"
              onClick={() =>
                setShowPassword(!showPassword)
              }
            >
              {showPassword ? "🙈" : "👁️"}
            </button>

          </div>


          {/* Remember Me */}

          <div className="login-options">

            <label>

              <input
                type="checkbox"
                checked={rememberMe}
                onChange={(e) =>
                  setRememberMe(
                    e.target.checked
                  )
                }
              />

              <span>
                Remember me
              </span>

            </label>


            <button
              type="button"
              className="forgot-btn"
              onClick={() =>
                alert(
                  "Please contact the administrator to reset your password."
                )
              }
            >
              Forgot Password?
            </button>

          </div>


          {/* Login Button */}

          <button
            className="login-btn"
            onClick={loginUser}
            disabled={loading}
          >

            {loading ? (

              <>
                <span className="spinner"></span>
                Logging in...
              </>

            ) : (

              <>
                <span>
                  ➜
                </span>

                Login
              </>

            )}

          </button>


          {/* Divider */}

          <div className="divider">

            <span></span>

            <p>
              or continue with
            </p>

            <span></span>

          </div>


          {/* Social Buttons */}

          <div className="social-login">

            <button
              type="button"
              onClick={() =>
                alert(
                  "Google login is not configured yet."
                )
              }
            >

              <span className="google-icon">
                G
              </span>

              Google

            </button>


            <button
              type="button"
              onClick={() =>
                alert(
                  "Microsoft login is not configured yet."
                )
              }
            >

              <span className="microsoft-icon">
                ▦
              </span>

              Microsoft

            </button>

          </div>


          {/* Register */}

          <p className="register-text">

            Don't have an account?

            <Link to="/register">
              Register here
            </Link>

          </p>

        </div>

      </div>

    </div>

  );

}

export default Login;