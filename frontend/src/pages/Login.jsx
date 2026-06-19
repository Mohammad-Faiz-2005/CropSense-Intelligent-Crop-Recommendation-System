// 
// CropSense  Login Page
// Email/password login with redirect-after-login support
// 

import { useState } from "react";
import { Link, useNavigate, useLocation } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { Sprout, Mail, Lock, Eye, EyeOff, Loader2 } from "lucide-react";

import { useAuth } from "../context/AuthContext.jsx";

function Login() {
  const { t }      = useTranslation();
  const { login }  = useAuth();
  const navigate   = useNavigate();
  const location   = useLocation();

  const [formData, setFormData]     = useState({ email: "", password: "" });
  const [showPassword, setShowPassword] = useState(false);
  const [errors, setErrors]         = useState({});
  const [isSubmitting, setSubmitting] = useState(false);

  const redirectTo = location.state?.from || null;

  //  Handle Input Change 
  const handleChange = (field, value) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
    if (errors[field]) setErrors((prev) => ({ ...prev, [field]: null }));
  };

  //  Validate 
  const validate = () => {
    const newErrors = {};
    if (!formData.email.trim()) {
      newErrors.email = t("common.fieldRequired", "Email is required");
    } else if (!/^\S+@\S+\.\S+$/.test(formData.email)) {
      newErrors.email = t("auth.invalidEmail", "Enter a valid email address");
    }
    if (!formData.password) {
      newErrors.password = t("common.fieldRequired", "Password is required");
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  //  Handle Submit 
  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) return;

    setSubmitting(true);
    const result = await login(formData.email.trim().toLowerCase(), formData.password);
    setSubmitting(false);

    if (result.success) {
      if (redirectTo) {
        navigate(redirectTo);
      } else {
        navigate(result.user.role === "admin" ? "/admin" : "/dashboard");
      }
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
            {t("auth.loginTitle")}
          </h1>
          <p className="text-sm text-gray-500 mb-7">
            {t("auth.loginSubtitle")}
          </p>

          <form onSubmit={handleSubmit} className="space-y-4">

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
                    errors.email
                      ? "border-accent-red focus:ring-red-100"
                      : "border-gray-200 focus:ring-primary-100 focus:border-primary-400"
                  }`}
                  placeholder="you@example.com"
                  autoComplete="email"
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
                    errors.password
                      ? "border-accent-red focus:ring-red-100"
                      : "border-gray-200 focus:ring-primary-100 focus:border-primary-400"
                  }`}
                  placeholder="••••••••"
                  autoComplete="current-password"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600"
                  aria-label={showPassword ? "Hide password" : "Show password"}
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
              {errors.password && <p className="text-xs text-accent-red mt-1">{errors.password}</p>}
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
                t("auth.loginButton")
              )}
            </button>
          </form>

          <p className="text-center text-sm text-gray-500 mt-6">
            {t("auth.noAccount")}{" "}
            <Link to="/register" className="text-primary-600 font-semibold hover:underline">
              {t("auth.createAccount")}
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}

export default Login;