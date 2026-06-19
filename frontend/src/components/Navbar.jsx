// 
// CropSense  Navbar Component
// Top navigation with logo, links, language switcher & profile
// 

import { useState, useEffect, useRef } from "react";
import { Link, useNavigate, useLocation } from "react-router-dom";
import { useTranslation } from "react-i18next";
import {
  Sprout, Bell, Globe, ChevronDown,
  User, LogOut, Menu, X
} from "lucide-react";

import { useAuth } from "../context/AuthContext.jsx";
import { useLanguage } from "../context/LanguageContext.jsx";
import { getUnreadCount } from "../services/alerts.js";

function Navbar() {
  const { t } = useTranslation();
  const { user, logout } = useAuth();
  const { language, switchLanguage, languageOptions } = useLanguage();
  const navigate = useNavigate();
  const location = useLocation();

  const [unreadCount, setUnreadCount]   = useState(0);
  const [langMenuOpen, setLangMenuOpen] = useState(false);
  const [profileOpen, setProfileOpen]   = useState(false);
  const [mobileOpen, setMobileOpen]     = useState(false);

  const langRef    = useRef(null);
  const profileRef = useRef(null);

  //  Close dropdowns when clicking outside 
  useEffect(() => {
    const handleClickOutside = (e) => {
      if (langRef.current && !langRef.current.contains(e.target)) {
        setLangMenuOpen(false);
      }
      if (profileRef.current && !profileRef.current.contains(e.target)) {
        setProfileOpen(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  //  Poll unread alert count every 60s 
  useEffect(() => {
    if (!user || user.role !== "farmer") return;

    const fetchCount = async () => {
      try {
        const data = await getUnreadCount();
        setUnreadCount(data.unread_count || 0);
      } catch {
        // Silent fail  badge just won't update this cycle
      }
    };

    fetchCount();
    const interval = setInterval(fetchCount, 60000);
    return () => clearInterval(interval);
  }, [user, location.pathname]);

  const handleLogout = () => {
    setProfileOpen(false);
    logout();
    navigate("/login");
  };

  const navLinks = user?.role === "farmer"
    ? [
        { path: "/dashboard",        label: t("nav.dashboard") },
        { path: "/soil-input",       label: t("nav.soilInput") },
        { path: "/history",          label: t("nav.history") },
        { path: "/alerts",           label: t("nav.alerts") },
        { path: "/model-comparison", label: t("nav.modelComparison") },
      ]
    : user?.role === "admin"
    ? [
        { path: "/admin",            label: t("nav.admin") },
        { path: "/model-comparison", label: t("nav.modelComparison") },
      ]
    : [];

  return (
    <nav className="bg-white border-b border-primary-100 sticky top-0 z-50 shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">

        {/*  Logo  */}
        <Link
          to={user ? (user.role === "admin" ? "/admin" : "/dashboard") : "/"}
          className="flex items-center gap-2"
        >
          <div className="w-9 h-9 bg-primary-600 rounded-lg flex items-center justify-center">
            <Sprout className="w-5 h-5 text-white" />
          </div>
          <span className="font-heading font-bold text-lg text-primary-700">
            CropSense
          </span>
        </Link>

        {/*  Desktop Nav Links  */}
        {user && (
          <div className="hidden md:flex items-center gap-1">
            {navLinks.map((link) => (
              <Link
                key={link.path}
                to={link.path}
                className={`px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  location.pathname === link.path
                    ? "bg-primary-50 text-primary-700"
                    : "text-gray-600 hover:bg-gray-50 hover:text-primary-600"
                }`}
              >
                {link.label}
              </Link>
            ))}
          </div>
        )}

        {/*  Right Side Actions  */}
        <div className="flex items-center gap-2">

          {/* Language Switcher */}
          <div className="relative" ref={langRef}>
            <button
              onClick={() => setLangMenuOpen(!langMenuOpen)}
              className="flex items-center gap-1 px-2.5 py-2 rounded-lg text-sm text-gray-600 hover:bg-gray-50"
              aria-label="Switch language"
            >
              <Globe className="w-4 h-4" />
              <span className="hidden sm:inline uppercase text-xs font-semibold">
                {language}
              </span>
              <ChevronDown className="w-3.5 h-3.5" />
            </button>

            {langMenuOpen && (
              <div className="absolute right-0 mt-2 w-40 bg-white border border-gray-100 rounded-xl shadow-cardHover py-1 animate-fadeUp">
                {languageOptions.map((opt) => (
                  <button
                    key={opt.code}
                    onClick={() => { switchLanguage(opt.code); setLangMenuOpen(false); }}
                    className={`w-full text-left px-4 py-2 text-sm hover:bg-primary-50 ${
                      language === opt.code ? "text-primary-700 font-semibold" : "text-gray-700"
                    }`}
                  >
                    {opt.native}
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Alert Bell (Farmers only) */}
          {user?.role === "farmer" && (
            <Link
              to="/alerts"
              className="relative p-2 rounded-lg text-gray-600 hover:bg-gray-50"
              aria-label="Alerts"
            >
              <Bell className="w-5 h-5" />
              {unreadCount > 0 && (
                <span className="absolute -top-0.5 -right-0.5 w-4.5 h-4.5 min-w-[18px] px-1 bg-accent-red text-white text-[10px] font-bold rounded-full flex items-center justify-center">
                  {unreadCount > 9 ? "9+" : unreadCount}
                </span>
              )}
            </Link>
          )}

          {/* Profile Dropdown */}
          {user ? (
            <div className="relative" ref={profileRef}>
              <button
                onClick={() => setProfileOpen(!profileOpen)}
                className="flex items-center gap-2 px-2 py-1.5 rounded-lg hover:bg-gray-50"
              >
                <div className="w-8 h-8 bg-primary-100 rounded-full flex items-center justify-center text-primary-700 font-semibold text-sm">
                  {user.name?.charAt(0).toUpperCase()}
                </div>
              </button>

              {profileOpen && (
                <div className="absolute right-0 mt-2 w-48 bg-white border border-gray-100 rounded-xl shadow-cardHover py-1 animate-fadeUp">
                  <div className="px-4 py-2.5 border-b border-gray-100">
                    <p className="text-sm font-semibold text-gray-800 truncate">{user.name}</p>
                    <p className="text-xs text-gray-500 truncate">{user.email}</p>
                  </div>
                  <button
                    onClick={handleLogout}
                    className="w-full flex items-center gap-2 px-4 py-2.5 text-sm text-accent-red hover:bg-red-50"
                  >
                    <LogOut className="w-4 h-4" />
                    {t("nav.logout")}
                  </button>
                </div>
              )}
            </div>
          ) : (
            <Link
              to="/login"
              className="px-4 py-2 bg-primary-600 text-white text-sm font-medium rounded-lg hover:bg-primary-700"
            >
              {t("landing.login")}
            </Link>
          )}

          {/* Mobile Menu Toggle */}
          {user && (
            <button
              className="md:hidden p-2 rounded-lg text-gray-600 hover:bg-gray-50"
              onClick={() => setMobileOpen(!mobileOpen)}
            >
              {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          )}
        </div>
      </div>

      {/*  Mobile Nav Menu  */}
      {mobileOpen && user && (
        <div className="md:hidden border-t border-gray-100 px-4 py-2 space-y-1 animate-fadeUp">
          {navLinks.map((link) => (
            <Link
              key={link.path}
              to={link.path}
              onClick={() => setMobileOpen(false)}
              className={`block px-3 py-2.5 rounded-lg text-sm font-medium ${
                location.pathname === link.path
                  ? "bg-primary-50 text-primary-700"
                  : "text-gray-600"
              }`}
            >
              {link.label}
            </Link>
          ))}
        </div>
      )}
    </nav>
  );
}

export default Navbar;