// 
// CropSense  Auth Service
// Wraps all authentication-related API calls
// 

import api from "./api.js";

//  Register New User 
export const registerUser = async (formData) => {
  const response = await api.post("/api/auth/register", formData);
  return response.data;
};

//  Login 
export const loginUser = async (email, password) => {
  const response = await api.post("/api/auth/login", { email, password });
  return response.data;
};

//  Get Current Profile 
export const getProfile = async () => {
  const response = await api.get("/api/auth/profile");
  return response.data;
};

//  Update Profile 
export const updateProfile = async (data) => {
  const response = await api.put("/api/auth/profile", data);
  return response.data;
};

//  Update Language Preference 
export const updateLanguage = async (language) => {
  const response = await api.put("/api/auth/language", { language });
  return response.data;
};

//  Change Password 
export const changePassword = async (oldPassword, newPassword) => {
  const response = await api.put("/api/auth/change-password", {
    old_password: oldPassword,
    new_password: newPassword,
  });
  return response.data;
};

//  Delete Account 
export const deleteAccount = async (password) => {
  const response = await api.delete("/api/auth/account", {
    data: { password },
  });
  return response.data;
};