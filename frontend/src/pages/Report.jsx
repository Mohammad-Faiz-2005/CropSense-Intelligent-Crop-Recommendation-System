// 
// CropSense  PDF Report Page
// Lets farmer select language & download the soil analysis report
// 

import { useState } from "react";
import { useParams } from "react-router-dom";
import { useTranslation } from "react-i18next";
import toast from "react-hot-toast";
import { FileText, Download, Loader2, Landmark } from "lucide-react";

import Navbar from "../components/Navbar.jsx";
import { LANGUAGE_OPTIONS } from "../i18n.js";
import { useLanguage } from "../context/LanguageContext.jsx";
import api from "../services/api.js";

function Report() {
  const { t }        = useTranslation();
  const { testId }   = useParams();
  const { language: currentLanguage } = useLanguage();

  const [selectedLang, setSelectedLang] = useState(currentLanguage);
  const [isGenerating, setGenerating]   = useState(false);
  const [reportId, setReportId]         = useState(null);
  const [isDownloading, setDownloading] = useState(false);

  //  Generate Report 
  const handleGenerate = async () => {
    setGenerating(true);
    try {
      const res = await api.post("/api/report/generate", {
        test_id  : testId,
        language : selectedLang,
      });
      setReportId(res.data.report_id);
      toast.success(t("report.title") + " ✓");
    } catch (error) {
      console.error(" Report generation failed:", error);
    } finally {
      setGenerating(false);
    }
  };

  //  Download Generated PDF 
  const handleDownload = async () => {
    if (!reportId) return;

    setDownloading(true);
    try {
      const response = await api.get(`/api/report/download/${reportId}`, {
        responseType: "blob",
      });

      //  Trigger Browser Download 
      const blob = new Blob([response.data], { type: "application/pdf" });
      const url  = window.URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href  = url;
      link.download = `cropsense_report_${testId}.pdf`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);

    } catch (error) {
      console.error(" Report download failed:", error);
      toast.error("Failed to download report");
    } finally {
      setDownloading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <div className="max-w-xl mx-auto px-4 sm:px-6 py-8">

        {/*  Header  */}
        <div className="flex items-center gap-3 mb-1">
          <div className="w-10 h-10 bg-primary-100 rounded-xl flex items-center justify-center">
            <FileText className="w-5 h-5 text-primary-600" />
          </div>
          <h1 className="font-heading text-xl font-bold text-gray-800">
            {t("report.title")}
          </h1>
        </div>
        <p className="text-sm text-gray-500 mb-6 ml-[52px]">
          {t("report.subtitle")}
        </p>

        <div className="bg-white rounded-2xl shadow-card p-6">

          {/*  Language Selector  */}
          <label className="block text-sm font-medium text-gray-700 mb-2">
            {t("report.selectLanguage")}
          </label>
          <div className="grid grid-cols-3 gap-2 mb-6">
            {LANGUAGE_OPTIONS.map((opt) => (
              <button
                key={opt.code}
                onClick={() => { setSelectedLang(opt.code); setReportId(null); }}
                className={`py-2.5 rounded-lg text-sm font-medium border-2 transition-colors ${
                  selectedLang === opt.code
                    ? "border-primary-600 bg-primary-50 text-primary-700"
                    : "border-gray-100 text-gray-500 hover:border-gray-200"
                }`}
              >
                {opt.native}
              </button>
            ))}
          </div>

          {/*  Generate Button  */}
          {!reportId ? (
            <button
              onClick={handleGenerate}
              disabled={isGenerating}
              className="w-full flex items-center justify-center gap-2 py-3 bg-primary-600 text-white text-sm font-semibold rounded-lg hover:bg-primary-700 disabled:opacity-60 transition-colors"
            >
              {isGenerating ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  {t("common.loading")}
                </>
              ) : (
                t("report.generateButton")
              )}
            </button>
          ) : (
            /*  Download Button (after generation)  */
            <button
              onClick={handleDownload}
              disabled={isDownloading}
              className="w-full flex items-center justify-center gap-2 py-3 bg-primary-600 text-white text-sm font-semibold rounded-lg hover:bg-primary-700 disabled:opacity-60 transition-colors"
            >
              {isDownloading ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : (
                <Download className="w-4 h-4" />
              )}
              {t("report.downloadButton")}
            </button>
          )}
        </div>

        {/*  Bank Note  */}
        <div className="flex items-start gap-2.5 mt-5 bg-blue-50 border border-blue-100 rounded-xl p-4">
          <Landmark className="w-4 h-4 text-blue-500 flex-shrink-0 mt-0.5" />
          <p className="text-xs text-blue-700 leading-relaxed">
            {t("report.bankNote")}
          </p>
        </div>
      </div>
    </div>
  );
}

export default Report;