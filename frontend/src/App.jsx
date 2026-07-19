import { BrowserRouter, Routes, Route } from "react-router-dom";

import Navbar from "./components/Navbar";
import Sidebar from "./components/Sidebar";
import ProtectedRoute from "./components/ProtectedRoute";

import Chat from "./pages/Chat";
import Stock from "./pages/Stock";
import Portfolio from "./pages/Portfolio";
import News from "./pages/News";
import Login from "./pages/Login";
import Register from "./pages/Register";

import "./App.css";

function DashboardLayout() {
  return (
    <>
      <Navbar />

      <div className="app">

        <Sidebar />

        <div className="main-content">

          <Routes>
            <Route path="/" element={<Chat />} />
            <Route path="/chat" element={<Chat />} />
            <Route path="/stock" element={<Stock />} />
            <Route path="/portfolio" element={<Portfolio />} />
            <Route path="/news" element={<News />} />
          </Routes>

        </div>

      </div>
    </>
  );
}

function App() {
  return (
    <BrowserRouter>

      <Routes>

        <Route path="/login" element={<Login />} />

        <Route path="/register" element={<Register />} />

        <Route
          path="/*"
          element={
            <ProtectedRoute>
              <DashboardLayout />
            </ProtectedRoute>
          }
        />

      </Routes>

    </BrowserRouter>
  );
}

export default App;