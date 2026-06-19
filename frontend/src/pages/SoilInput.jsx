// 
// CropSense  Soil Input Page
// Farmer enters NPK + pH + location, submits soil test
// 

import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import toast from "react-hot-toast";
import { FlaskConical, CloudSun, ArrowRight } from "lucide-react";

import Navbar from "../components/Navbar.jsx";
import SoilForm from "../components/SoilForm.jsx";
import WeatherCard from "../components/WeatherCard.jsx";
import api from "../services/api.js";

function SoilInput() {
  const { t } = useTranslation();
  const navigate = useNavigate();

  const [weatherPreview, setWeatherPreview] = useState(null);
  const [isFetchingWeather, setFetchingWeather] = useState(false);
  const [isSubmitting, setSubmitting] = useState(false);

  //  Preview Weather Before Submit 
  // Lets farmer see weather for their location before committing
  // to a full soil test submission (avoids surprises/typos)
  const handlePreviewWeather = async (location) => {
    if (!location || location.trim().length < 2) return;

    setFetchingWeather(true);
    try {
      const res = await api.get("/api/weather/current", {
        params: { location: location.trim() },
      });
      setWeatherPreview(res.data);
    } catch (error) {
      // Silent  actual error feedback happens at submit time
      setWeatherPreview(null);
    } finally {
      setFetchingWeather(false);
    }
  };

  //  Submit Soil Test 
  const handleSubmit = async (soilData) => {
    setSubmitting(true);
    try {
      const res = await api.post("/api/soil/input", soilData);
      const testId = res.data.test_id;

      toast.success(t("soilInput.weatherFetched"));

      //  Trigger Crop Prediction Immediately 
      await api.post(`/api/predict/crop/${testId}`);

      navigate(`/crop-result/${testId}`);

    } catch (error) {
      // Error toast already shown by api.js interceptor for most cases
      console.error(" Soil submission error:", error);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <div className="max-w-2xl mx-auto px-4 sm:px-6 py-8">

        {/*  Header  */}
        <div className="flex items-center gap-3 mb-2">
          <div className="w-10 h-10 bg-primary-100 rounded-xl flex items-center justify-center">
            <FlaskConical className="w-5 h-5 text-primary-600" />
          </div>
          <h1 className="font-heading text-xl font-bold text-gray-800">
            {t("soilInput.title")}
          </h1>
        </div>
        <p className="text-sm text-gray-500 mb-6 ml-[52px]">
          {t("soilInput.subtitle")}
        </p>

        {/*  Form Card  */}
        <div className="bg-white rounded-2xl shadow-card p-6 sm:p-8">
          <SoilForm
            onSubmit={handleSubmit}
            isSubmitting={isSubmitting}
            onLocationBlur={handlePreviewWeather}
          />
        </div>

        {/*  Weather Preview (shown after location entered)  */}
        {(weatherPreview || isFetchingWeather) && (
          <div className="mt-5">
            <div className="flex items-center gap-2 mb-3">
              <CloudSun className="w-4 h-4 text-primary-600" />
              <h3 className="text-sm font-semibold text-gray-700">
                {t("soilInput.currentWeather")}
              </h3>
            </div>
            <WeatherCard weather={weatherPreview} isLoading={isFetchingWeather} />
          </div>
        )}

        {/*  Info Note  */}
        <div className="flex items-start gap-2 mt-6 px-1">
          <ArrowRight className="w-3.5 h-3.5 text-gray-400 mt-0.5 flex-shrink-0" />
          <p className="text-xs text-gray-400 leading-relaxed">
            {t("soilInput.weatherFetched")}  {t("landing.step2Desc")}
          </p>
        </div>
      </div>
    </div>
  );
}

export default SoilInput;