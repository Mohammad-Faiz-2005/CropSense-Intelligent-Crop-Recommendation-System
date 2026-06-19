// 
// CropSense  Landing Page
// Public marketing page with hero, how-it-works & features
// 

import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import {
  Sprout, ClipboardList, CloudSun, Sparkles,
  Brain, Globe2, FlaskConical, AlertTriangle, FileText, ArrowRight
} from "lucide-react";

import Navbar from "../components/Navbar.jsx";

function Landing() {
  const { t } = useTranslation();

  const steps = [
    { icon: ClipboardList, title: t("landing.step1Title"), desc: t("landing.step1Desc") },
    { icon: CloudSun,      title: t("landing.step2Title"), desc: t("landing.step2Desc") },
    { icon: Sparkles,      title: t("landing.step3Title"), desc: t("landing.step3Desc") },
  ];

  const features = [
    { icon: Brain,         label: t("landing.feature1") },
    { icon: CloudSun,      label: t("landing.feature2") },
    { icon: FlaskConical,  label: t("landing.feature3") },
    { icon: Globe2,        label: t("landing.feature4") },
    { icon: AlertTriangle, label: t("landing.feature5") },
    { icon: FileText,      label: t("landing.feature6") },
  ];

  return (
    <div className="min-h-screen bg-white">
      <Navbar />

      {/*  Hero Section  */}
      <section className="relative overflow-hidden bg-gradient-to-b from-primary-50 to-white">
        <div className="max-w-6xl mx-auto px-6 pt-20 pb-24 text-center">
          <div className="inline-flex items-center gap-2 px-4 py-1.5 bg-primary-100 rounded-full mb-6">
            <Sprout className="w-4 h-4 text-primary-700" />
            <span className="text-xs font-semibold text-primary-700 tracking-wide">
              {t("common.tagline")}
            </span>
          </div>

          <h1 className="font-heading text-4xl sm:text-5xl lg:text-6xl font-bold text-primary-800 leading-tight mb-6">
            {t("landing.heroTitle")}
          </h1>

          <p className="text-base sm:text-lg text-gray-600 max-w-2xl mx-auto mb-10 leading-relaxed">
            {t("landing.heroSubtitle")}
          </p>

          <div className="flex flex-col sm:flex-row gap-3 justify-center">
            <Link
              to="/register"
              className="px-7 py-3.5 bg-primary-600 text-white font-semibold rounded-xl hover:bg-primary-700 transition-colors flex items-center justify-center gap-2 shadow-card"
            >
              {t("landing.getStarted")}
              <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              to="/login"
              className="px-7 py-3.5 bg-white text-primary-700 font-semibold rounded-xl border border-primary-200 hover:bg-primary-50 transition-colors"
            >
              {t("landing.login")}
            </Link>
          </div>
        </div>

        {/* Decorative gradient blob */}
        <div className="absolute -top-24 -right-24 w-96 h-96 bg-primary-200 rounded-full opacity-20 blur-3xl" />
      </section>

      {/*  How It Works  */}
      <section className="max-w-6xl mx-auto px-6 py-20">
        <h2 className="font-heading text-2xl sm:text-3xl font-bold text-center text-gray-800 mb-12">
          {t("landing.howItWorks")}
        </h2>

        <div className="grid sm:grid-cols-3 gap-8">
          {steps.map((step, i) => (
            <div key={i} className="relative text-center px-4">
              <div className="w-14 h-14 mx-auto mb-5 bg-primary-50 border border-primary-100 rounded-2xl flex items-center justify-center">
                <step.icon className="w-6 h-6 text-primary-600" />
              </div>
              <div className="absolute top-0 left-1/2 -translate-x-1/2 -mt-2 text-xs font-bold text-primary-300">
                STEP {i + 1}
              </div>
              <h3 className="font-semibold text-gray-800 mb-2">{step.title}</h3>
              <p className="text-sm text-gray-500 leading-relaxed">{step.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/*  Features Grid  */}
      <section className="bg-primary-50 py-20">
        <div className="max-w-6xl mx-auto px-6">
          <h2 className="font-heading text-2xl sm:text-3xl font-bold text-center text-gray-800 mb-12">
            {t("landing.featuresTitle")}
          </h2>

          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
            {features.map((f, i) => (
              <div
                key={i}
                className="bg-white rounded-xl p-5 flex items-center gap-4 shadow-card hover:shadow-cardHover transition-shadow"
              >
                <div className="w-10 h-10 flex-shrink-0 bg-primary-100 rounded-lg flex items-center justify-center">
                  <f.icon className="w-5 h-5 text-primary-600" />
                </div>
                <span className="text-sm font-medium text-gray-700">{f.label}</span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/*  CTA Footer  */}
      <section className="py-20 text-center px-6">
        <h2 className="font-heading text-2xl sm:text-3xl font-bold text-gray-800 mb-4">
          {t("landing.getStarted")}
        </h2>
        <Link
          to="/register"
          className="inline-flex items-center gap-2 px-8 py-3.5 bg-primary-600 text-white font-semibold rounded-xl hover:bg-primary-700 transition-colors mt-4"
        >
          {t("auth.createAccount")}
          <ArrowRight className="w-4 h-4" />
        </Link>
      </section>

      {/*  Footer  */}
      <footer className="border-t border-gray-100 py-8 px-6 text-center">
        <p className="text-xs text-gray-400 max-w-xl mx-auto mb-2">
          {t("footer.disclaimer")}
        </p>
        <p className="text-xs text-gray-400">{t("footer.rights")}</p>
      </footer>
    </div>
  );
}

export default Landing;