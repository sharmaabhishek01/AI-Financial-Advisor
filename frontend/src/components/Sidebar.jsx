import { Link, useLocation } from "react-router-dom";
import {
  FaComments,
  FaChartLine,
  FaWallet,
  FaNewspaper,
  FaRobot
} from "react-icons/fa";

import "./Sidebar.css";

function Sidebar() {

  const location = useLocation();

  const menuItems = [
    {
      name: "Chat",
      icon: <FaComments />,
      path: "/"
    },
    {
      name: "Stocks",
      icon: <FaChartLine />,
      path: "/stock"
    },
    {
      name: "Portfolio",
      icon: <FaWallet />,
      path: "/portfolio"
    },
    {
      name: "News",
      icon: <FaNewspaper />,
      path: "/news"
    }
  ];

  return (
    <div className="sidebar">

      <div className="sidebar-logo">
        <FaRobot />
        <span>Finance AI</span>
      </div>

      <div className="sidebar-menu">

        {menuItems.map((item) => (
          <Link
            key={item.path}
            to={item.path}
            className={`sidebar-link ${
              location.pathname === item.path
                ? "active"
                : ""
            }`}
          >
            {item.icon}
            <span>{item.name}</span>
          </Link>
        ))}

      </div>

      <div className="sidebar-footer">
        AI Financial Advisor
      </div>

    </div>
  );
}

export default Sidebar;