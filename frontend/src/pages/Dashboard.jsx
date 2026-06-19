
// CropSense  Farmer Dashboard
// Landing page after login: stats, latest scan, alerts, trend

import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { Line } from "react-chartjs-2";
import {
  Chart as ChartJS, CategoryScale, LinearScale,
  PointElement, LineElement, Tooltip, Filler
} from "chart.js";
import {
  Sprout,
  Plus,
  TrendingUp,
  MapPin,
  Loader2
} from "lucide-react";

import Navbar from "../components/Navbar.jsx";
import AlertBanner from "../components/AlertBanner.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { useLanguage } from "../context/LanguageContext.jsx";
import { getCropDisplayName } from "../utils/cropTranslation.js";
import api from "../services/api.js";
import { getAlertSummary } from "../services/alerts.js";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Filler);

function Dashboard() {
  const { t }        = useTranslation();
  const { user }      = useAuth();
  const { language }  = useLanguage();

  const [stats, setStats]           = useState(null);
  const [alertSummary, setAlertSummary] = useState(null);
  const [trend, setTrend]           = useState(null);
  const [isLoading, setLoading]     = useState(true);

  // Fetch Dashboard Data
  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        const [statsRes, alertRes, trendRes] = await Promise.allSettled([
          api.get("/api/soil/stats/summary"),
          getAlertSummary(),
          api.get("/api/soil/trend/health?limit=10"),
        ]);

        if (statsRes.status === "fulfilled") setStats(statsRes.value.data);
        if (alertRes.status === "fulfilled") setAlertSummary(alertRes.value);
        if (trendRes.status === "fulfilled") setTrend(trendRes.value.data.trend);

      } catch (error) {
        console.error(" Dashboard fetch error:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="flex items-center justify-center h-[60vh]">
          <Loader2 className="w-8 h-8 text-primary-600 animate-spin" />
        </div>
      </div>
    );
  }

  const hasScans = stats?.total_scans > 0;

  //  Chart Config
  const chartData = trend && {
    labels: trend.labels,
    datasets: [{
      label: t("dashboard.soilHealthTrend"),
      data: trend.scores,
      borderColor: "#1a5c38",
      backgroundColor: "rgba(76, 175, 125, 0.1)",
      fill: true,
      tension: 0.4,
      pointRadius: 4,
      pointBackgroundColor: "#1a5c38",
    }],
  };

  const chartOptions = {
    responsive: true,
    plugins: { legend: { display: false } },
    scales: {
      y: { min: 0, max: 100, grid: { color: "#f0f0f0" } },
      x: { grid: { display: false } },
    },
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <div className="max-w-6xl mx-auto px-4 sm:px-6 py-8">

        {/*  Welcome Header  */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between mb-8 gap-4">
          <div>
            <h1 className="font-heading text-2xl font-bold text-gray-800">
              {t("dashboard.welcome")}, {user?.name?.split(" ")[0]} 
            </h1>
            <p className="text-sm text-gray-500 flex items-center gap-1 mt-1">
              <MapPin className="w-3.5 h-3.5" />
              {user?.location}, {user?.state}
            </p>
          </div>
          <Link
            to="/soil-input"
            className="inline-flex items-center justify-center gap-2 px-5 py-2.5 bg-primary-600 text-white text-sm font-semibold rounded-lg hover:bg-primary-700 transition-colors shadow-card"
          >
            <Plus className="w-4 h-4" />
            {t("dashboard.newScan")}
          </Link>
        </div>

        {/* Alert Banner (if any high/medium unread)  */}
        {alertSummary?.latest_alert && (
          <AlertBanner alert={alertSummary.latest_alert} />
        )}

        {!hasScans ? (
          /* Empty State  */
          <div className="bg-white rounded-2xl shadow-card p-12 text-center">
            <div className="w-16 h-16 mx-auto mb-5 bg-primary-50 rounded-full flex items-center justify-center">
              <Sprout className="w-8 h-8 text-primary-600" />
            </div>
            <h2 className="font-heading text-lg font-bold text-gray-800 mb-2">
              {t("dashboard.noScansYet")}
            </h2>
            <Link
              to="/soil-input"
              className="inline-flex items-center gap-2 px-6 py-3 bg-primary-600 text-white font-semibold rounded-lg hover:bg-primary-700 transition-colors mt-4"
            >
              <Plus className="w-4 h-4" />
              {t("dashboard.startFirstScan")}
            </Link>
          </div>
        ) : (
          <>
            {/*  Stats Grid */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-8">
              <StatCard label={t("dashboard.totalScans")} value={stats.total_scans} />
              <StatCard label={t("dashboard.avgSoilHealth")} value={`${stats.avg_soil_health}/100`} highlight />
              <StatCard label={t("soilInput.nitrogen")} value={`${stats.avg_nitrogen} mg/kg`} />
              <StatCard label={t("soilInput.potassium")} value={`${stats.avg_potassium} mg/kg`} />
            </div>

            <div className="grid lg:grid-cols-3 gap-6">

              {/* Soil Health Trend Chart  */}
              <div className="lg:col-span-2 bg-white rounded-2xl shadow-card p-6">
                <div className="flex items-center gap-2 mb-5">
                  <TrendingUp className="w-4 h-4 text-primary-600" />
                  <h3 className="font-semibold text-gray-800 text-sm">
                    {t("dashboard.soilHealthTrend")}
                  </h3>
                </div>
                {chartData ? (
                  <Line data={chartData} options={chartOptions} height={220} />
                ) : (
                  <p className="text-sm text-gray-400 text-center py-12">{t("common.noData")}</p>
                )}
              </div>

              {/* Latest Scan Card */}
              <div className="bg-white rounded-2xl shadow-card p-6">
                <h3 className="font-semibold text-gray-800 text-sm mb-5">
                  {t("dashboard.latestScan")}
                </h3>
                {stats.latest_test ? (
                  <div className="space-y-3">
                    <div className="flex items-center gap-2 text-sm text-gray-600">
                      <MapPin className="w-3.5 h-3.5" />
                      {stats.latest_test.location}
                    </div>
                    <div className="bg-primary-50 rounded-lg p-4 text-center">
                      <p className="text-2xl font-bold text-primary-700">
                        {stats.latest_test.soil_health}
                      </p>
                      <p className="text-xs text-primary-600">{t("history.soilHealth")} / 100</p>
                    </div>
                    <Link
                      to={`/crop-result/${stats.latest_test.test_id}`}
                      className="block text-center text-sm font-semibold text-primary-600 hover:underline pt-2"
                    >
                      {t("cropResult.title")} →
                    </Link>
                  </div>
                ) : (
                  <p className="text-sm text-gray-400">{t("common.noData")}</p>
                )}
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
}

//  Stat Card Sub-component
function StatCard({ label, value, highlight = false }) {
  return (
    <div className={`rounded-xl p-4 ${highlight ? "bg-primary-600" : "bg-white shadow-card"}`}>
      <p className={`text-2xl font-bold ${highlight ? "text-white" : "text-gray-800"}`}>
        {value}
      </p>
      <p className={`text-xs mt-1 ${highlight ? "text-primary-100" : "text-gray-500"}`}>
        {label}
      </p>
    </div>
  );
}

export default Dashboard;