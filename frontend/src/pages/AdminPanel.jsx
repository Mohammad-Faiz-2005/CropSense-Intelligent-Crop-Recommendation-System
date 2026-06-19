// 
// CropSense  Admin Panel Page
// System stats, user management & scan analytics for admins
// 

import { useState, useEffect } from "react";
import { useTranslation } from "react-i18next";
import { Line } from "react-chartjs-2";
import {
  Chart as ChartJS, CategoryScale, LinearScale,
  PointElement, LineElement, Tooltip, Filler
} from "chart.js";
import toast from "react-hot-toast";
import {
  Users, Sprout, Bell, FileText, Loader2,
  ShieldOff, ShieldCheck, Trash2, TrendingUp
} from "lucide-react";

import Navbar from "../components/Navbar.jsx";
import api from "../services/api.js";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Filler);

function AdminPanel() {
  const { t } = useTranslation();

  const [stats, setStats]       = useState(null);
  const [users, setUsers]       = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [isLoading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(null); // user_id currently being acted on

  //  Fetch All Admin Data 
  useEffect(() => {
    const fetchAdminData = async () => {
      try {
        const [statsRes, usersRes, analyticsRes] = await Promise.allSettled([
          api.get("/api/admin/stats"),
          api.get("/api/admin/users", { params: { limit: 10 } }),
          api.get("/api/admin/analytics/scans", { params: { days: 7 } }),
        ]);

        if (statsRes.status === "fulfilled") setStats(statsRes.value.data);
        if (usersRes.status === "fulfilled") setUsers(usersRes.value.data.users || []);
        if (analyticsRes.status === "fulfilled") setAnalytics(analyticsRes.value.data);

      } catch (error) {
        console.error(" Admin data fetch error:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchAdminData();
  }, []);

  //  Block / Unblock User 
  const handleToggleBlock = async (userId, currentlyBlocked) => {
    setActionLoading(userId);
    try {
      await api.put(`/api/admin/users/${userId}/block`, {
        user_id    : userId,
        is_blocked : !currentlyBlocked,
      });
      setUsers((prev) =>
        prev.map((u) => (u.user_id === userId ? { ...u, is_blocked: !currentlyBlocked } : u))
      );
      toast.success(currentlyBlocked ? t("admin.unblock") : t("admin.block"));
    } catch (error) {
      console.error(" Block/unblock failed:", error);
    } finally {
      setActionLoading(null);
    }
  };

  //  Delete User 
  const handleDeleteUser = async (userId, userName) => {
    const confirmed = window.confirm(
      `Permanently delete ${userName}'s account and all their data? This cannot be undone.`
    );
    if (!confirmed) return;

    setActionLoading(userId);
    try {
      await api.delete(`/api/admin/users/${userId}`);
      setUsers((prev) => prev.filter((u) => u.user_id !== userId));
      toast.success(`${userName} deleted`);
    } catch (error) {
      console.error(" Delete user failed:", error);
    } finally {
      setActionLoading(null);
    }
  };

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

  const chartData = analytics && {
    labels: analytics.labels,
    datasets: [{
      label: t("admin.totalScans"),
      data: analytics.counts,
      borderColor: "#1a5c38",
      backgroundColor: "rgba(76, 175, 125, 0.1)",
      fill: true,
      tension: 0.4,
      pointRadius: 3,
    }],
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <div className="max-w-5xl mx-auto px-4 sm:px-6 py-8">

        {/*  Header  */}
        <h1 className="font-heading text-xl font-bold text-gray-800 mb-6">
          {t("admin.title")}
        </h1>

        {/*  Stats Grid  */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-8">
          <StatCard icon={Users}  label={t("admin.totalUsers")}   value={stats?.users?.total ?? ""} />
          <StatCard icon={Sprout} label={t("admin.totalFarmers")} value={stats?.users?.farmers ?? ""} />
          <StatCard icon={TrendingUp} label={t("admin.totalScans")} value={stats?.scans?.total ?? ""} />
          <StatCard icon={Bell}   label={t("admin.scansToday")}   value={stats?.scans?.today ?? ""} highlight />
        </div>

        {/*  Most Recommended Crop Banner  */}
        {stats?.most_recommended && stats.most_recommended !== "N/A" && (
          <div className="bg-primary-50 border border-primary-100 rounded-xl p-4 mb-6 flex items-center gap-3">
            <Sprout className="w-5 h-5 text-primary-600 flex-shrink-0" />
            <p className="text-sm text-primary-800">
              <span className="font-semibold">{t("admin.mostRecommended")}:</span> {stats.most_recommended}
            </p>
          </div>
        )}

        {/*  Scan Activity Chart  */}
        {chartData && (
          <div className="bg-white rounded-2xl shadow-card p-6 mb-8">
            <h3 className="font-semibold text-gray-800 text-sm mb-5">
              Scan Activity  Last 7 Days
            </h3>
            <Line data={chartData} options={{
              responsive: true,
              plugins: { legend: { display: false } },
              scales: { y: { beginAtZero: true, grid: { color: "#f0f0f0" } }, x: { grid: { display: false } } },
            }} height={200} />
          </div>
        )}

        {/*  User Management Table  */}
        <div className="bg-white rounded-2xl shadow-card overflow-hidden">
          <div className="px-6 py-4 border-b border-gray-100">
            <h3 className="font-semibold text-gray-800 text-sm">{t("admin.manageUsers")}</h3>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-gray-50">
                <tr>
                  <th className="text-left px-5 py-3 text-xs font-semibold text-gray-500">Name</th>
                  <th className="text-left px-5 py-3 text-xs font-semibold text-gray-500">Location</th>
                  <th className="text-left px-5 py-3 text-xs font-semibold text-gray-500">Scans</th>
                  <th className="text-left px-5 py-3 text-xs font-semibold text-gray-500">Status</th>
                  <th className="px-5 py-3"></th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-50">
                {users.map((u) => (
                  <tr key={u.user_id}>
                    <td className="px-5 py-3.5">
                      <p className="font-medium text-gray-700">{u.name}</p>
                      <p className="text-xs text-gray-400">{u.email}</p>
                    </td>
                    <td className="px-5 py-3.5 text-gray-500">{u.location}, {u.state}</td>
                    <td className="px-5 py-3.5 text-gray-500">{u.total_scans}</td>
                    <td className="px-5 py-3.5">
                      <span className={`text-xs font-bold px-2.5 py-1 rounded-full ${
                        u.is_blocked ? "bg-red-50 text-red-600" : "bg-green-50 text-green-600"
                      }`}>
                        {u.is_blocked ? "Blocked" : "Active"}
                      </span>
                    </td>
                    <td className="px-5 py-3.5 text-right whitespace-nowrap">
                      <button
                        onClick={() => handleToggleBlock(u.user_id, u.is_blocked)}
                        disabled={actionLoading === u.user_id}
                        className="text-gray-400 hover:text-amber-600 disabled:opacity-40 mr-3"
                        title={u.is_blocked ? t("admin.unblock") : t("admin.block")}
                      >
                        {u.is_blocked ? <ShieldCheck className="w-4 h-4" /> : <ShieldOff className="w-4 h-4" />}
                      </button>
                      <button
                        onClick={() => handleDeleteUser(u.user_id, u.name)}
                        disabled={actionLoading === u.user_id}
                        className="text-gray-400 hover:text-red-600 disabled:opacity-40"
                        title={t("admin.delete")}
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}

//  Stat Card Sub-component 
function StatCard({ icon: Icon, label, value, highlight = false }) {
  return (
    <div className={`rounded-xl p-4 ${highlight ? "bg-primary-600" : "bg-white shadow-card"}`}>
      <Icon className={`w-4 h-4 mb-2 ${highlight ? "text-primary-100" : "text-primary-500"}`} />
      <p className={`text-2xl font-bold ${highlight ? "text-white" : "text-gray-800"}`}>{value}</p>
      <p className={`text-xs mt-0.5 ${highlight ? "text-primary-100" : "text-gray-500"}`}>{label}</p>
    </div>
  );
}

export default AdminPanel;