// 
// CropSense  Alert Card Component
// Displays a single weather alert with severity styling
// 

import { useTranslation } from "react-i18next";
import { Check } from "lucide-react";

const SEVERITY_STYLES = {
  high: {
    border : "border-red-200",
    bg     : "bg-red-50",
    badge  : "bg-red-100 text-red-700",
  },
  medium: {
    border : "border-amber-200",
    bg     : "bg-amber-50",
    badge  : "bg-amber-100 text-amber-700",
  },
  low: {
    border : "border-blue-200",
    bg     : "bg-blue-50",
    badge  : "bg-blue-100 text-blue-700",
  },
};

function AlertCard({ alert, onMarkRead }) {
  const { t } = useTranslation();

  const styles = SEVERITY_STYLES[alert.severity] || SEVERITY_STYLES.low;
  const severityLabel = t(`alerts.${alert.severity}`, alert.severity);

  return (
    <div
      className={`rounded-xl p-4 border transition-opacity ${
        alert.is_read
          ? "bg-white border-gray-100 opacity-60"
          : `${styles.bg} ${styles.border}`
      }`}
    >
      <div className="flex items-start gap-3">
        <span className="text-xl flex-shrink-0">{alert.icon}</span>

        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between gap-2 mb-1">
            <h3 className="text-sm font-semibold text-gray-800 truncate">
              {alert.title}
            </h3>
            <span className={`flex-shrink-0 text-[10px] font-bold px-2 py-0.5 rounded-full ${styles.badge}`}>
              {severityLabel.toUpperCase()}
            </span>
          </div>

          <p className="text-xs text-gray-600 mb-2 leading-relaxed">
            {alert.message}
          </p>

          {/*  Advice List  */}
          {alert.advice && alert.advice.length > 0 && (
            <div className="bg-white/60 rounded-lg p-3 mb-2">
              <p className="text-[10px] font-semibold text-gray-500 mb-1.5">
                {t("alerts.advice")}
              </p>
              <ul className="space-y-1">
                {alert.advice.map((tip, i) => (
                  <li key={i} className="text-xs text-gray-600 flex items-start gap-1.5">
                    <span className="text-primary-500 mt-0.5">•</span>
                    {tip}
                  </li>
                ))}
              </ul>
            </div>
          )}

          <div className="flex items-center justify-between mt-2">
            <span className="text-[10px] text-gray-400">
              {alert.location} {alert.date && `· ${alert.date}`}
            </span>

            {!alert.is_read && (
              <button
                onClick={onMarkRead}
                className="flex items-center gap-1 text-[11px] font-semibold text-primary-600 hover:text-primary-700"
              >
                <Check className="w-3 h-3" />
                Mark read
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default AlertCard;