// 
// CropSense  History Table Component
// Renders list of past soil tests, responsive (table → cards)
// 

import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { format } from "date-fns";
import { MapPin, ChevronRight } from "lucide-react";

function HistoryTable({ tests }) {
  const { t } = useTranslation();

  const getHealthColor = (score) => {
    if (score >= 70) return "text-green-600 bg-green-50";
    if (score >= 40) return "text-amber-600 bg-amber-50";
    return "text-red-600 bg-red-50";
  };

  const formatDate = (isoString) => {
    try {
      return format(new Date(isoString), "dd MMM yyyy");
    } catch {
      return "";
    }
  };

  return (
    <div className="bg-white rounded-2xl shadow-card overflow-hidden">

      {/*  Desktop Table View  */}
      <table className="hidden sm:table w-full text-sm">
        <thead className="bg-gray-50 border-b border-gray-100">
          <tr>
            <th className="text-left px-5 py-3 text-xs font-semibold text-gray-500">
              {t("history.date")}
            </th>
            <th className="text-left px-5 py-3 text-xs font-semibold text-gray-500">
              {t("history.location")}
            </th>
            <th className="text-left px-5 py-3 text-xs font-semibold text-gray-500">
              {t("soilInput.nitrogen")}
            </th>
            <th className="text-left px-5 py-3 text-xs font-semibold text-gray-500">
              {t("soilInput.ph")}
            </th>
            <th className="text-left px-5 py-3 text-xs font-semibold text-gray-500">
              {t("history.soilHealth")}
            </th>
            <th className="px-5 py-3"></th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-50">
          {tests.map((test) => (
            <tr key={test.test_id} className="hover:bg-gray-50 transition-colors">
              <td className="px-5 py-3.5 text-gray-600 whitespace-nowrap">
                {formatDate(test.created_at)}
              </td>
              <td className="px-5 py-3.5 text-gray-700 font-medium">
                {test.location}
              </td>
              <td className="px-5 py-3.5 text-gray-500">
                {test.nitrogen} mg/kg
              </td>
              <td className="px-5 py-3.5 text-gray-500">
                {test.pH}
              </td>
              <td className="px-5 py-3.5">
                <span className={`text-xs font-bold px-2.5 py-1 rounded-full ${getHealthColor(test.soil_health)}`}>
                  {test.soil_health}/100
                </span>
              </td>
              <td className="px-5 py-3.5 text-right">
                <Link
                  to={`/crop-result/${test.test_id}`}
                  className="text-primary-600 hover:text-primary-700"
                >
                  <ChevronRight className="w-4 h-4 inline" />
                </Link>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      {/*  Mobile Card View  */}
      <div className="sm:hidden divide-y divide-gray-50">
        {tests.map((test) => (
          <Link
            key={test.test_id}
            to={`/crop-result/${test.test_id}`}
            className="flex items-center justify-between p-4 hover:bg-gray-50 transition-colors"
          >
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-1.5 mb-1">
                <MapPin className="w-3 h-3 text-gray-400 flex-shrink-0" />
                <span className="text-sm font-medium text-gray-700 truncate">
                  {test.location}
                </span>
              </div>
              <p className="text-xs text-gray-400">{formatDate(test.created_at)}</p>
            </div>

            <div className="flex items-center gap-2 flex-shrink-0">
              <span className={`text-xs font-bold px-2.5 py-1 rounded-full ${getHealthColor(test.soil_health)}`}>
                {test.soil_health}/100
              </span>
              <ChevronRight className="w-4 h-4 text-gray-400" />
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}

export default HistoryTable;