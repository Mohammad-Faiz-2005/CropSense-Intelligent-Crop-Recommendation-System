// 
// CropSense  Soil Form Component
// Reusable NPK + pH + location input form with validation
// 

import { useState } from "react";
import { useTranslation } from "react-i18next";
import { Loader2, MapPin } from "lucide-react";

const VALIDATION_RANGES = {
  nitrogen   : { min: 0, max: 140 },
  phosphorus : { min: 0, max: 145 },
  potassium  : { min: 0, max: 205 },
  pH         : { min: 0, max: 14  },
};

function SoilForm({ onSubmit, isSubmitting = false, onLocationBlur }) {
  const { t } = useTranslation();

  const [formData, setFormData] = useState({
    nitrogen   : "",
    phosphorus : "",
    potassium  : "",
    pH         : "",
    location   : "",
  });

  const [errors, setErrors] = useState({});

  //  Handle Input Change 
  const handleChange = (field, value) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
    if (errors[field]) {
      setErrors((prev) => ({ ...prev, [field]: null }));
    }
  };

  //  Validate Form 
  const validate = () => {
    const newErrors = {};

    Object.entries(VALIDATION_RANGES).forEach(([field, { min, max }]) => {
      const value = parseFloat(formData[field]);

      if (formData[field] === "") {
        newErrors[field] = t("common.fieldRequired", "This field is required");
      } else if (isNaN(value) || value < min || value > max) {
        newErrors[field] = t(
          `soilInput.validation${field.charAt(0).toUpperCase() + field.slice(1)}`,
          `Must be between ${min}-${max}`
        );
      }
    });

    if (!formData.location.trim()) {
      newErrors.location = t("common.fieldRequired", "Location is required");
    } else if (formData.location.trim().length < 2) {
      newErrors.location = t("soilInput.locationTooShort", "Enter a valid location");
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  //  Handle Submit 
  const handleSubmit = (e) => {
    e.preventDefault();

    if (!validate()) return;

    onSubmit({
      nitrogen   : parseFloat(formData.nitrogen),
      phosphorus : parseFloat(formData.phosphorus),
      potassium  : parseFloat(formData.potassium),
      pH         : parseFloat(formData.pH),
      location   : formData.location.trim(),
    });
  };

  const fields = [
    { key: "nitrogen",   label: t("soilInput.nitrogen"),   unit: t("soilInput.mgPerKg"), step: "0.1" },
    { key: "phosphorus", label: t("soilInput.phosphorus"), unit: t("soilInput.mgPerKg"), step: "0.1" },
    { key: "potassium",  label: t("soilInput.potassium"),  unit: t("soilInput.mgPerKg"), step: "0.1" },
    { key: "pH",         label: t("soilInput.ph"),         unit: "",                      step: "0.1" },
  ];

  return (
    <form onSubmit={handleSubmit} className="space-y-5">

      {/*  NPK + pH Grid  */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        {fields.map(({ key, label, unit, step }) => (
          <div key={key}>
            <label className="block text-sm font-medium text-gray-700 mb-1.5">
              {label}
            </label>
            <div className="relative">
              <input
                type="number"
                step={step}
                value={formData[key]}
                onChange={(e) => handleChange(key, e.target.value)}
                className={`w-full px-3 py-2.5 rounded-lg border text-sm focus:outline-none focus:ring-2 transition-colors ${
                  errors[key]
                    ? "border-accent-red focus:ring-red-100"
                    : "border-gray-200 focus:ring-primary-100 focus:border-primary-400"
                }`}
                placeholder="0"
              />
              {unit && (
                <span className="absolute right-3 top-1/2 -translate-y-1/2 text-xs text-gray-400">
                  {unit}
                </span>
              )}
            </div>
            {errors[key] && (
              <p className="text-xs text-accent-red mt-1">{errors[key]}</p>
            )}
          </div>
        ))}
      </div>

      {/*  Location Input  */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1.5">
          {t("soilInput.location")}
        </label>
        <div className="relative">
          <MapPin className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            type="text"
            value={formData.location}
            onChange={(e) => handleChange("location", e.target.value)}
            onBlur={(e) => onLocationBlur?.(e.target.value)}
            placeholder={t("soilInput.locationPlaceholder")}
            className={`w-full pl-10 pr-3 py-2.5 rounded-lg border text-sm focus:outline-none focus:ring-2 transition-colors ${
            errors.location
            ? "border-accent-red focus:ring-red-100"
            : "border-gray-200 focus:ring-primary-100 focus:border-primary-400"
        }`}
        />
        </div>
        {errors.location && (
          <p className="text-xs text-accent-red mt-1">{errors.location}</p>
        )}
      </div>

      {/*  Submit Button  */}
      <button
        type="submit"
        disabled={isSubmitting}
        className="w-full py-3 bg-primary-600 text-white font-semibold rounded-lg hover:bg-primary-700 disabled:opacity-60 disabled:cursor-not-allowed transition-colors flex items-center justify-center gap-2"
      >
        {isSubmitting ? (
          <>
            <Loader2 className="w-4 h-4 animate-spin" />
            {t("common.loading")}
          </>
        ) : (
          t("soilInput.submitButton")
        )}
      </button>
    </form>
  );
}

export default SoilForm;