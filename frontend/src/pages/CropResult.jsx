// 
// CropSense  Crop Result Page
// Shows top 5 AI-predicted crops with confidence & details
// 

import { useState, useEffect } from "react";
import { useParams, useNavigate, Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { Bar } from "react-chartjs-2";
import {
  Chart as ChartJS, CategoryScale, LinearScale,
  BarElement, Tooltip
} from "chart.js";
import {
  Sprout, Droplet, Calendar, IndianRupee,
  Loader2, ChevronRight, Cpu
} from "lucide-react";

import Navbar from "../components/Navbar.jsx";
import { useLanguage } from "../context/LanguageContext.jsx";
import { getCropDisplayName } from "../utils/cropTranslation.js";
import api from "../services/api.js";

ChartJS.register(CategoryScale, LinearScale, BarElement, Tooltip);

function CropResult() {
  const { t }       = useTranslation();
  const { testId }  = useParams();
  const navigate    = useNavigate();
  const { language } = useLanguage();

  const [data, setData]         = useState(null);
  const [selectedCrop, setSelectedCrop] = useState(null);
  const [isLoading, setLoading] = useState(true);
  const [error, setError]       = useState(null);

  //  Fetch Prediction Results 
  useEffect(() => {
    const fetchPrediction = async () => {
      try {
        const res = await api.post(`/api/predict/crop/${testId}`);
        setData(res.data);
      } catch (err) {
        setError(err.response?.data?.detail || "Failed to load crop prediction");
      } finally {
        setLoading(false);
      }
    };

    fetchPrediction();
  }, [testId]);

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

  if (error || !data) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="max-w-2xl mx-auto px-6 py-16 text-center">
          <p className="text-sm text-accent-red mb-4">{error}</p>
          <Link to="/soil-input" className="text-primary-600 font-semibold hover:underline">
            {t("common.tryAgain")}
          </Link>
        </div>
      </div>
    );
  }

  const crops = data.top_crops || [];

  //  Chart Data 
  const chartData = {
    labels: crops.map((c) => getCropDisplayName(c.crop, language)),
    datasets: [{
      data: crops.map((c) => c.confidence),
      backgroundColor: crops.map((_, i) =>
        i === 0 ? "#1a5c38" : "#4caf7d"
      ),
      borderRadius: 6,
    }],
  };

  const chartOptions = {
    responsive: true,
    plugins: { legend: { display: false } },
    scales: {
      y: { min: 0, max: 100, grid: { color: "#f0f0f0" }, ticks: { callback: (v) => `${v}%` } },
      x: { grid: { display: false } },
    },
  };

  const handleSelectCrop = (crop) => {
    setSelectedCrop(crop);
    navigate(`/fertilizer/${testId}`, { state: { crop: crop.crop } });
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <div className="max-w-3xl mx-auto px-4 sm:px-6 py-8">

        {/*  Header  */}
        <div className="flex items-center gap-3 mb-1">
          <div className="w-10 h-10 bg-primary-100 rounded-xl flex items-center justify-center">
            <Sprout className="w-5 h-5 text-primary-600" />
          </div>
          <h1 className="font-heading text-xl font-bold text-gray-800">
            {t("cropResult.title")}
          </h1>
        </div>
        <p className="text-sm text-gray-500 mb-6 ml-[52px]">
          {t("cropResult.subtitle")}
        </p>

        {/*  Chart  */}
        <div className="bg-white rounded-2xl shadow-card p-6 mb-6">
          <Bar data={chartData} options={chartOptions} height={200} />
          <div className="flex items-center justify-center gap-1.5 mt-4 text-xs text-gray-400">
            <Cpu className="w-3.5 h-3.5" />
            {t("cropResult.modelUsed")}: {data.model_used}
          </div>
        </div>

        {/*  Crop Cards  */}
        <div className="space-y-3">
          {crops.map((crop, i) => (
            <div
              key={i}
              className={`bg-white rounded-xl p-5 border-2 transition-all ${
                i === 0 ? "border-primary-300 shadow-cardHover" : "border-gray-100 shadow-card"
              }`}
            >
              <div className="flex items-start justify-between mb-3">
                <div className="flex items-center gap-2">
                  {i === 0 && <span className="text-base"></span>}
                  <h3 className="font-heading font-bold text-gray-800">
                    {getCropDisplayName(crop.crop, language)}
                  </h3>
                </div>
                <span className={`text-sm font-bold px-2.5 py-1 rounded-full ${
                  i === 0 ? "bg-primary-100 text-primary-700" : "bg-gray-100 text-gray-600"
                }`}>
                  {crop.confidence}%
                </span>
              </div>

              <div className="grid grid-cols-3 gap-3 mb-4">
                <InfoChip icon={Calendar} label={t("cropResult.season")} value={crop.season} />
                <InfoChip icon={Droplet}  label={t("cropResult.waterNeed")} value={crop.water_need} />
                <InfoChip icon={IndianRupee} label={t("cropResult.estProfit")} value={crop.profit} small />
              </div>

              <button
                onClick={() => handleSelectCrop(crop)}
                className="w-full flex items-center justify-center gap-1.5 py-2.5 bg-primary-600 text-white text-sm font-semibold rounded-lg hover:bg-primary-700 transition-colors"
              >
                {t("cropResult.selectCrop")}
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

//  Info Chip Sub-component 
function InfoChip({ icon: Icon, label, value, small = false }) {
  return (
    <div className="bg-gray-50 rounded-lg p-2.5 text-center">
      <Icon className="w-3.5 h-3.5 text-gray-400 mx-auto mb-1" />
      <p className={`font-semibold text-gray-700 ${small ? "text-[11px]" : "text-xs"} leading-tight`}>
        {value}
      </p>
      <p className="text-[10px] text-gray-400 mt-0.5">{label}</p>
    </div>
  );
}

export default CropResult;