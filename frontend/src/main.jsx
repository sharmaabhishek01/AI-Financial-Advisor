import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.jsx'
import axios from 'axios'

// Backend address. Set VITE_API_URL when building for a server (see frontend/.env.example)
axios.defaults.baseURL = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/$/, '')

// Send the login token with every API request
axios.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// If the token is missing or expired, go back to the login page
axios.interceptors.response.use(
  (response) => response,
  (error) => {
    const { status, data } = error.response ?? {}
    if (status === 401 && !error.config.url.endsWith('/login')) {
      localStorage.removeItem('token')
      sessionStorage.removeItem('chat')
      window.location.assign('/login')
    }
    // Turn validation error lists into readable text
    if (Array.isArray(data?.detail)) {
      data.detail = data.detail.map((d) => `${d.loc.at(-1)}: ${d.msg}`).join('\n')
    }
    return Promise.reject(error)
  },
)

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
