// 
// CropSense  Weather Card Component
// Displays current weather: temperature, humidity, rainfall
// 

import { useTranslation } from "react-i18next";
import { Thermometer, Droplets, CloudRain, Wind, Loader2 } from "lucide-react";

function WeatherCard({ weather, isLoading = false }) {
  const { t } = useTranslation();

  if (isLoading) {
    return (
      <div className="bg-white rounded-xl shadow-card p-6 flex items-center justify-center gap-2 text-gray-400">
        <Loader2 className="w-4 h-4 animate-spin" />
        <span className="text-sm">{t("common.loading")}</span>
      </div>
    );
  }

  if (!weather) return null;

  const metrics = [
    {
      icon  : Thermometer,
      label : t("soilInput.temperature"),
      value : `${weather.temperature}°C`,
      color : "text-orange-500",
      bg    : "bg-orange-50",
    },
    {
      icon  : Droplets,
      label : t("soilInput.humidity"),
      value : `${weather.humidity}%`,
      color : "text-blue-500",
      bg    : "bg-blue-50",
    },
    {
      icon  : CloudRain,
      label : t("soilInput.rainfall"),
      value : `${weather.rainfall} mm`,
      color : "text-cyan-600",
      bg    : "bg-cyan-50",
    },
    {
      icon  : Wind,
      label : "Wind",
      value : `${weather.wind_speed ?? 0} km/h`,
      color : "text-gray-500",
      bg    : "bg-gray-50",
    },
  ];

  return (
    <div className="bg-white rounded-xl shadow-card p-5">

      {/*  Location & Description  */}
      <div className="flex items-center justify-between mb-4 pb-4 border-b border-gray-100">
        <div>
          <p className="text-sm font-semibold text-gray-800">
            {weather.location}{weather.state ? `, ${weather.state}` : ""}
          </p>
          <p className="text-xs text-gray-500 mt-0.5">{weather.description}</p>
        </div>
        {weather.feels_like && (
          <div className="text-right">
            <p className="text-xs text-gray-400">Feels like</p>
            <p className="text-sm font-semibold text-gray-700">{weather.feels_like}°C</p>
          </div>
        )}
      </div>

      {/*  Metrics Grid  */}
      <div className="grid grid-cols-4 gap-2">
        {metrics.map((m, i) => (
          <div key={i} className="text-center">
            <div className={`w-9 h-9 mx-auto mb-1.5 ${m.bg} rounded-lg flex items-center justify-center`}>
              <m.icon className={`w-4 h-4 ${m.color}`} />
            </div>
            <p className="text-sm font-bold text-gray-800">{m.value}</p>
            <p className="text-[10px] text-gray-400 leading-tight">{m.label}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

export default WeatherCard;