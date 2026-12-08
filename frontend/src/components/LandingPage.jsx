import React from 'react';
import {
  AlertTriangle,
  Bot,
  CalendarCheck,
  Clock,
  CreditCard,
  FlaskConical,
  MapPin,
  Megaphone,
  Phone,
  Pill,
  Search,
  ShieldCheck,
  Stethoscope,
  UserCheck,
} from 'lucide-react';

export default function LandingPage({
  t,
  language,
  hospitalData,
  onNavigatePatientTab,
  onGoDoctorPortal,
  onOpenChat,
}) {
  const hosp = hospitalData?.hospital;

  const quickServices = [
    { id: 'doctors', icon: Search, label: t.patientTabs.doctors, desc: language === 'ta' ? 'பெயர், துறை மற்றும் சிறப்பு பிரிவு தேடல்' : 'Search by doctor, specialty & timings' },
    { id: 'appointments', icon: CalendarCheck, label: t.patientTabs.appointments, desc: language === 'ta' ? 'செயல்விளக்க முன்பதிவு மற்றும் ஆவணங்கள்' : 'Booking steps & demo request workflow' },
    { id: 'labs', icon: FlaskConical, label: t.patientTabs.labs, desc: language === 'ta' ? 'ரத்தப் பரிசோதனைகள், ECG, CT & MRI' : 'Blood tests, preparation & imaging' },
    { id: 'pharmacy', icon: Pill, label: t.patientTabs.pharmacy, desc: language === 'ta' ? '24/7 தரைத்தள மருந்தகம்' : '24/7 East Wing pharmacy & rules' },
    { id: 'insurance', icon: CreditCard, label: t.patientTabs.insurance, desc: language === 'ta' ? 'பணமில்லா காப்பீடு மற்றும் பில்லிங்' : 'Accepted insurers & cashless TPA' },
    { id: 'emergency', icon: AlertTriangle, label: t.patientTabs.emergency, desc: language === 'ta' ? '24/7 அவசர சிகிச்சைப் பிரிவு' : '24/7 urgent triage & safety guidance' },
  ];

  return (
    <div className="space-y-12 pb-16">
      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-br from-avengers-deep via-avengers-navy to-avengers-blue text-white">
        <div className="mx-auto grid max-w-7xl gap-8 px-4 py-14 lg:grid-cols-12 lg:items-center lg:py-20">
          <div className="space-y-6 lg:col-span-7">
            <div className="inline-flex items-center gap-2 rounded-full border border-sky-400/40 bg-white/10 px-4 py-1.5 text-xs font-semibold tracking-wide text-sky-100">
              <ShieldCheck className="h-4 w-4 text-sky-300" aria-hidden="true" />
              <span>
                {language === 'ta'
                  ? 'நுண்-பயிற்சி பெற்ற SLM • ஆங்கிலம் & தமிழ் • WCAG 2.2 AA'
                  : 'Fine-Tuned SLM • Grounded Hospital RAG • WCAG 2.2 AA'}
              </span>
            </div>

            <h1 className="text-3xl font-extrabold leading-tight tracking-tight sm:text-5xl">
              {t.hero.heading}
            </h1>

            <p className="max-w-2xl text-base leading-relaxed text-sky-100 sm:text-lg">
              {t.hero.description}
            </p>

            {/* Primary Dual Entry Options */}
            <div className="flex flex-wrap gap-4 pt-2">
              <button
                type="button"
                onClick={() => onNavigatePatientTab('doctors')}
                className="touch-target inline-flex items-center gap-2.5 rounded-xl bg-white px-6 py-3.5 text-base font-bold text-avengers-navy shadow-lg transition hover:bg-sky-50"
              >
                <Stethoscope className="h-5 w-5 text-avengers-blue" aria-hidden="true" />
                <span>{t.hero.patientCta}</span>
              </button>

              <button
                type="button"
                onClick={onGoDoctorPortal}
                className="touch-target inline-flex items-center gap-2.5 rounded-xl border-2 border-avengers-silver/70 bg-avengers-navy/70 px-6 py-3.5 text-base font-bold text-white transition hover:bg-white/15"
              >
                <UserCheck className="h-5 w-5 text-sky-300" aria-hidden="true" />
                <span>{t.hero.doctorCta}</span>
              </button>

              <button
                type="button"
                onClick={onOpenChat}
                className="touch-target inline-flex items-center gap-2 rounded-xl bg-sky-500 px-5 py-3.5 text-base font-bold text-slate-950 shadow-lg transition hover:bg-sky-400"
              >
                <Bot className="h-5 w-5" aria-hidden="true" />
                <span>{t.hero.aiCta}</span>
              </button>
            </div>
          </div>

          {/* Hero Summary / Emergency Card */}
          <div className="lg:col-span-5">
            <div className="hc-surface rounded-2xl border border-sky-400/30 bg-white/10 p-6 backdrop-blur">
              <div className="flex items-center gap-3 border-b border-white/15 pb-4">
                <img
                  src="/avengers-hospital-emblem.svg"
                  alt="Avengers Hospital Emblem"
                  className="h-14 w-14 rounded-full ring-2 ring-avengers-silver"
                />
                <div>
                  <h2 className="text-lg font-bold text-white">{t.sections.emergencyTitle}</h2>
                  <p className="text-xs text-sky-200">{t.sampleBanner}</p>
                </div>
              </div>

              <div className="mt-4 space-y-3 text-sm text-sky-50">
                <div className="rounded-xl border border-red-400/60 bg-red-950/60 p-3.5">
                  <div className="flex items-center gap-2 font-bold text-red-200">
                    <AlertTriangle className="h-4 w-4 shrink-0" aria-hidden="true" />
                    <span>
                      {language === 'ta'
                        ? 'உடனடி அவசர உதவி எச்சரிக்கை'
                        : 'Immediate Medical Emergency Notice'}
                    </span>
                  </div>
                  <p className="mt-1 text-xs leading-relaxed text-red-100">
                    {language === 'ta'
                      ? hosp?.emergency_instructions?.warning_ta ||
                        'உண்மையான அவசர நிலையில் உடனடியாக உள்ளூர் அவசர எண்ணை அழைக்கவும்.'
                      : hosp?.emergency_instructions?.warning_en ||
                        'In a real emergency, call local emergency services immediately or visit the nearest ER.'}
                  </p>
                  <p className="mt-2 font-semibold text-white">
                    {hosp?.contacts?.emergency_desk || '+91-000-555-0199 (SAMPLE DEMO)'}
                  </p>
                </div>

                <div className="flex items-center gap-2 text-xs text-sky-100">
                  <Clock className="h-4 w-4 text-sky-300" aria-hidden="true" />
                  <span>
                    {hosp?.visiting_hours?.outpatient_hours ||
                      'OPD: Mon–Sat 8:00 AM – 8:00 PM | Sun Urgent 9:00 AM – 1:00 PM'}
                  </span>
                </div>
                <div className="flex items-center gap-2 text-xs text-sky-100">
                  <MapPin className="h-4 w-4 text-sky-300" aria-hidden="true" />
                  <span>
                    {language === 'ta'
                      ? hosp?.location?.address_ta
                      : hosp?.location?.address}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Quick Services */}
      <section className="mx-auto max-w-7xl px-4" aria-labelledby="quick-services-heading">
        <h2 id="quick-services-heading" className="text-2xl font-bold text-avengers-navy">
          {t.sections.quickServices}
        </h2>
        <div className="mt-5 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {quickServices.map((svc) => {
            const Icon = svc.icon;
            return (
              <button
                key={svc.id}
                type="button"
                onClick={() => onNavigatePatientTab(svc.id)}
                className="hc-surface touch-target group flex items-start gap-4 rounded-2xl border border-slate-200 bg-white p-5 text-left shadow-sm transition hover:-translate-y-0.5 hover:border-avengers-medical hover:shadow-md"
              >
                <div className="rounded-xl bg-avengers-sky p-3 text-avengers-blue transition group-hover:bg-avengers-blue group-hover:text-white">
                  <Icon className="h-6 w-6" aria-hidden="true" />
                </div>
                <div>
                  <h3 className="text-base font-bold text-avengers-navy">{svc.label}</h3>
                  <p className="hc-muted mt-1 text-sm text-slate-600">{svc.desc}</p>
                </div>
              </button>
            );
          })}
        </div>
      </section>

      {/* Hospital Introduction & Important Announcements */}
      <section className="mx-auto grid max-w-7xl gap-6 px-4 lg:grid-cols-12">
        <div className="hc-surface rounded-2xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-6">
          <h2 className="text-xl font-bold text-avengers-navy">{t.sections.hospitalIntro}</h2>
          <p className="hc-muted mt-3 text-sm leading-relaxed text-slate-700">
            {language === 'ta' ? hosp?.disclaimer_ta : hosp?.disclaimer}
          </p>
          <ul className="mt-4 space-y-2 text-sm text-slate-700">
            {(hosp?.facilities || []).slice(0, 5).map((item, idx) => (
              <li key={idx} className="flex items-start gap-2">
                <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-avengers-medical" aria-hidden="true" />
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="hc-surface rounded-2xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-6">
          <div className="flex items-center gap-2">
            <Megaphone className="h-5 w-5 text-avengers-accent" aria-hidden="true" />
            <h2 className="text-xl font-bold text-avengers-navy">{t.sections.announcements}</h2>
          </div>
          <div className="mt-4 space-y-3">
            {(hosp?.announcements || []).map((ann) => (
              <article
                key={ann.id}
                className="rounded-xl border border-sky-100 bg-avengers-sky/70 p-4 hc-surface"
              >
                <h3 className="text-sm font-bold text-avengers-navy">
                  {language === 'ta' ? ann.title_ta : ann.title}
                </h3>
                <p className="hc-muted mt-1 text-xs leading-relaxed text-slate-700">
                  {ann.summary}
                </p>
              </article>
            ))}
          </div>
        </div>
      </section>

      {/* Contact Section */}
      <section id="hospital-contact" className="mx-auto max-w-7xl px-4">
        <div className="hc-surface rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-xl font-bold text-avengers-navy">{t.sections.contactTitle}</h2>
          <div className="mt-4 grid grid-cols-1 gap-4 text-sm sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-xl bg-slate-50 p-4 hc-surface border border-slate-100">
              <div className="flex items-center gap-2 font-bold text-avengers-navy">
                <Phone className="h-4 w-4 text-avengers-blue" aria-hidden="true" />
                <span>Reception</span>
              </div>
              <p className="mt-1 text-slate-700">{hosp?.contacts?.general_reception}</p>
            </div>
            <div className="rounded-xl bg-slate-50 p-4 hc-surface border border-slate-100">
              <div className="flex items-center gap-2 font-bold text-avengers-navy">
                <CalendarCheck className="h-4 w-4 text-avengers-blue" aria-hidden="true" />
                <span>Appointment Desk</span>
              </div>
              <p className="mt-1 text-slate-700">{hosp?.contacts?.appointment_desk}</p>
            </div>
            <div className="rounded-xl bg-slate-50 p-4 hc-surface border border-slate-100">
              <div className="flex items-center gap-2 font-bold text-avengers-navy">
                <Pill className="h-4 w-4 text-avengers-blue" aria-hidden="true" />
                <span>Pharmacy / Billing</span>
              </div>
              <p className="mt-1 text-slate-700">{hosp?.contacts?.pharmacy_desk}</p>
            </div>
            <div className="rounded-xl bg-red-50 p-4 hc-surface border border-red-200">
              <div className="flex items-center gap-2 font-bold text-red-800">
                <AlertTriangle className="h-4 w-4" aria-hidden="true" />
                <span>Emergency (Demo)</span>
              </div>
              <p className="mt-1 text-red-900">{hosp?.contacts?.emergency_desk}</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
