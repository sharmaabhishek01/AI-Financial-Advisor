import { useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import { FaBars, FaChartLine, FaComments, FaHome, FaNewspaper, FaRobot, FaTimes, FaWallet } from "react-icons/fa";
import "./Navbar.css";

const links = [
  { name: "Dashboard", path: "/", icon: <FaHome />, end: true },
  { name: "Chat", path: "/chat", icon: <FaComments /> },
  { name: "Stocks", path: "/stock", icon: <FaChartLine /> },
  { name: "Portfolio", path: "/portfolio", icon: <FaWallet /> },
  { name: "News", path: "/news", icon: <FaNewspaper /> },
];

function Navbar() {
  const [open, setOpen] = useState(false);
  const navigate = useNavigate();

  const logout = () => {
    localStorage.removeItem("token");
    sessionStorage.removeItem("chat");
    navigate("/login");
  };

  return (
    <header className="topnav">
      <NavLink to="/" className="topnav-brand" onClick={() => setOpen(false)}>
        <FaRobot />
        <span>AI Finance Advisor</span>
      </NavLink>

      <button
        type="button"
        className="topnav-toggle"
        aria-label={open ? "Close menu" : "Open menu"}
        aria-expanded={open}
        onClick={() => setOpen(!open)}
      >
        {open ? <FaTimes /> : <FaBars />}
      </button>

      <nav className={`topnav-menu ${open ? "open" : ""}`}>
        {links.map((link) => (
          <NavLink key={link.path} to={link.path} end={link.end} className="topnav-link" onClick={() => setOpen(false)}>
            {link.icon}
            <span>{link.name}</span>
          </NavLink>
        ))}
        <button type="button" className="topnav-logout" onClick={logout}>
          Log out
        </button>
      </nav>
    </header>
  );
}

export default Navbar;
