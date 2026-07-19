import "./Navbar.css";
import { useNavigate } from "react-router-dom";

function Navbar() {

  const navigate = useNavigate();

  const logout = () => {

    localStorage.removeItem("token");

    navigate("/login");
  };

  return (
    <nav>
     
      <h2>AI Financial Advisor</h2>

      <button
        className="logout-btn"
        onClick={logout}
      >
       Logout
      </button>

    </nav>
  );
}

export default Navbar;