// 
// CropSense  Protected Route Component
// Guards routes based on JWT authentication & user role
// 

import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

/**
 * ProtectedRoute  wraps pages that require authentication.
 *
 * @param {React.ReactNode} children    the page component to render
 * @param {string[]} allowedRoles       roles permitted to access this route
 */
function ProtectedRoute({ children, allowedRoles = [] }) {
  const { user, token, isLoading } = useAuth();
  const location = useLocation();

  //  Show loading state while auth is being verified 
  if (isLoading) {
    return (
      <div style={{
        minHeight: "100vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        flexDirection: "column",
        gap: "12px",
        fontFamily: "Inter, sans-serif"
      }}>
        <div style={{
          width: "40px",
          height: "40px",
          border: "4px solid #e8f5ee",
          borderTopColor: "#1a5c38",
          borderRadius: "50%",
          animation: "spin 0.8s linear infinite"
        }} />
        <p style={{ color: "#4caf7d", fontSize: "14px", fontWeight: 500 }}>
          Verifying access...
        </p>
        <style>{`
          @keyframes spin { to { transform: rotate(360deg); } }
        `}</style>
      </div>
    );
  }

  //  No token  redirect to login 
  if (!token || !user) {
    return (
      <Navigate
        to="/login"
        state={{ from: location.pathname }}
        replace
      />
    );
  }

  //  Role not permitted  redirect based on actual role 
  if (allowedRoles.length > 0 && !allowedRoles.includes(user.role)) {
    const redirectPath = user.role === "admin" ? "/admin" : "/dashboard";
    return <Navigate to={redirectPath} replace />;
  }

  //  Access granted 
  return children;
}

export default ProtectedRoute;