// 
// CropSense  Axios API Instance
// Centralized HTTP client with auth interceptors & error handling
// 

import axios from "axios";
import toast from "react-hot-toast";

//  Base Configuration 
const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 15000, // 15 second timeout
  headers: {
    "Content-Type": "application/json",
  },
});

//  Request Interceptor  Attach JWT Token 
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("cropsense_token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    console.error(" Request setup error:", error);
    return Promise.reject(error);
  }
);

//  Response Interceptor  Handle Errors Globally 
api.interceptors.response.use(
  (response) => response,

  (error) => {
    //  Network Error (server unreachable) 
    if (!error.response) {
      toast.error("Cannot reach server  check your connection");
      return Promise.reject(error);
    }

    const { status, data } = error.response;

    //  401  Token expired or invalid 
    if (status === 401) {
      localStorage.removeItem("cropsense_token");
      localStorage.removeItem("cropsense_user");

      // Avoid redirect loop if already on login page
      if (!window.location.pathname.includes("/login")) {
        toast.error("Session expired  please login again");
        window.location.href = "/login";
      }
      return Promise.reject(error);
    }

    //  403  Forbidden (blocked user / wrong role) 
    if (status === 403) {
      toast.error(data?.detail || "Access denied");
      return Promise.reject(error);
    }

    //  404  Not found 
    if (status === 404) {
      // Silent  let calling component decide how to handle
      return Promise.reject(error);
    }

    //  422  Validation error 
    if (status === 422) {
      const firstError = data?.errors?.[0]?.message || data?.detail || "Invalid input";
      toast.error(firstError);
      return Promise.reject(error);
    }

    //  500+  Server error 
    if (status >= 500) {
      toast.error("Server error  please try again shortly");
      return Promise.reject(error);
    }

    //  Other errors 
    toast.error(data?.detail || "Something went wrong");
    return Promise.reject(error);
  }
);

export default api;