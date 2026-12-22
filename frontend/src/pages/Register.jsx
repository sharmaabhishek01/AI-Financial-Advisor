import { useEffect, useRef, useState } from "react";
import axios from "axios";
import { Link, useNavigate } from "react-router-dom";
import "./Register.css";
import SketchIcon from "../components/SketchIcon";

const EMAIL_PATTERN = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;

// Same rules as the server, so people get instant feedback
function validate({ username, email, password }) {
  if (username.length < 3) return "Username must be at least 3 characters.";
  if (username.length > 50) return "Username must be 50 characters or fewer.";
  if (!EMAIL_PATTERN.test(email)) return "Please enter a valid email address.";
  if (password.length < 6) return "Password must be at least 6 characters.";
  return "";
}

function Register() {
  const navigate = useNavigate();
  const redirectTimer = useRef(null);

  const [form, setForm] = useState({ username: "", email: "", password: "" });
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => () => clearTimeout(redirectTimer.current), []);

  const update = (field) => (event) => {
    setForm((prev) => ({ ...prev, [field]: event.target.value }));
    setError("");
  };

  const registerUser = async (event) => {
    event.preventDefault();
    if (loading || success) return;

    const clean = {
      username: form.username.trim(),
      email: form.email.trim(),
      password: form.password,
    };

    const problem = validate(clean);
    if (problem) {
      setError(problem);
      return;
    }

    try {
      setLoading(true);
      setError("");

      await axios.post("http://127.0.0.1:8000/register", clean);

      setSuccess("Account created! Taking you to the login page...");
      redirectTimer.current = setTimeout(() => navigate("/login"), 1500);
    } catch (err) {
      console.log("Registration Error:", err);

      if (!err.response) {
        setError("Can't reach the server. Make sure the backend is running.");
      } else {
        setError(
          err.response.data?.detail || "Registration failed. Please try again."
        );
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-container">

      {/* ================= LEFT SECTION ================= */}

      <div className="left-section">

        <div className="left-content">

          <h1>Start Your Financial Journey</h1>

          <p>
            Create your account and unlock AI tools for stock analysis,
            portfolio review, market news and financial planning.
          </p>

          <ul className="feature-list">
            <li><SketchIcon name="chart" /> Stock Analysis and Predictions</li>
            <li><SketchIcon name="briefcase" /> AI Portfolio Review</li>
            <li><SketchIcon name="robot" /> Finance AI Assistant</li>
            <li><SketchIcon name="news" /> Market News Summaries</li>
            <li><SketchIcon name="shield" /> Secure Login</li>
          </ul>

          <div className="quote-box">
            <span className="quote-icon">“</span>

            <div>
              <p>The best investment you can make is in yourself.</p>
              <span>— Warren Buffett</span>
            </div>
          </div>

        </div>

      </div>


      {/* ================= RIGHT SECTION ================= */}

      <div className="right-section">

        <form className="login-card" onSubmit={registerUser} noValidate>

          <div className="login-logo">
            <img src="/stoxup-icon.png" alt="Stoxup" />
          </div>

          <h2 className="login-title">Create Account</h2>

          <p className="login-subtitle">Join Stoxup Today</p>

          {error && (
            <div className="form-message form-error" role="alert">
              {error}
            </div>
          )}

          {success && (
            <div className="form-message form-success" role="status">
              {success}
            </div>
          )}

          <label className="field-label" htmlFor="reg-username">Username</label>
          <input
            id="reg-username"
            className="login-input"
            type="text"
            name="username"
            aria-label="Username"
            placeholder="Choose a username"
            autoComplete="username"
            value={form.username}
            onChange={update("username")}
          />

          <label className="field-label" htmlFor="reg-email">Email address</label>
          <input
            id="reg-email"
            className="login-input"
            type="email"
            name="email"
            aria-label="Email address"
            placeholder="you@example.com"
            autoComplete="email"
            value={form.email}
            onChange={update("email")}
          />

          <label className="field-label" htmlFor="reg-password">Password</label>
          <div className="password-field">
            <input
              id="reg-password"
              className="login-input"
              type={showPassword ? "text" : "password"}
              name="password"
              aria-label="Password"
              placeholder="At least 6 characters"
              autoComplete="new-password"
              value={form.password}
              onChange={update("password")}
            />

            <button
              type="button"
              className="password-show"
              onClick={() => setShowPassword(!showPassword)}
            >
              {showPassword ? "Hide" : "Show"}
            </button>
          </div>

          <button className="login-btn" type="submit" disabled={loading || !!success}>
            {loading ? "Creating account..." : "Create Account"}
          </button>

          <p className="register-text">
            Already have an account?
            <Link to="/login"> Login</Link>
          </p>

        </form>

      </div>

    </div>
  );
}

export default Register;
