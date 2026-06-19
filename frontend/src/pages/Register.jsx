// 
// CropSense  Register Page
// New user signup with role selection & language preference
// 

import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import {
  Sprout, Mail, Lock, User, MapPin,
  Eye, EyeOff, Loader2
} from "lucide-react";

import { useAuth } from "../context/AuthContext.jsx";
import { LANGUAGE_OPTIONS } from "../i18n.js";

const INDIAN_STATES = [
  "Maharashtra", "Uttar Pradesh", "Punjab", "Haryana", "Gujarat",
  "Madhya Pradesh", "Karnataka", "Tamil Nadu", "Andhra Pradesh",
  "Telangana", "Rajasthan", "Bihar", "West Bengal", "Odisha", "Other"
];

function Register() {
  const { t }        = useTranslation();
  const { register }  = useAuth();
  const navigate      = useNavigate();

  const [formData, setFormData] = useState({
    name            : "",
    email           : "",
    password        : "",
    confirmPassword : "",
    role            : "farmer",
    language        : "en",
    location        : "",
    state           : "",
  });

  const [showPassword, setShowPassword]   = useState(false);
  const [errors, setErrors]               = useState({});
  const [isSubmitting, setSubmitting]     = useState(false);

  //  Handle Input Change 
  const handleChange = (field, value) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
    if (errors[field]) setErrors((prev) => ({ ...prev, [field]: null }));
  };

  //  Validate Form 
  const validate = () => {
    const newErrors = {};

    if (!formData.name.trim()) {
      newErrors.name = t("common.fieldRequired", "Name is required");
    } else if (!/^[a-zA-Z\s]{2,50}$/.test(formData.name.trim())) {
      newErrors.name = t("auth.invalidName", "Name must contain only letters");
    }

    if (!formData.email.trim()) {
      newErrors.email = t("common.fieldRequired", "Email is required");
    } else if (!/^\S+@\S+\.\S+$/.test(formData.email)) {
      newErrors.email = t("auth.invalidEmail", "Enter a valid email address");
    }

    if (!formData.password) {
      newErrors.password = t("common.fieldRequired", "Password is required");
    } else if (formData.password.length < 8) {
      newErrors.password = t("auth.passwordTooShort", "Password must be at least 8 characters");
    } else if (!/[A-Z]/.test(formData.password) || !/[0-9]/.test(formData.password)) {
      newErrors.password = t("auth.passwordWeak", "Password must contain an uppercase letter & a number");
    }

    if (formData.password !== formData.confirmPassword) {
      newErrors.confirmPassword = t("auth.passwordMismatch");
    }

    if (!formData.location.trim()) {
      newErrors.location = t("common.fieldRequired", "Location is required");
    }

    if (!formData.state) {
      newErrors.state = t("common.fieldRequired", "State is required");
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  //  Handle Submit 
  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) return;

    setSubmitting(true);
    const result = await register({
      name     : formData.name.trim(),
      email    : formData.email.trim().toLowerCase(),
      password : formData.password,
      role     : formData.role,
      language : formData.language,
      location : formData.location.trim(),
      state    : formData.state,
    });
    setSubmitting(false);

    if (result.success) {
      navigate(result.user.role === "admin" ? "/admin" : "/dashboard");
    }
  };

  return (
    <div className="min-h-screen bg-primary-50 flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-md">

        {/*  Logo  */}
        <Link to="/" className="flex items-center justify-center gap-2 mb-8">
          <div className="w-10 h-10 bg-primary-600 rounded-xl flex items-center justify-center">
            <Sprout className="w-5 h-5 text-white" />
          </div>
          <span className="font-heading font-bold text-xl text-primary-700">
            CropSense
          </span>
        </Link>

        {/*  Card  */}
        <div className="bg-white rounded-2xl shadow-card p-8">
          <h1 className="font-heading text-2xl font-bold text-gray-800 mb-1.5">
            {t("auth.registerTitle")}
          </h1>
          <p className="text-sm text-gray-500 mb-7">
            {t("auth.registerSubtitle")}
          </p>

          <form onSubmit={handleSubmit} className="space-y-4">

            {/* Name */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">
                {t("auth.name")}
              </label>
              <div className="relative">
                <User className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) => handleChange("name", e.target.value)}
                  className={`w-full pl-10 pr-3 py-2.5 rounded-lg border text-sm focus:outline-none focus:ring-2 transition-colors ${
                    errors.name ? "border-accent-red focus:ring-red-100" : "border-gray-200 focus:ring-primary-100 focus:border-primary-400"
                  }`}
                  placeholder="Ramesh Kumar"
                />
              </div>
              {errors.name && <p className="text-xs text-accent-red mt-1">{errors.name}</p>}
            </div>

            {/* Email */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">
                {t("auth.email")}
              </label>
              <div className="relative">
                <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                <input
                  type="email"
                  value={formData.email}
                  onChange={(e) => handleChange("email", e.target.value)}
                  className={`w-full pl-10 pr-3 py-2.5 rounded-lg border text-sm focus:outline-none focus:ring-2 transition-colors ${
                    errors.email ? "border-accent-red focus:ring-red-100" : "border-gray-200 focus:ring-primary-100 focus:border-primary-400"
                  }`}
                  placeholder="you@example.com"
                />
              </div>
              {errors.email && <p className="text-xs text-accent-red mt-1">{errors.email}</p>}
            </div>

            {/* Password */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">
                {t("auth.password")}
              </label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                <input
                  type={showPassword ? "text" : "password"}
                  value={formData.password}
                  onChange={(e) => handleChange("password", e.target.value)}
                  className={`w-full pl-10 pr-10 py-2.5 rounded-lg border text-sm focus:outline-none focus:ring-2 transition-colors ${
                    errors.password ? "border-accent-red focus:ring-red-100" : "border-gray-200 focus:ring-primary-100 focus:border-primary-400"
                  }`}
                  placeholder="••••••••"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600"
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
              {errors.password && <p className="text-xs text-accent-red mt-1">{errors.password}</p>}
            </div>

            {/* Confirm Password */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">
                {t("auth.confirmPassword")}
              </label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                <input
                  type={showPassword ? "text" : "password"}
                  value={formData.confirmPassword}
                  onChange={(e) => handleChange("confirmPassword", e.target.value)}
                  className={`w-full pl-10 pr-3 py-2.5 rounded-lg border text-sm focus:outline-none focus:ring-2 transition-colors ${
                    errors.confirmPassword ? "border-accent-red focus:ring-red-100" : "border-gray-200 focus:ring-primary-100 focus:border-primary-400"
                  }`}
                  placeholder="••••••••"
                />
              </div>
              {errors.confirmPassword && <p className="text-xs text-accent-red mt-1">{errors.confirmPassword}</p>}
            </div>

            {/* Location + State */}
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1.5">
                  {t("auth.location")}
                </label>
                <div className="relative">
                  <MapPin className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                  <input
                    type="text"
                    value={formData.location}
                    onChange={(e) => handleChange("location", e.target.value)}
                    className={`w-full pl-10 pr-3 py-2.5 rounded-lg border text-sm focus:outline-none focus:ring-2 transition-colors ${
                      errors.location ? "border-accent-red focus:ring-red-100" : "border-gray-200 focus:ring-primary-100 focus:border-primary-400"
                    }`}
                    placeholder="Pune"
                  />
                </div>
                {errors.location && <p className="text-xs text-accent-red mt-1">{errors.location}</p>}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1.5">
                  {t("auth.state")}
                </label>
                <select
                  value={formData.state}
                  onChange={(e) => handleChange("state", e.target.value)}
                  className={`w-full px-3 py-2.5 rounded-lg border text-sm focus:outline-none focus:ring-2 transition-colors ${
                    errors.state ? "border-accent-red focus:ring-red-100" : "border-gray-200 focus:ring-primary-100 focus:border-primary-400"
                  }`}
                >
                  <option value="">--</option>
                  {INDIAN_STATES.map((s) => (
                    <option key={s} value={s}>{s}</option>
                  ))}
                </select>
                {errors.state && <p className="text-xs text-accent-red mt-1">{errors.state}</p>}
              </div>
            </div>

            {/* Role + Language */}
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1.5">
                  {t("auth.role")}
                </label>
                <select
                  value={formData.role}
                  onChange={(e) => handleChange("role", e.target.value)}
                  className="w-full px-3 py-2.5 rounded-lg border border-gray-200 text-sm focus:outline-none focus:ring-2 focus:ring-primary-100 focus:border-primary-400"
                >
                  <option value="farmer">{t("auth.farmer")}</option>
                  <option value="admin">{t("auth.admin")}</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1.5">
                  {t("nav.dashboard") === "Dashboard" ? "Language" : t("common.appName")}
                </label>
                <select
                  value={formData.language}
                  onChange={(e) => handleChange("language", e.target.value)}
                  className="w-full px-3 py-2.5 rounded-lg border border-gray-200 text-sm focus:outline-none focus:ring-2 focus:ring-primary-100 focus:border-primary-400"
                >
                  {LANGUAGE_OPTIONS.map((opt) => (
                    <option key={opt.code} value={opt.code}>{opt.native}</option>
                  ))}
                </select>
              </div>
            </div>

            {/* Submit */}
            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full py-3 bg-primary-600 text-white font-semibold rounded-lg hover:bg-primary-700 disabled:opacity-60 transition-colors flex items-center justify-center gap-2 mt-2"
            >
              {isSubmitting ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  {t("common.loading")}
                </>
              ) : (
                t("auth.createAccount")
              )}
            </button>
          </form>

          <p className="text-center text-sm text-gray-500 mt-6">
            {t("auth.haveAccount")}{" "}
            <Link to="/login" className="text-primary-600 font-semibold hover:underline">
              {t("auth.loginButton")}
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}

export default Register;