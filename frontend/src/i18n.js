// 
// CropSense  i18next Configuration
// Sets up multilingual support (English, Hindi, Marathi)
// 

import i18n from "i18next";
import { initReactI18next } from "react-i18next";
import LanguageDetector from "i18next-browser-languagedetector";

import en from "./locales/en.json";
import hi from "./locales/hi.json";
import mr from "./locales/mr.json";

//  Resources 
const resources = {
  en: { translation: en },
  hi: { translation: hi },
  mr: { translation: mr },
};

//  Initialize i18next 
i18n
  .use(LanguageDetector)       // Detect browser language
  .use(initReactI18next)       // Bind to React
  .init({
    resources,
    fallbackLng: "en",
    supportedLngs: ["en", "hi", "mr"],

    //  Language Detection Settings 
    detection: {
      order: ["localStorage", "navigator", "htmlTag"],
      caches: ["localStorage"],
      lookupLocalStorage: "cropsense_language",
    },

    interpolation: {
      escapeValue: false, // React already escapes values
    },

    //  Debugging (disable in production) 
    debug: false,

    react: {
      useSuspense: false, // Avoid suspense loading issues
    },
  });

//  Helper  Change Language 
export const changeLanguage = (lang) => {
  if (["en", "hi", "mr"].includes(lang)) {
    i18n.changeLanguage(lang);
    localStorage.setItem("cropsense_language", lang);
    document.documentElement.setAttribute("lang", lang);
  }
};

//  Helper  Get Current Language 
export const getCurrentLanguage = () => {
  return i18n.language || "en";
};

//  Language Display Names 
export const LANGUAGE_OPTIONS = [
  { code: "en", label: "English",  native: "English" },
  { code: "hi", label: "Hindi",    native: "हिंदी" },
  { code: "mr", label: "Marathi",  native: "मराठी" },
];

export default i18n;