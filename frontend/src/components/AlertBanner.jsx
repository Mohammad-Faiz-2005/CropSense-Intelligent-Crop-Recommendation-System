// 
// CropSense  Alert Banner Component
// Compact dashboard alert preview, links to full Alerts page
// 

import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { ChevronRight } from "lucide-react";

const SEVERITY_STYLES = {
  high   : { bg: "bg-red-50",   border: "border-red-200",   text: "text-red-900",   sub: "text-red-700" },
  medium : { bg: "bg-amber-50", border: "border-amber-200", text: "text-amber-900", sub: "text-amber-700" },
  low    : { bg: "bg-blue-50",  border: "border-blue-200",  text: "text-blue-900",  sub: "text-blue-700" },
};

function AlertBanner({ alert }) {
  const { t } = useTranslation();

  if (!alert) return null;

  const styles = SEVERITY_STYLES[alert.severity] || SEVERITY_STYLES.low;

  return (
    <Link
      to="/alerts"
      className={`flex items-center gap-3 ${styles.bg} ${styles.border} border rounded-xl p-4 mb-6 hover:shadow-card transition-all animate-fadeUp`}
    >
      <span className="text-xl flex-shrink-0">{alert.icon}</span>
      <div className="flex-1 min-w-0">
        <p className={`text-sm font-semibold ${styles.text} truncate`}>
          {alert.title}
        </p>
        <p className={`text-xs ${styles.sub} truncate`}>
          {alert.message}
        </p>
      </div>
      <ChevronRight className={`w-4 h-4 flex-shrink-0 ${styles.sub}`} />
    </Link>
  );
}

export default AlertBanner;