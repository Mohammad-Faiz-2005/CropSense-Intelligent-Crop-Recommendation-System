// 
// CropSense  Yield Prediction Page
// Shows min/avg/max yield estimate & profit for selected crop
// 

import { useState, useEffect } from "react";
import { useParams, useLocation, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import toast from "react-hot-toast";
import {
  BarChart3, Loader2, FileText,
  TrendingDown, TrendingUp, Minus
} from "lucide-react";

import Navbar from "../components/Navbar.jsx";
import { useLanguage } from "../context/LanguageContext.jsx";
import { getCropDisplayName } from "../utils/cropTranslation.js";
import api from "../services/api.js";

function YieldPredict() {
  const { t }       = useTranslation();
  const { testId }  = useParams();
  const location      = useLocation();
  const navigate       = useNavigate();
  const { language }  = useLanguage();

  //  Get crop & land size passed from Fertilizer.jsx 
  const cropFromState  = location.state?.crop || null;
  const landAcres        = location.state?.landAcres || 1;

  const [yieldData, setYieldData] = useState(null);
  const [isLoading, setLoading]   = useState(true);
  const [error, setError]         = useState(null);

  //  Redirect if accessed directly without crop context 
  useEffect(() => {
    if (!cropFromState) {
      toast.error(t("common.noData"));
      navigate(`/crop-result/${testId}`, { replace: true });
      return;
    }

    const fetchYield = async () => {
      try {
        const res = await api.post(`/api/predict/yield/${testId}`, {
          crop_name  : cropFromState,
          land_acres : landAcres,
        });
        setYieldData(res.data);
      } catch (err) {
        setError(err.response?.data?.detail || "Failed to fetch yield estimate");
      } finally {
        setLoading(false);
      }
    };

    fetchYield();
  }, [cropFromState, landAcres, testId, navigate, t]);

  if (!cropFromState) return null;

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <div className="max-w-2xl mx-auto px-4 sm:px-6 py-8">

        {/*  Header  */}
        <div className="flex items-center gap-3 mb-1">
          <div className="w-10 h-10 bg-primary-100 rounded-xl flex items-center justify-center">
            <BarChart3 className="w-5 h-5 text-primary-600" />
          </div>
          <h1 className="font-heading text-xl font-bold text-gray-800">
            {t("yield.title")}
          </h1>
        </div>
        <p className="text-sm text-gray-500 mb-6 ml-[52px]">
          {t("yield.subtitle")}  {getCropDisplayName(cropFromState, language)} ({landAcres} {t("fertilizer.acres")})
        </p>

        {isLoading ? (
          <div className="flex items-center justify-center py-16">
            <Loader2 className="w-8 h-8 text-primary-600 animate-spin" />
          </div>
        ) : error ? (
          <p className="text-sm text-accent-red text-center py-8">{error}</p>
        ) : yieldData ? (
          <>
            {/*  Yield Range Cards  */}
            <div className="grid grid-cols-3 gap-3 mb-6">
              <YieldCard
                icon={TrendingDown}
                label={t("yield.minYield")}
                value={yieldData.min_yield_qtl}
                color="text-amber-600"
                bg="bg-amber-50"
              />
              <YieldCard
                icon={Minus}
                label={t("yield.avgYield")}
                value={yieldData.avg_yield_qtl}
                color="text-primary-700"
                bg="bg-primary-50"
                highlight
              />
              <YieldCard
                icon={TrendingUp}
                label={t("yield.maxYield")}
                value={yieldData.max_yield_qtl}
                color="text-green-600"
                bg="bg-green-50"
              />
            </div>

            <p className="text-center text-xs text-gray-400 mb-6">
              {t("yield.quintalsPerAcre")} · {landAcres} acres total
            </p>

            {/*  Soil Health Context  */}
            <div className="bg-white rounded-2xl shadow-card p-6 mb-5">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm text-gray-500">{t("history.soilHealth")}</span>
                <span className="text-sm font-bold text-gray-800">{yieldData.soil_health}/100</span>
              </div>
              <div className="w-full h-2 bg-gray-100 rounded-full overflow-hidden">
                <div
                  className="h-full bg-primary-600 rounded-full transition-all"
                  style={{ width: `${yieldData.soil_health}%` }}
                />
              </div>
            </div>

            {/*  Profit Estimate  */}
            <div className="bg-primary-600 rounded-2xl p-6 text-center mb-6">
              <p className="text-xs text-primary-100 mb-1">{t("yield.profitEstimate")}</p>
              <p className="text-2xl font-heading font-bold text-white">
                {yieldData.profit_estimate}
              </p>
            </div>

            {/*  Generate Report Button  */}
            <button
              onClick={() => navigate(`/report/${testId}`)}
              className="w-full flex items-center justify-center gap-2 py-3 bg-white border-2 border-primary-600 text-primary-700 text-sm font-semibold rounded-lg hover:bg-primary-50 transition-colors"
            >
              <FileText className="w-4 h-4" />
              {t("yield.generateReport")}
            </button>
          </>
        ) : null}
      </div>
    </div>
  );
}

//  Yield Card Sub-component 
function YieldCard({ icon: Icon, label, value, color, bg, highlight = false }) {
  return (
    <div className={`rounded-xl p-4 text-center ${highlight ? "shadow-cardHover ring-2 ring-primary-200" : "shadow-card"} bg-white`}>
      <div className={`w-8 h-8 mx-auto mb-2 ${bg} rounded-lg flex items-center justify-center`}>
        <Icon className={`w-4 h-4 ${color}`} />
      </div>
      <p className="text-lg font-bold text-gray-800">{value}</p>
      <p className="text-[10px] text-gray-400 mt-0.5">{label}</p>
    </div>
  );
}

export default YieldPredict;