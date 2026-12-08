import React, { useState } from 'react';
import {
  Accessibility,
  Globe,
  Menu,
  ShieldPlus,
  Stethoscope,
  X,
} from 'lucide-react';

export default function Header({
  t,
  language,
  setLanguage,
  activePage,
  setActivePage,
  onNavigatePatientTab,
  onOpenA11y,
  onEmergencyClick,
}) {
  const [mobileOpen, setMobileOpen] = useState(false);

  const navItems = [
    { id: 'home', label: t.nav.home, action: () => setActivePage('home') },
    { id: 'patient', label: t.nav.patient, action: () => onNavigatePatientTab('doctors') },
    { id: 'doctor', label: t.nav.doctor, action: () => setActivePage('doctor') },
    { id: 'services', label: t.nav.services, action: () => onNavigatePatientTab('departments') },
    { id: 'findDoctor', label: t.nav.findDoctor, action: () => onNavigatePatientTab('doctors') },
    { id: 'mlInsights', label: t.nav.mlInsights, action: () => onNavigatePatientTab('mlInsights') },
    {
      id: 'contact',
      label: t.nav.contact,
      action: () => {
        setActivePage('home');
        setTimeout(() => {
          document.getElementById('hospital-contact')?.scrollIntoView({ behavior: 'smooth' });
        }, 60);
      },
    },
  ];

  return (
    <header className="sticky top-0 z-40 border-b border-slate-200 bg-avengers-navy text-white shadow-md">
      <div className="bg-sky-950/90 px-4 py-1.5 text-center text-xs font-medium text-sky-100 border-b border-sky-800/60">
        <span>{t.sampleBanner}</span>
      </div>

      <div className="mx-auto flex max-w-7xl items-center justify-between gap-3 px-4 py-3">
        <button
          type="button"
          onClick={() => setActivePage('home')}
          className="touch-target flex items-center gap-3 rounded-xl px-2 py-1 text-left transition hover:bg-white/10"
          aria-label={`${t.brandName} - ${t.nav.home}`}
        >
          <img
            src="/avengers-hospital-emblem.svg"
            alt="Avengers Hospital circular A emblem"
            className="h-11 w-11 shrink-0 rounded-full ring-2 ring-avengers-silver/70"
          />
          <div>
            <div className="text-base font-bold tracking-wide text-white sm:text-lg">
              {t.brandName}
            </div>
            <div className="text-xs text-sky-200">{t.tagline}</div>
          </div>
        </button>

        {/* Desktop Nav */}
        <nav aria-label="Main navigation" className="hidden items-center gap-1 lg:flex">
          {navItems.map((item) => {
            const isCurrent =
              (item.id === 'home' && activePage === 'home') ||
              (item.id === 'patient' && activePage === 'patient') ||
              (item.id === 'doctor' && activePage === 'doctor');
            return (
              <button
                key={item.id}
                type="button"
                onClick={item.action}
                className={`touch-target rounded-lg px-3 py-2 text-sm font-medium transition ${
                  isCurrent
                    ? 'bg-sky-600 text-white shadow-sm'
                    : 'text-slate-100 hover:bg-white/10'
                }`}
              >
                {item.label}
              </button>
            );
          })}
        </nav>

        {/* Right Controls */}
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={onEmergencyClick}
            className="touch-target hidden items-center gap-1.5 rounded-lg bg-red-600 px-3 py-2 text-xs font-bold text-white shadow hover:bg-red-700 sm:inline-flex"
            aria-label={t.hero.emergencyCta}
          >
            <ShieldPlus className="h-4 w-4" aria-hidden="true" />
            <span>{t.hero.emergencyCta}</span>
          </button>

          <div className="flex items-center rounded-lg border border-slate-500/60 bg-white/10 p-0.5">
            <Globe className="ml-2 h-4 w-4 text-sky-200" aria-hidden="true" />
            <label htmlFor="lang-select" className="sr-only">
              {t.langLabel}
            </label>
            <select
              id="lang-select"
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              aria-label={t.langLabel}
              className="touch-target cursor-pointer bg-transparent px-2 py-1.5 text-sm font-semibold text-white focus:outline-none"
            >
              <option value="en" className="bg-slate-900 text-white">
                English
              </option>
              <option value="ta" className="bg-slate-900 text-white">
                தமிழ் (Tamil)
              </option>
            </select>
          </div>

          <button
            type="button"
            onClick={onOpenA11y}
            className="touch-target inline-flex items-center gap-1.5 rounded-lg border border-sky-300/50 bg-sky-900/60 px-3 py-2 text-sm font-medium text-white transition hover:bg-sky-800"
            aria-label={t.a11yBtn}
          >
            <Accessibility className="h-4 w-4" aria-hidden="true" />
            <span className="hidden md:inline">{t.a11yBtn}</span>
          </button>

          <button
            type="button"
            onClick={() => setMobileOpen((prev) => !prev)}
            className="touch-target inline-flex items-center justify-center rounded-lg border border-white/20 p-2 text-white lg:hidden"
            aria-expanded={mobileOpen}
            aria-label="Toggle navigation menu"
          >
            {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>
      </div>

      {/* Mobile Nav */}
      {mobileOpen && (
        <nav
          aria-label="Mobile navigation"
          className="border-t border-sky-800 bg-avengers-deep px-4 py-3 lg:hidden"
        >
          <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
            {navItems.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => {
                  item.action();
                  setMobileOpen(false);
                }}
                className="touch-target flex items-center gap-2 rounded-lg bg-white/5 px-3 py-2.5 text-left text-sm font-medium text-white hover:bg-white/15"
              >
                <Stethoscope className="h-4 w-4 text-sky-300" aria-hidden="true" />
                <span>{item.label}</span>
              </button>
            ))}
            <button
              type="button"
              onClick={() => {
                onEmergencyClick();
                setMobileOpen(false);
              }}
              className="touch-target flex items-center gap-2 rounded-lg bg-red-600 px-3 py-2.5 text-left text-sm font-bold text-white"
            >
              <ShieldPlus className="h-4 w-4" aria-hidden="true" />
              <span>{t.hero.emergencyCta}</span>
            </button>
          </div>
        </nav>
      )}
    </header>
  );
}
