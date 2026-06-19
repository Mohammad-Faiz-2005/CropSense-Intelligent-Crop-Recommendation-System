// 
// CropSense  Alerts Page
// Full list of weather-based farming alerts with read/unread state
// 

import { useState, useEffect } from "react";
import { useTranslation } from "react-i18next";
import toast from "react-hot-toast";
import { Bell, CheckCheck, Loader2, Inbox } from "lucide-react";

import Navbar from "../components/Navbar.jsx";
import AlertCard from "../components/AlertCard.jsx";
import {
  getAllAlerts,
  generateAlerts,
  markAlertRead,
  markAllAlertsRead,
} from "../services/alerts.js";
import { useAuth } from "../context/AuthContext.jsx";

function Alerts() {
  const { t }    = useTranslation();
  const { user } = useAuth();

  const [alerts, setAlerts]         = useState([]);
  const [isLoading, setLoading]     = useState(true);
  const [isMarkingAll, setMarkingAll] = useState(false);
  const [filter, setFilter]         = useState("all"); // all | unread

  //  Fetch + Generate Alerts on Mount 
  useEffect(() => {
    const loadAlerts = async () => {
      try {
        // Generate fresh alerts based on farmer's location first
        if (user?.location) {
          await generateAlerts(user.location).catch(() => {
            // Non-blocking  generation failure shouldn't block viewing existing alerts
          });
        }

        const data = await getAllAlerts(filter === "unread");
        setAlerts(data.alerts || []);

      } catch (error) {
        console.error(" Failed to load alerts:", error);
      } finally {
        setLoading(false);
      }
    };

    loadAlerts();
  }, [filter, user?.location]);

  //  Mark Single Alert as Read 
  const handleMarkRead = async (alertId) => {
    try {
      await markAlertRead(alertId);
      setAlerts((prev) =>
        prev.map((a) => (a.alert_id === alertId ? { ...a, is_read: true } : a))
      );
    } catch (error) {
      console.error(" Failed to mark alert read:", error);
    }
  };

  //  Mark All as Read 
  const handleMarkAllRead = async () => {
    setMarkingAll(true);
    try {
      await markAllAlertsRead();
      setAlerts((prev) => prev.map((a) => ({ ...a, is_read: true })));
      toast.success(t("alerts.markAllRead"));
    } catch (error) {
      console.error(" Failed to mark all read:", error);
    } finally {
      setMarkingAll(false);
    }
  };

  const unreadCount = alerts.filter((a) => !a.is_read).length;
  const visibleAlerts = filter === "unread" ? alerts.filter((a) => !a.is_read) : alerts;

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <div className="max-w-2xl mx-auto px-4 sm:px-6 py-8">

        {/*  Header  */}
        <div className="flex items-center justify-between mb-1">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-primary-100 rounded-xl flex items-center justify-center">
              <Bell className="w-5 h-5 text-primary-600" />
            </div>
            <h1 className="font-heading text-xl font-bold text-gray-800">
              {t("alerts.title")}
            </h1>
          </div>

          {unreadCount > 0 && (
            <button
              onClick={handleMarkAllRead}
              disabled={isMarkingAll}
              className="flex items-center gap-1.5 text-xs font-semibold text-primary-600 hover:text-primary-700 disabled:opacity-60"
            >
              {isMarkingAll ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <CheckCheck className="w-3.5 h-3.5" />}
              {t("alerts.markAllRead")}
            </button>
          )}
        </div>
        <p className="text-sm text-gray-500 mb-6 ml-[52px]">
          {t("alerts.subtitle")}
        </p>

        {/*  Filter Tabs  */}
        <div className="flex gap-2 mb-5">
          {[
            { key: "all",    label: t("common.viewAll") },
            { key: "unread", label: `Unread${unreadCount > 0 ? ` (${unreadCount})` : ""}` },
          ].map((tab) => (
            <button
              key={tab.key}
              onClick={() => setFilter(tab.key)}
              className={`px-4 py-1.5 rounded-full text-xs font-semibold transition-colors ${
                filter === tab.key
                  ? "bg-primary-600 text-white"
                  : "bg-white text-gray-500 border border-gray-200"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/*  Alerts List  */}
        {isLoading ? (
          <div className="flex items-center justify-center py-16">
            <Loader2 className="w-8 h-8 text-primary-600 animate-spin" />
          </div>
        ) : visibleAlerts.length === 0 ? (
          <div className="bg-white rounded-2xl shadow-card p-12 text-center">
            <div className="w-14 h-14 mx-auto mb-4 bg-green-50 rounded-full flex items-center justify-center">
              <Inbox className="w-6 h-6 text-green-500" />
            </div>
            <p className="text-sm text-gray-500">{t("alerts.noAlerts")}</p>
          </div>
        ) : (
          <div className="space-y-3">
            {visibleAlerts.map((alert) => (
              <AlertCard
                key={alert.alert_id}
                alert={alert}
                onMarkRead={() => handleMarkRead(alert.alert_id)}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default Alerts;