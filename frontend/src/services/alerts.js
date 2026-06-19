// 
// CropSense  Alerts Service
// Wraps all weather alert related API calls
// 

import api from "./api.js";

//  Generate New Alerts for Farmer Location 
export const generateAlerts = async (location) => {
  const response = await api.post("/api/alerts/generate", { location });
  return response.data;
};

//  Get All Alerts 
export const getAllAlerts = async (unreadOnly = false, limit = 20) => {
  const response = await api.get("/api/alerts/all", {
    params: { unread_only: unreadOnly, limit },
  });
  return response.data;
};

//  Get Alert Summary (for Dashboard) 
export const getAlertSummary = async () => {
  const response = await api.get("/api/alerts/summary");
  return response.data;
};

//  Get Unread Count (for Navbar Badge) 
export const getUnreadCount = async () => {
  const response = await api.get("/api/alerts/unread-count");
  return response.data;
};

//  Mark Single Alert as Read 
export const markAlertRead = async (alertId) => {
  const response = await api.put(`/api/alerts/read/${alertId}`);
  return response.data;
};

//  Mark All Alerts as Read 
export const markAllAlertsRead = async () => {
  const response = await api.put("/api/alerts/read-all");
  return response.data;
};

//  Cleanup Old Read Alerts 
export const cleanupOldAlerts = async (days = 30) => {
  const response = await api.delete("/api/alerts/cleanup", {
    params: { days },
  });
  return response.data;
};