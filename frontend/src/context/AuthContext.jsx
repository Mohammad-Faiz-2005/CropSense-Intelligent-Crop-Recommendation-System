// 
// CropSense  Authentication Context
// Manages global auth state: user, token, login, logout
// 

import React, { createContext, useContext, useState, useEffect } from "react";
import { jwtDecode } from "jwt-decode";
import toast from "react-hot-toast";

import api from "../services/api.js";

//  Create Context 
const AuthContext = createContext(null);

const TOKEN_KEY = "cropsense_token";
const USER_KEY  = "cropsense_user";

//  Provider Component 
export function AuthProvider({ children }) {
  const [user, setUser]       = useState(null);
  const [token, setToken]     = useState(null);
  const [isLoading, setLoading] = useState(true);

  //  Restore Session on App Load 
  useEffect(() => {
    try {
      const storedToken = localStorage.getItem(TOKEN_KEY);
      const storedUser  = localStorage.getItem(USER_KEY);

      if (storedToken && storedUser) {
        const decoded = jwtDecode(storedToken);
        const now     = Date.now() / 1000;

        if (decoded.exp && decoded.exp > now) {
          setToken(storedToken);
          setUser(JSON.parse(storedUser));
        } else {
          // Token expired  clear session
          clearSession();
        }
      }
    } catch (error) {
      console.error(" Session restore failed:", error);
      clearSession();
    } finally {
      setLoading(false);
    }
  }, []);

  //  Clear Session Helper 
  const clearSession = () => {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
    setToken(null);
    setUser(null);
  };

  //  Login 
  const login = async (email, password) => {
    try {
      const response = await api.post("/api/auth/login", { email, password });
      const { access_token, user: userData } = response.data;

      localStorage.setItem(TOKEN_KEY, access_token);
      localStorage.setItem(USER_KEY, JSON.stringify(userData));

      setToken(access_token);
      setUser(userData);

      toast.success(`Welcome back, ${userData.name}!`);
      return { success: true, user: userData };

    } catch (error) {
      const message = error.response?.data?.detail || "Login failed  please try again";
      toast.error(message);
      return { success: false, message };
    }
  };

  //  Register 
  const register = async (formData) => {
    try {
      const response = await api.post("/api/auth/register", formData);
      const { access_token, user: userData } = response.data;

      localStorage.setItem(TOKEN_KEY, access_token);
      localStorage.setItem(USER_KEY, JSON.stringify(userData));

      setToken(access_token);
      setUser(userData);

      toast.success("Registration successful! Welcome to CropSense 🌱");
      return { success: true, user: userData };

    } catch (error) {
      const message = error.response?.data?.detail || "Registration failed  please try again";
      toast.error(message);
      return { success: false, message };
    }
  };

  //  Logout 
  const logout = () => {
    clearSession();
    toast.success("Logged out successfully");
  };

  //  Update User Data (after profile edit) 
  const updateUser = (updatedFields) => {
    const newUser = { ...user, ...updatedFields };
    setUser(newUser);
    localStorage.setItem(USER_KEY, JSON.stringify(newUser));
  };

  //  Context Value 
  const value = {
    user,
    token,
    isLoading,
    isAuthenticated: !!token && !!user,
    login,
    register,
    logout,
    updateUser,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

//  Custom Hook 
export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}