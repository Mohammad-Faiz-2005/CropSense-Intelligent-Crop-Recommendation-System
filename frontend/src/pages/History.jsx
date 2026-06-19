// 
// CropSense  Scan History Page
// Lists all past soil tests with filter & navigation to results
// 

import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { History as HistoryIcon, MapPin, Loader2, ChevronRight, Search } from "lucide-react";

import Navbar from "../components/Navbar.jsx";
import HistoryTable from "../components/HistoryTable.jsx";
import api from "../services/api.js";

const PAGE_SIZE = 10;

function History() {
  const { t } = useTranslation();

  const [tests, setTests]         = useState([]);
  const [total, setTotal]         = useState(0);
  const [page, setPage]           = useState(0);
  const [searchTerm, setSearchTerm] = useState("");
  const [isLoading, setLoading]   = useState(true);

  //  Fetch History (with location filter + pagination) 
  useEffect(() => {
    const fetchHistory = async () => {
      setLoading(true);
      try {
        const res = await api.get("/api/soil/history/all", {
          params: {
            limit    : PAGE_SIZE,
            skip     : page * PAGE_SIZE,
            location : searchTerm.trim() || undefined,
          },
        });
        setTests(res.data.tests || []);
        setTotal(res.data.total || 0);
      } catch (error) {
        console.error(" Failed to fetch history:", error);
      } finally {
        setLoading(false);
      }
    };

    // Debounce search input slightly so we don't fire on every keystroke
    const debounceTimer = setTimeout(fetchHistory, searchTerm ? 400 : 0);
    return () => clearTimeout(debounceTimer);
  }, [page, searchTerm]);

  //  Reset to page 0 when search changes 
  const handleSearchChange = (value) => {
    setSearchTerm(value);
    setPage(0);
  };

  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <div className="max-w-3xl mx-auto px-4 sm:px-6 py-8">

        {/*  Header  */}
        <div className="flex items-center gap-3 mb-1">
          <div className="w-10 h-10 bg-primary-100 rounded-xl flex items-center justify-center">
            <HistoryIcon className="w-5 h-5 text-primary-600" />
          </div>
          <h1 className="font-heading text-xl font-bold text-gray-800">
            {t("history.title")}
          </h1>
        </div>
        <p className="text-sm text-gray-500 mb-6 ml-[52px]">
          {t("history.subtitle")}
        </p>

        {/*  Search by Location  */}
        <div className="relative mb-5">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            type="text"
            value={searchTerm}
            onChange={(e) => handleSearchChange(e.target.value)}
            placeholder={t("history.location")}
            className="w-full pl-10 pr-3 py-2.5 rounded-lg border border-gray-200 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-primary-100 focus:border-primary-400"
          />
        </div>

        {/*  Content  */}
        {isLoading ? (
          <div className="flex items-center justify-center py-16">
            <Loader2 className="w-8 h-8 text-primary-600 animate-spin" />
          </div>
        ) : tests.length === 0 ? (
          <div className="bg-white rounded-2xl shadow-card p-12 text-center">
            <p className="text-sm text-gray-500">{t("history.noTests")}</p>
          </div>
        ) : (
          <>
            <HistoryTable tests={tests} />

            {/*  Pagination  */}
            {totalPages > 1 && (
              <div className="flex items-center justify-between mt-5">
                <button
                  onClick={() => setPage((p) => Math.max(0, p - 1))}
                  disabled={page === 0}
                  className="text-sm font-medium text-primary-600 disabled:text-gray-300 disabled:cursor-not-allowed"
                >
                  {t("common.back")}
                </button>
                <span className="text-xs text-gray-400">
                  {page + 1} / {totalPages}
                </span>
                <button
                  onClick={() => setPage((p) => Math.min(totalPages - 1, p + 1))}
                  disabled={page >= totalPages - 1}
                  className="text-sm font-medium text-primary-600 disabled:text-gray-300 disabled:cursor-not-allowed"
                >
                  {t("common.next")}
                </button>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}

export default History;