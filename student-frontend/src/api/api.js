import axios from "axios";

const BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000/api/";

const api = axios.create({
  baseURL: BASE,
});

// Attach JWT token automatically if present
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) {
    config.headers = config.headers || {};
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default api;
