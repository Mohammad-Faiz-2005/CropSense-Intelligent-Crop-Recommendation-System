// 
// CropSense  Model Comparison Page
// Shows performance of all 7 ML models for crop & fertilizer prediction
// 

import { useState, useEffect } from "react";
import { useTranslation } from "react-i18next";
import { Bar } from "react-chartjs-2";
import {
  Chart as ChartJS, CategoryScale, LinearScale,
  BarElement, Tooltip, Legend
} from "chart.js";
import { Cpu, Loader2, Trophy, Lightbulb } from "lucide-react";

import Navbar from "../components/Navbar.jsx";
import api from "../services/api.js";

ChartJS.register(CategoryScale, LinearScale, BarElement, Tooltip, Legend);

const RANK_BADGES = { 0: "🥇", 1: "🥈", 2: "🥉" };

function ModelComparison() {
  const { t } = useTranslation();

  const [activeDataset, setActiveDataset] = useState("crop");
  const [cropData, setCropData]           = useState(null);
  const [fertilizerData, setFertilizerData] = useState(null);
  const [isLoading, setLoading]           = useState(true);
  const [error, setError]                 = useState(null);

  //  Fetch Both Datasets Once on Mount 
  useEffect(() => {
    const fetchComparisons = async () => {
      try {
        const [cropRes, fertRes] = await Promise.allSettled([
          api.get("/api/admin/models/comparison", { params: { dataset_type: "crop" } }),
          api.get("/api/admin/models/comparison", { params: { dataset_type: "fertilizer" } }),
        ]);

        if (cropRes.status === "fulfilled") setCropData(cropRes.value.data);
        if (fertRes.status === "fulfilled") setFertilizerData(fertRes.value.data);

        if (cropRes.status === "rejected" && fertRes.status === "rejected") {
          setError("No model results found  run training scripts first");
        }
      } catch (err) {
        setError("Failed to load model comparison");
      } finally {
        setLoading(false);
      }
    };

    fetchComparisons();
  }, []);

  const activeData = activeDataset === "crop" ? cropData : fertilizerData;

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

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <div className="max-w-4xl mx-auto px-4 sm:px-6 py-8">

        {/*  Header  */}
        <div className="flex items-center gap-3 mb-1">
          <div className="w-10 h-10 bg-primary-100 rounded-xl flex items-center justify-center">
            <Cpu className="w-5 h-5 text-primary-600" />
          </div>
          <h1 className="font-heading text-xl font-bold text-gray-800">
            {t("modelComparison.title")}
          </h1>
        </div>
        <p className="text-sm text-gray-500 mb-6 ml-[52px]">
          {t("modelComparison.subtitle")}
        </p>

        {error ? (
          <div className="bg-white rounded-2xl shadow-card p-12 text-center">
            <p className="text-sm text-gray-500">{error}</p>
          </div>
        ) : (
          <>
            {/*  Dataset Toggle  */}
            <div className="flex gap-2 mb-6">
              <button
                onClick={() => setActiveDataset("crop")}
                className={`px-4 py-2 rounded-lg text-sm font-semibold transition-colors ${
                  activeDataset === "crop"
                    ? "bg-primary-600 text-white"
                    : "bg-white text-gray-500 border border-gray-200"
                }`}
              >
                {t("modelComparison.cropModels")}
              </button>
              <button
                onClick={() => setActiveDataset("fertilizer")}
                className={`px-4 py-2 rounded-lg text-sm font-semibold transition-colors ${
                  activeDataset === "fertilizer"
                    ? "bg-primary-600 text-white"
                    : "bg-white text-gray-500 border border-gray-200"
                }`}
              >
                {t("modelComparison.fertilizerModels")}
              </button>
            </div>

            {!activeData || !activeData.models?.length ? (
              <div className="bg-white rounded-2xl shadow-card p-12 text-center">
                <p className="text-sm text-gray-500">{t("common.noData")}</p>
              </div>
            ) : (
              <>
                {/*  Best Model Banner  */}
                <div className="bg-primary-600 rounded-2xl p-6 mb-6 flex items-center gap-4">
                  <Trophy className="w-8 h-8 text-amber-300 flex-shrink-0" />
                  <div>
                    <p className="text-xs text-primary-100 mb-0.5">{t("modelComparison.bestModel")}</p>
                    <p className="text-lg font-heading font-bold text-white">
                      {activeData.best_model}  {activeData.best_accuracy}%
                    </p>
                  </div>
                </div>

                {/*  Comparison Chart  */}
                <div className="bg-white rounded-2xl shadow-card p-6 mb-6">
                  <Bar
                    data={{
                      labels: activeData.chart_data?.labels || [],
                      datasets: [{
                        label: t("modelComparison.accuracy"),
                        data: activeData.chart_data?.accuracy || [],
                        backgroundColor: activeData.chart_data?.colors || "#4caf7d",
                        borderRadius: 6,
                      }],
                    }}
                    options={{
                      responsive: true,
                      plugins: { legend: { display: false } },
                      scales: {
                        y: { min: 0, max: 100, grid: { color: "#f0f0f0" }, ticks: { callback: (v) => `${v}%` } },
                        x: { grid: { display: false } },
                      },
                    }}
                    height={220}
                  />
                </div>

                {/*  Rankings Table  */}
                <div className="bg-white rounded-2xl shadow-card overflow-hidden mb-6">
                  <table className="w-full text-sm">
                    <thead className="bg-gray-50 border-b border-gray-100">
                      <tr>
                        <th className="text-left px-4 py-3 text-xs font-semibold text-gray-500">#</th>
                        <th className="text-left px-4 py-3 text-xs font-semibold text-gray-500">Model</th>
                        <th className="text-right px-4 py-3 text-xs font-semibold text-gray-500">{t("modelComparison.accuracy")}</th>
                        <th className="text-right px-4 py-3 text-xs font-semibold text-gray-500">{t("modelComparison.f1Score")}</th>
                        <th className="text-right px-4 py-3 text-xs font-semibold text-gray-500">{t("modelComparison.trainTime")}</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-50">
                      {activeData.models.map((model, i) => (
                        <tr key={model.model_name} className={i === 0 ? "bg-primary-50" : ""}>
                          <td className="px-4 py-3 text-gray-500">{RANK_BADGES[i] || `#${i + 1}`}</td>
                          <td className="px-4 py-3 font-medium text-gray-700">{model.model_name}</td>
                          <td className="px-4 py-3 text-right font-bold text-gray-800">{model.accuracy}%</td>
                          <td className="px-4 py-3 text-right text-gray-500">{model.f1_score}%</td>
                          <td className="px-4 py-3 text-right text-gray-400">{model.train_time}s</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                {/*  Insights  */}
                {activeData.insights?.length > 0 && (
                  <div className="bg-white rounded-2xl shadow-card p-6">
                    <div className="flex items-center gap-2 mb-4">
                      <Lightbulb className="w-4 h-4 text-amber-500" />
                      <h3 className="font-semibold text-gray-800 text-sm">
                        {t("modelComparison.insights")}
                      </h3>
                    </div>
                    <ul className="space-y-2.5">
                      {activeData.insights.map((insight, i) => (
                        <li key={i} className="text-xs text-gray-600 leading-relaxed flex items-start gap-2">
                          <span className="text-primary-500 mt-0.5">•</span>
                          {insight}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </>
            )}
          </>
        )}
      </div>
    </div>
  );
}

export default ModelComparison;