import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { Toaster } from "react-hot-toast";

import App from "./App.jsx";
import { AuthProvider } from "./context/AuthContext.jsx";
import { LanguageProvider } from "./context/LanguageContext.jsx";
import "./i18n.js";
import "./index.css";

class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    console.error(" CropSense Error Boundary caught:", error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div style={{
          minHeight: "100vh", display: "flex", alignItems: "center",
          justifyContent: "center", flexDirection: "column",
          fontFamily: "Inter, sans-serif", padding: "20px", textAlign: "center"
        }}>
          <h1 style={{ fontSize: "24px", color: "#1a5c38", marginBottom: "12px" }}>
            🌱 Something went wrong
          </h1>
          <p style={{ color: "#666", marginBottom: "20px" }}>
            CropSense encountered an unexpected error. Please refresh the page.
          </p>
          <button
            onClick={() => window.location.reload()}
            style={{
              padding: "10px 24px", background: "#1a5c38", color: "white",
              border: "none", borderRadius: "8px", cursor: "pointer",
              fontSize: "14px", fontWeight: 600
            }}
          >
            Reload Page
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}

const root = ReactDOM.createRoot(document.getElementById("root"));

root.render(
  <React.StrictMode>
    <ErrorBoundary>
      <BrowserRouter>
        <AuthProvider>
          <LanguageProvider>
            <App />
            <Toaster
              position="top-right"
              toastOptions={{
                duration: 4000,
                style: { background: "#1a5c38", color: "#fff", fontSize: "14px", borderRadius: "10px", padding: "12px 16px" },
                success: { iconTheme: { primary: "#22c55e", secondary: "#fff" } },
                error: { style: { background: "#ef4444" }, iconTheme: { primary: "#fff", secondary: "#ef4444" } }
              }}
            />
          </LanguageProvider>
        </AuthProvider>
      </BrowserRouter>
    </ErrorBoundary>
  </React.StrictMode>
);