// 
// CropSense  Crop Card Component
// Displays a single ranked crop recommendation
// 

import { useTranslation } from "react-i18next";
import { Calendar, Droplet, IndianRupee, ChevronRight } from "lucide-react";

function CropCard({ crop, rank = 1, onSelect }) {
  const { t } = useTranslation();
  const isTop = rank === 1;

  return (
    <div
      className={`bg-white rounded-xl p-5 border-2 transition-all ${
        isTop ? "border-primary-300 shadow-cardHover" : "border-gray-100 shadow-card"
      }`}
    >
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-2">
          {isTop && <span className="text-base"></span>}
          <h3 className="font-heading font-bold text-gray-800">{crop.crop}</h3>
        </div>
        <span
          className={`text-sm font-bold px-2.5 py-1 rounded-full ${
            isTop ? "bg-primary-100 text-primary-700" : "bg-gray-100 text-gray-600"
          }`}
        >
          {crop.confidence}%
        </span>
      </div>

      <div className="grid grid-cols-3 gap-2 mb-4">
        <div className="bg-gray-50 rounded-lg p-2.5 text-center">
          <Calendar className="w-3.5 h-3.5 text-gray-400 mx-auto mb-1" />
          <p className="text-xs font-semibold text-gray-700">{crop.season}</p>
          <p className="text-[10px] text-gray-400">{t("cropResult.season")}</p>
        </div>
        <div className="bg-gray-50 rounded-lg p-2.5 text-center">
          <Droplet className="w-3.5 h-3.5 text-gray-400 mx-auto mb-1" />
          <p className="text-xs font-semibold text-gray-700">{crop.water_need}</p>
          <p className="text-[10px] text-gray-400">{t("cropResult.waterNeed")}</p>
        </div>
        <div className="bg-gray-50 rounded-lg p-2.5 text-center">
          <IndianRupee className="w-3.5 h-3.5 text-gray-400 mx-auto mb-1" />
          <p className="text-[11px] font-semibold text-gray-700 leading-tight">{crop.profit}</p>
          <p className="text-[10px] text-gray-400">{t("cropResult.estProfit")}</p>
        </div>
      </div>

      <button
        onClick={onSelect}
        className="w-full flex items-center justify-center gap-1.5 py-2.5 bg-primary-600 text-white text-sm font-semibold rounded-lg hover:bg-primary-700 transition-colors"
      >
        {t("cropResult.selectCrop")}
        <ChevronRight className="w-4 h-4" />
      </button>
    </div>
  );
}

export default CropCard;