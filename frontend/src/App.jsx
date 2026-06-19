// 
// CropSense  Main App Component
// Defines all routes and page-level access control
// 

import { Routes, Route, Navigate } from "react-router-dom";

import ProtectedRoute from "./components/ProtectedRoute.jsx";

//  Public Pages 
import Landing  from "./pages/Landing.jsx";
import Login    from "./pages/Login.jsx";
import Register from "./pages/Register.jsx";

//  Farmer Pages 
import Dashboard       from "./pages/Dashboard.jsx";
import SoilInput       from "./pages/SoilInput.jsx";
import CropResult      from "./pages/CropResult.jsx";
import Fertilizer      from "./pages/Fertilizer.jsx";
import YieldPredict    from "./pages/YieldPredict.jsx";
import Alerts          from "./pages/Alerts.jsx";
import History         from "./pages/History.jsx";
import Report          from "./pages/Report.jsx";
import ModelComparison from "./pages/ModelComparison.jsx";

//  Admin Pages 
import AdminPanel from "./pages/AdminPanel.jsx";

function App() {
  return (
    <Routes>
      {/*  Public Routes  */}
      <Route path="/"          element={<Landing  />} />
      <Route path="/login"     element={<Login    />} />
      <Route path="/register"  element={<Register />} />

      {/*  Farmer Protected Routes  */}
      <Route
        path="/dashboard"
        element={
          <ProtectedRoute allowedRoles={["farmer"]}>
            <Dashboard />
          </ProtectedRoute>
        }
      />
      <Route
        path="/soil-input"
        element={
          <ProtectedRoute allowedRoles={["farmer"]}>
            <SoilInput />
          </ProtectedRoute>
        }
      />
      <Route
        path="/crop-result/:testId"
        element={
          <ProtectedRoute allowedRoles={["farmer"]}>
            <CropResult />
          </ProtectedRoute>
        }
      />
      <Route
        path="/fertilizer/:testId"
        element={
          <ProtectedRoute allowedRoles={["farmer"]}>
            <Fertilizer />
          </ProtectedRoute>
        }
      />
      <Route
        path="/yield/:testId"
        element={
          <ProtectedRoute allowedRoles={["farmer"]}>
            <YieldPredict />
          </ProtectedRoute>
        }
      />
      <Route
        path="/alerts"
        element={
          <ProtectedRoute allowedRoles={["farmer"]}>
            <Alerts />
          </ProtectedRoute>
        }
      />
      <Route
        path="/history"
        element={
          <ProtectedRoute allowedRoles={["farmer"]}>
            <History />
          </ProtectedRoute>
        }
      />
      <Route
        path="/report/:testId"
        element={
          <ProtectedRoute allowedRoles={["farmer"]}>
            <Report />
          </ProtectedRoute>
        }
      />
      <Route
        path="/model-comparison"
        element={
          <ProtectedRoute allowedRoles={["farmer", "admin"]}>
            <ModelComparison />
          </ProtectedRoute>
        }
      />

      {/*  Admin Protected Routes  */}
      <Route
        path="/admin"
        element={
          <ProtectedRoute allowedRoles={["admin"]}>
            <AdminPanel />
          </ProtectedRoute>
        }
      />

      {/*  404 Fallback  */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default App;