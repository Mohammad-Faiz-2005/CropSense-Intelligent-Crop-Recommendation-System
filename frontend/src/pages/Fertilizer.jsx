// 
// CropSense  Fertilizer Guide Page
// Shows fertilizer type, quantity & cost for selected crop
// 

import { useState, useEffect } from "react";
import { useParams, useLocation, useNavigate, Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import toast from "react-hot-toast";
import {
  FlaskConical, Loader2, ChevronRight,
  Leaf, IndianRupee, Calendar
} from "lucide-react";

import Navbar from "../components/Navbar.jsx";
import { useLanguage } from "../context/LanguageContext.jsx";
import { getCropDisplayName } from "../utils/cropTranslation.js";
import api from "../services/api.js";

function Fertilizer() {
  const { t }        = useTranslation();
  const { testId }   = useParams();
  const location      = useLocation();
  const navigate       = useNavigate();
  const { language }  = useLanguage();

  //  Get crop name passed from CropResult.jsx 
  const cropFromState = location.state?.crop || null;

  const [landAcres, setLandAcres]   = useState(1);
  const [fertilizer, setFertilizer] = useState(null);
  const [isLoading, setLoading]     = useState(false);
  const [error, setError]           = useState(null);

  //  Redirect if no crop selected (e.g. direct URL access) 
  useEffect(() => {
    if (!cropFromState) {
      toast.error(t("common.noData"));
      navigate(`/crop-result/${testId}`, { replace: true });
    }
  }, [cropFromState, testId, navigate, t]);

  //  Fetch Fertilizer Prediction 
  const fetchFertilizer = async (acres) => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.post(`/api/predict/fertilizer/${testId}`, {
        crop_name  : cropFromState,
        land_acres : acres,
      });
      setFertilizer(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to fetch fertilizer guide");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (cropFromState) fetchFertilizer(landAcres);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [cropFromState]);

  //  Recalculate on Land Size Change (debounced) 
  const handleAcresChange = (value) => {
    const acres = Math.max(0.1, parseFloat(value) || 0.1);
    setLandAcres(acres);
  };

  const handleRecalculate = () => fetchFertilizer(landAcres);

  if (!cropFromState) return null; // redirect already triggered

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <div className="max-w-2xl mx-auto px-4 sm:px-6 py-8">

        {/*  Header  */}
        <div className="flex items-center gap-3 mb-1">
          <div className="w-10 h-10 bg-primary-100 rounded-xl flex items-center justify-center">
            <FlaskConical className="w-5 h-5 text-primary-600" />
          </div>
          <h1 className="font-heading text-xl font-bold text-gray-800">
            {t("fertilizer.title")}
          </h1>
        </div>
        <p className="text-sm text-gray-500 mb-6 ml-[52px]">
          {t("fertilizer.subtitle")}  {getCropDisplayName(cropFromState, language)}
        </p>

        {/*  Land Size Input  */}
        <div className="bg-white rounded-2xl shadow-card p-6 mb-5">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            {t("fertilizer.landSize")}
          </label>
          <div className="flex gap-3">
            <input
              type="number"
              min="0.1"
              step="0.1"
              value={landAcres}
              onChange={(e) => handleAcresChange(e.target.value)}
              className="flex-1 px-3 py-2.5 rounded-lg border border-gray-200 text-sm focus:outline-none focus:ring-2 focus:ring-primary-100 focus:border-primary-400"
            />
            <button
              onClick={handleRecalculate}
              disabled={isLoading}
              className="px-5 py-2.5 bg-primary-600 text-white text-sm font-semibold rounded-lg hover:bg-primary-700 disabled:opacity-60 transition-colors"
            >
              {isLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : t("common.submit")}
            </button>
          </div>
        </div>

        {/*  Loading / Error / Result  */}
        {isLoading && !fertilizer ? (
          <div className="flex items-center justify-center py-16">
            <Loader2 className="w-8 h-8 text-primary-600 animate-spin" />
          </div>
        ) : error ? (
          <p className="text-sm text-accent-red text-center py-8">{error}</p>
        ) : fertilizer ? (
          <>
            {/*  Fertilizer Type Badge  */}
            <div className="bg-primary-600 rounded-2xl p-6 text-center mb-5">
              <Leaf className="w-7 h-7 text-white mx-auto mb-2" />
              <p className="text-xs text-primary-100 mb-1">{t("fertilizer.fertilizerType")}</p>
              <p className="text-xl font-heading font-bold text-white">
                {fertilizer.fertilizer_type}
              </p>
            </div>

            {/*  Quantity Breakdown  */}
            <div className="grid grid-cols-3 gap-3 mb-5">
              <QuantityCard label={t("fertilizer.urea")} value={fertilizer.urea_kg} />
              <QuantityCard label={t("fertilizer.dap")}  value={fertilizer.dap_kg} />
              <QuantityCard label={t("fertilizer.mop")}  value={fertilizer.mop_kg} />
            </div>

            {/*  Cost & Timing  */}
            <div className="bg-white rounded-2xl shadow-card p-6 space-y-4 mb-5">
              <Row icon={IndianRupee} label={t("fertilizer.estimatedCost")} value={fertilizer.cost_estimate} bold />
              <Row icon={Calendar}    label={t("fertilizer.applyBefore")}   value={fertilizer.apply_before} />
              <Row icon={Calendar}    label={t("fertilizer.applyAfter")}    value={fertilizer.apply_after} />
            </div>

            {/*  Organic Alternative Note  */}
            {fertilizer.organic_alt && (
              <div className="bg-green-50 border border-green-100 rounded-xl p-4 mb-5">
                <p className="text-xs font-semibold text-green-700 mb-1">
                  {t("fertilizer.organicAlternative")}
                </p>
                <p className="text-xs text-green-600">{fertilizer.organic_alt}</p>
              </div>
            )}

            {/*  Continue Button  */}
            <button
              onClick={() => navigate(`/yield/${testId}`, { state: { crop: cropFromState, landAcres } })}
              className="w-full flex items-center justify-center gap-1.5 py-3 bg-primary-600 text-white text-sm font-semibold rounded-lg hover:bg-primary-700 transition-colors"
            >
              {t("fertilizer.viewYield")}
              <ChevronRight className="w-4 h-4" />
            </button>
          </>
        ) : null}
      </div>
    </div>
  );
}

//  Quantity Card Sub-component 
function QuantityCard({ label, value }) {
  return (
    <div className="bg-white rounded-xl shadow-card p-4 text-center">
      <p className="text-lg font-bold text-gray-800">{value} kg</p>
      <p className="text-[11px] text-gray-400 mt-0.5">{label}</p>
    </div>
  );
}

//  Row Sub-component 
function Row({ icon: Icon, label, value, bold = false }) {
  return (
    <div className="flex items-center gap-3">
      <Icon className="w-4 h-4 text-gray-400 flex-shrink-0" />
      <div className="flex-1 flex items-center justify-between">
        <span className="text-sm text-gray-500">{label}</span>
        <span className={`text-sm ${bold ? "font-bold text-primary-700" : "font-medium text-gray-700"}`}>
          {value}
        </span>
      </div>
    </div>
  );
}

export default Fertilizer;