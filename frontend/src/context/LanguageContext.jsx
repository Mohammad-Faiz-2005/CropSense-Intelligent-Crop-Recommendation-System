// 
// CropSense  Language Context
// Manages global language state, synced with i18next & backend
// 

import React, { createContext, useContext, useState, useEffect } from "react";
import { useTranslation } from "react-i18next";
import toast from "react-hot-toast";

import { changeLanguage, getCurrentLanguage, LANGUAGE_OPTIONS } from "../i18n.js";
import { useAuth } from "./AuthContext.jsx";
import api from "../services/api.js";

//  Create Context 
const LanguageContext = createContext(null);

//  Provider Component 
export function LanguageProvider({ children }) {
  const { i18n } = useTranslation();
  const { user, isAuthenticated, updateUser } = useAuth();
  const [language, setLanguage] = useState(getCurrentLanguage());
  const [isSyncing, setSyncing] = useState(false);

  //  Sync With User's Saved Preference on Login 
  useEffect(() => {
    if (isAuthenticated && user?.language && user.language !== language) {
      changeLanguage(user.language);
      setLanguage(user.language);
    }
  }, [isAuthenticated, user]);

  //  Switch Language 
  const switchLanguage = async (langCode) => {
    if (!["en", "hi", "mr"].includes(langCode)) {
      console.warn(` Unsupported language code: ${langCode}`);
      return;
    }

    if (langCode === language) return; // No change needed

    // Update UI immediately for snappy feel
    changeLanguage(langCode);
    setLanguage(langCode);

    const langLabel = LANGUAGE_OPTIONS.find(l => l.code === langCode)?.native || langCode;
    toast.success(`Language changed to ${langLabel}`);

    // Persist preference to backend if logged in
    if (isAuthenticated) {
      try {
        setSyncing(true);
        await api.put("/api/auth/language", { language: langCode });
        updateUser({ language: langCode });
      } catch (error) {
        console.error(" Failed to sync language to backend:", error);
        // Non-blocking  UI already updated, just log the issue
      } finally {
        setSyncing(false);
      }
    }
  };

  //  Context Value 
  const value = {
    language,
    isSyncing,
    switchLanguage,
    languageOptions: LANGUAGE_OPTIONS,
    isRTL: false, // Reserved for future RTL language support
  };

  return (
    <LanguageContext.Provider value={value}>
      {children}
    </LanguageContext.Provider>
  );
}

//  Custom Hook 
export function useLanguage() {
  const context = useContext(LanguageContext);
  if (!context) {
    throw new Error("useLanguage must be used within a LanguageProvider");
  }
  return context;
}