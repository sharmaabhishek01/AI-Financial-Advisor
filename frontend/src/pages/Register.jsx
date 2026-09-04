
import { useState } from "react";
import axios from "axios";
import { Link, useNavigate } from "react-router-dom";
import "./Register.css";

function Register() {

  const navigate = useNavigate();

  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const registerUser = async () => {

    // Basic validation
    if (
      !username.trim() ||
      !email.trim() ||
      !password.trim()
    ) {
      alert("Please fill all fields.");
      return;
    }

    try {

      const response = await axios.post(
        "http://127.0.0.1:8000/register",
        {
          username: username.trim(),
          email: email.trim(),
          password
        }
      );

      // Check backend response
      if (
        response.data.message ===
        "Username already exists"
      ) {
        alert("Username already exists.");
        return;
      }

      alert(
        response.data.message ||
        "Registration Successful"
      );

      // Go to login page
      navigate("/login");

    } catch (error) {

      console.log("Registration Error:", error);

      alert(
        error.response?.data?.detail ||
        "Registration Failed. Please try again."
      );
    }
  };

  return (
    <div className="login-container">

      {/* ================= LEFT SECTION ================= */}

      <div className="left-section">

        <div className="left-content">

          <h1>
            Start Your Financial Journey
          </h1>

          <p>
            Create your account and unlock powerful
            AI tools for stock analysis, portfolio
            management, market predictions, and
            financial planning.
          </p>

          <ul className="feature-list">

            <li>
              📈 Real-Time Stock Analysis
            </li>

            <li>
              💼 AI Portfolio Recommendations
            </li>

            <li>
              🤖 Financial AI Assistant
            </li>

            <li>
              📰 Personalized Market News
            </li>

            <li>
              🔒 Secure User Authentication
            </li>

          </ul>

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


      {/* ================= RIGHT SECTION ================= */}

      <div className="right-section">

        <div className="login-card">

          {/* Logo */}

          <div className="login-logo">
            🚀
          </div>


          {/* Title */}

          <h2 className="login-title">
            Create Account
          </h2>


          {/* Subtitle */}

          <p className="login-subtitle">
            Join AI Financial Advisor Today
          </p>


          {/* Username */}

          <input
            className="login-input"
            type="text"
            placeholder="Username"
            value={username}
            onChange={(e) =>
              setUsername(e.target.value)
            }
          />


          {/* Email */}

          <input
            className="login-input"
            type="email"
            placeholder="Email Address"
            value={email}
            onChange={(e) =>
              setEmail(e.target.value)
            }
          />


          {/* Password */}

          <input
            className="login-input"
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) =>
              setPassword(e.target.value)
            }
          />


          {/* Register Button */}

          <button
            className="login-btn"
            onClick={registerUser}
          >
            Create Account
          </button>


          {/* Login Link */}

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