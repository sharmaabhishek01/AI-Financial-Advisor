
import { useState } from "react";
import axios from "axios";
import { Link, useNavigate } from "react-router-dom";
import "./Login.css";
import SketchIcon from "../components/SketchIcon";

function Login() {

  const [username, setUsername] = useState(
    () => localStorage.getItem("rememberedUsername") || ""
  );
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [rememberMe, setRememberMe] = useState(
    () => !!localStorage.getItem("rememberedUsername")
  );
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const navigate = useNavigate();

  const loginUser = async (event) => {

    event?.preventDefault();

    if (loading) return;

    if (!username.trim() || !password.trim()) {
      setError("Please enter your username and password.");
      return;
    }

    try {

      setLoading(true);
      setError("");
      setNotice("");

      const response = await axios.post(
        "http://127.0.0.1:8000/login",
        {
          username: username.trim(),
          password: password
        }
      );

      if (!response.data.access_token) {

        setError(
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

      sessionStorage.removeItem("chat");

      navigate("/");

    } catch (error) {

      console.log("Login Error:", error);

      if (error.response) {

        setError(
          error.response.data?.detail ||
          "Login failed. Please try again."
        );

      } else {

        setError(
          "Can't reach the server. Make sure the backend is running."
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
              <img src="/stoxup-icon.png" alt="" />
            </div>

            <div className="brand-name">
              Stoxup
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
                <SketchIcon name="chart" size={26} />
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
                <SketchIcon name="briefcase" size={26} />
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
                <SketchIcon name="news" size={26} />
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
                <SketchIcon name="bulb" size={26} />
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

        <form className="login-card" onSubmit={loginUser} noValidate>


          {/* Lock Icon */}

          <div className="lock-wrapper">

            <div className="lock-icon">
              <SketchIcon name="lock" size={40} />
            </div>

          </div>


          {/* Heading */}

          <h2>
            Welcome Back!
          </h2>

          <p className="login-subtitle">
            Login to continue to your account
          </p>

          {error && (
            <div className="form-message form-error" role="alert">
              {error}
            </div>
          )}

          {notice && (
            <div className="form-message form-info" role="status">
              {notice}
            </div>
          )}


          {/* Username */}

          <label className="field-label" htmlFor="login-username">
            Username
          </label>

          <div className="input-group">

            <span className="input-icon">
              <SketchIcon name="user" size={21} />
            </span>

            <input
              id="login-username"
              autoComplete="username"
              type="text"
              placeholder="Enter your username"
              value={username}
              onChange={(e) =>
                setUsername(e.target.value)
              }
              onKeyDown={handleKeyDown}
            />

          </div>


          {/* Password */}

          <label className="field-label" htmlFor="login-password">
            Password
          </label>

          <div className="input-group">

            <span className="input-icon">
              <SketchIcon name="lock" size={21} />
            </span>

            <input
              id="login-password"
              autoComplete="current-password"
              type={
                showPassword
                  ? "text"
                  : "password"
              }
              placeholder="Enter your password"
              value={password}
              onChange={(e) =>
                setPassword(e.target.value)
              }
              onKeyDown={handleKeyDown}
            />

            <button
              type="button"
              className="password-toggle"
              aria-label={showPassword ? "Hide password" : "Show password"}
              onClick={() =>
                setShowPassword(!showPassword)
              }
            >
              {showPassword
                ? <SketchIcon name="eyeOff" size={22} />
                : <SketchIcon name="eye" size={22} />}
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
                setNotice(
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
            type="submit"
            disabled={loading}
          >

            {loading ? (

              <>
                <span className="spinner"></span>
                Logging in...
              </>

            ) : (

              <>
                <SketchIcon name="arrow" size={22} />

                Login
              </>

            )}

          </button>


          {/* Register */}

          <p className="register-text">

            Don't have an account?

            <Link to="/register">
              Register here
            </Link>

          </p>

        </form>

      </div>

    </div>

  );

}

export default Login;