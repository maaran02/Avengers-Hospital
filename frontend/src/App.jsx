import React, { useEffect, useState } from 'react';
import { Bot } from 'lucide-react';
import AccessibilityPanel from './components/AccessibilityPanel';
import Chatbot from './components/Chatbot';
import DoctorPortal from './components/DoctorPortal';
import Header from './components/Header';
import LandingPage from './components/LandingPage';
import PatientDashboard from './components/PatientDashboard';
import { TRANSLATIONS } from './i18n/translations';
import { api } from './services/api';

export default function App() {
  const [language, setLanguage] = useState('en');
  const [activePage, setActivePage] = useState('home'); // 'home' | 'patient' | 'doctor'
  const [patientTab, setPatientTab] = useState('doctors');
  const [chatOpen, setChatOpen] = useState(false);
  const [a11yOpen, setA11yOpen] = useState(false);

  // Accessibility states (WCAG 2.2 AA)
  const [fontScale, setFontScale] = useState(1);
  const [highContrast, setHighContrast] = useState(false);
  const [reduceMotion, setReduceMotion] = useState(false);

  // Backend data
  const [hospitalData, setHospitalData] = useState(null);
  const [departments, setDepartments] = useState([]);
  const [services, setServices] = useState(null);

  const t = TRANSLATIONS[language] || TRANSLATIONS.en;

  useEffect(() => {
    document.documentElement.style.setProperty('--font-scale', String(fontScale));
  }, [fontScale]);

  useEffect(() => {
    document.documentElement.lang = language === 'ta' ? 'ta' : 'en';
  }, [language]);

  useEffect(() => {
    api.getHospital().then(setHospitalData).catch(() => {});
    api.getDepartments().then((d) => setDepartments(d.departments || [])).catch(() => {});
    api.getServices().then(setServices).catch(() => {});
  }, []);

  const navigatePatientTab = (tabId) => {
    setPatientTab(tabId);
    setActivePage('patient');
  };

  return (
    <div
      className={`min-h-screen flex flex-col bg-slate-50 text-slate-900 ${
        highContrast ? 'high-contrast' : ''
      } ${reduceMotion ? 'reduce-motion' : ''}`}
    >
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-50 focus:rounded-lg focus:bg-avengers-navy focus:px-4 focus:py-2 focus:text-white"
      >
        Skip to main content
      </a>

      <Header
        t={t}
        language={language}
        setLanguage={setLanguage}
        activePage={activePage}
        setActivePage={setActivePage}
        onNavigatePatientTab={navigatePatientTab}
        onOpenA11y={() => setA11yOpen(true)}
        onEmergencyClick={() => navigatePatientTab('emergency')}
      />

      <main id="main-content" className="flex-1">
        {activePage === 'home' && (
          <LandingPage
            t={t}
            language={language}
            hospitalData={hospitalData}
            onNavigatePatientTab={navigatePatientTab}
            onGoDoctorPortal={() => setActivePage('doctor')}
            onOpenChat={() => setChatOpen(true)}
          />
        )}

        {activePage === 'patient' && (
          <PatientDashboard
            t={t}
            language={language}
            activeTab={patientTab}
            setActiveTab={setPatientTab}
            hospitalData={hospitalData}
            departments={departments}
            services={services}
          />
        )}

        {activePage === 'doctor' && <DoctorPortal t={t} language={language} />}
      </main>

      <footer className="border-t border-slate-200 bg-avengers-deep px-4 py-6 text-center text-xs text-slate-300">
        <div className="mx-auto max-w-7xl space-y-1">
          <div className="font-bold text-white">
            {t.brandName} — {t.tagline}
          </div>
          <div>{t.sampleBanner}</div>
        </div>
      </footer>

      {/* Floating Chatbot Launcher */}
      {!chatOpen && (
        <button
          type="button"
          onClick={() => setChatOpen(true)}
          className="touch-target fixed bottom-5 right-5 z-40 inline-flex items-center gap-2 rounded-full bg-avengers-navy px-5 py-3.5 text-sm font-bold text-white shadow-xl ring-2 ring-sky-400 transition hover:bg-avengers-blue"
          aria-label={t.hero.aiCta}
        >
          <Bot className="h-5 w-5 text-sky-300" aria-hidden="true" />
          <span>{t.chat.title}</span>
        </button>
      )}

      <Chatbot
        t={t}
        language={language}
        isOpen={chatOpen}
        onClose={() => setChatOpen(false)}
      />

      <AccessibilityPanel
        isOpen={a11yOpen}
        onClose={() => setA11yOpen(false)}
        t={t}
        fontScale={fontScale}
        setFontScale={setFontScale}
        highContrast={highContrast}
        setHighContrast={setHighContrast}
        reduceMotion={reduceMotion}
        setReduceMotion={setReduceMotion}
      />
    </div>
  );
}
