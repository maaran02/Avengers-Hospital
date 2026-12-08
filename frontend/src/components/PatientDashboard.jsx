import React, { useEffect, useState } from 'react';
import {
  AlertTriangle,
  BarChart3,
  Building2,
  CalendarCheck,
  Clock,
  CreditCard,
  FlaskConical,
  MapPin,
  Pill,
  Search,
  ShieldCheck,
  Stethoscope,
} from 'lucide-react';
import { api } from '../services/api';

export default function PatientDashboard({
  t,
  language,
  activeTab,
  setActiveTab,
  hospitalData,
  departments,
  services,
}) {
  const [doctors, setDoctors] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [deptFilter, setDeptFilter] = useState('');
  const [onlyAvailable, setOnlyAvailable] = useState(false);
  const [selectedDoctor, setSelectedDoctor] = useState(null);
  const [docsLoading, setDocsLoading] = useState(false);

  // Demo appointment workflow state
  const [aptAlias, setAptAlias] = useState('');
  const [aptDoctorId, setAptDoctorId] = useState('DOC001');
  const [aptDate, setAptDate] = useState('2026-12-10');
  const [aptSlot, setAptSlot] = useState('10:00 AM');
  const [aptReason, setAptReason] = useState('Outpatient Consultation');
  const [aptResult, setAptResult] = useState(null);
  const [aptError, setAptError] = useState('');
  const [aptSubmitting, setAptSubmitting] = useState(false);

  // ML Insights state
  const [mlInsights, setMlInsights] = useState(null);

  useEffect(() => {
    let active = true;
    const loadDoctors = async () => {
      setDocsLoading(true);
      try {
        const res = await api.getDoctors({
          q: searchQuery,
          department_id: deptFilter,
          available_today: onlyAvailable ? 'true' : '',
        });
        if (active) setDoctors(res.doctors || []);
      } catch {
        if (active) setDoctors([]);
      } finally {
        if (active) setDocsLoading(false);
      }
    };
    loadDoctors();
    return () => {
      active = false;
    };
  }, [searchQuery, deptFilter, onlyAvailable]);

  useEffect(() => {
    if (activeTab === 'mlInsights' && !mlInsights) {
      api.getMlInsights().then(setMlInsights).catch(() => {});
    }
  }, [activeTab, mlInsights]);

  const handleAppointmentSubmit = async (e) => {
    e.preventDefault();
    setAptError('');
    setAptResult(null);
    setAptSubmitting(true);
    try {
      const res = await api.submitAppointmentRequest({
        patient_alias: aptAlias,
        doctor_id: aptDoctorId,
        preferred_date: aptDate,
        preferred_slot: aptSlot,
        visit_reason_admin: aptReason,
        language,
      });
      setAptResult(res);
    } catch (err) {
      setAptError(err.message || 'Unable to submit demonstration request.');
    } finally {
      setAptSubmitting(false);
    }
  };

  const tabs = [
    { id: 'doctors', icon: Search, label: t.patientTabs.doctors },
    { id: 'departments', icon: Building2, label: t.patientTabs.departments },
    { id: 'appointments', icon: CalendarCheck, label: t.patientTabs.appointments },
    { id: 'labs', icon: FlaskConical, label: t.patientTabs.labs },
    { id: 'pharmacy', icon: Pill, label: t.patientTabs.pharmacy },
    { id: 'insurance', icon: CreditCard, label: t.patientTabs.insurance },
    { id: 'hospitalInfo', icon: MapPin, label: t.patientTabs.hospitalInfo },
    { id: 'emergency', icon: AlertTriangle, label: t.patientTabs.emergency },
    { id: 'mlInsights', icon: BarChart3, label: t.patientTabs.mlInsights },
  ];

  const hosp = hospitalData?.hospital;
  const faqs = hospitalData?.faqs || [];

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-8">
      {/* Sub-navigation Tabs */}
      <div className="hc-surface flex gap-2 overflow-x-auto rounded-2xl border border-slate-200 bg-white p-2 shadow-sm">
        {tabs.map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              type="button"
              onClick={() => setActiveTab(tab.id)}
              className={`touch-target flex shrink-0 items-center gap-2 rounded-xl px-3.5 py-2.5 text-sm font-semibold transition ${
                isActive
                  ? tab.id === 'emergency'
                    ? 'bg-red-600 text-white'
                    : 'bg-avengers-navy text-white shadow'
                  : 'text-slate-700 hover:bg-avengers-sky'
              }`}
            >
              <Icon className="h-4 w-4" aria-hidden="true" />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>

      {/* 1. FIND A DOCTOR */}
      {activeTab === 'doctors' && (
        <section className="space-y-5" aria-label={t.patientTabs.doctors}>
          <div className="hc-surface grid grid-cols-1 gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm md:grid-cols-12">
            <div className="md:col-span-5">
              <label htmlFor="doc-search" className="block text-xs font-bold uppercase text-slate-600 hc-muted">
                {language === 'ta' ? 'மருத்துவர் அல்லது சிறப்பு தேடல்' : 'Search Doctor or Specialty'}
              </label>
              <input
                id="doc-search"
                type="search"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder={language === 'ta' ? 'எ.கா. ஆரவ், இதயவியல்...' : 'e.g., Stark, Cardiology, Neurology...'}
                className="touch-target mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm text-slate-900"
              />
            </div>

            <div className="md:col-span-4">
              <label htmlFor="dept-filter" className="block text-xs font-bold uppercase text-slate-600 hc-muted">
                {t.patientTabs.departments}
              </label>
              <select
                id="dept-filter"
                value={deptFilter}
                onChange={(e) => setDeptFilter(e.target.value)}
                className="touch-target mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900"
              >
                <option value="">{language === 'ta' ? 'அனைத்து துறைகளும்' : 'All Departments'}</option>
                {departments.map((d) => (
                  <option key={d.id} value={d.id}>
                    {language === 'ta' ? d.name_ta : d.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="flex items-end md:col-span-3">
              <label className="touch-target flex w-full cursor-pointer items-center gap-2 rounded-xl border border-slate-300 bg-slate-50 px-3 py-2 text-sm font-semibold text-slate-900">
                <input
                  type="checkbox"
                  checked={onlyAvailable}
                  onChange={(e) => setOnlyAvailable(e.target.checked)}
                  className="h-4 w-4"
                />
                <span>{language === 'ta' ? 'இன்று உள்ளவர்கள் மட்டும்' : 'Available Today (Demo)'}</span>
              </label>
            </div>
          </div>

          {docsLoading ? (
            <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center text-sm">
              Loading demonstration doctor directory...
            </div>
          ) : doctors.length === 0 ? (
            <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-600">
              No doctors matched your current filter. Clear filters to view all 12 demonstration doctors.
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
              {doctors.map((doc) => (
                <article
                  key={doc.id}
                  className="hc-surface flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
                >
                  <div>
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <h3 className="text-lg font-bold text-avengers-navy">
                          {language === 'ta' ? doc.name_ta : doc.name}
                        </h3>
                        <p className="text-xs font-semibold text-avengers-medical">
                          {doc.department} • {language === 'ta' ? doc.specialty_ta : doc.specialty}
                        </p>
                      </div>
                      <span className="rounded-full bg-emerald-100 px-2.5 py-1 text-[11px] font-bold text-emerald-900">
                        {doc.demo_availability_status}
                      </span>
                    </div>

                    <div className="mt-3 space-y-1.5 text-xs text-slate-700">
                      <div>
                        <strong>Qualification:</strong> {doc.qualification} ({doc.experience_years} yrs)
                      </div>
                      <div className="flex items-center gap-1.5">
                        <Clock className="h-3.5 w-3.5 text-avengers-blue" aria-hidden="true" />
                        <span>{doc.consultation_timings}</span>
                      </div>
                      <div>
                        <strong>Days:</strong> {doc.consultation_days.join(', ')}
                      </div>
                      <div>
                        <strong>Location:</strong> {doc.room}
                      </div>
                    </div>
                  </div>

                  <div className="mt-4 flex gap-2 border-t border-slate-100 pt-3">
                    <button
                      type="button"
                      onClick={() => setSelectedDoctor(doc)}
                      className="touch-target flex-1 rounded-xl border border-slate-300 px-3 py-2 text-xs font-bold text-avengers-navy hover:bg-slate-100"
                    >
                      View Profile
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        setAptDoctorId(doc.id);
                        setActiveTab('appointments');
                      }}
                      className="touch-target flex-1 rounded-xl bg-avengers-blue px-3 py-2 text-xs font-bold text-white hover:bg-avengers-navy"
                    >
                      Request Slot
                    </button>
                  </div>
                </article>
              ))}
            </div>
          )}

          {selectedDoctor && (
            <div
              role="dialog"
              aria-modal="true"
              aria-label="Doctor profile"
              className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/70 p-4"
            >
              <div className="hc-surface w-full max-w-lg rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl">
                <h3 className="text-xl font-bold text-avengers-navy">
                  {language === 'ta' ? selectedDoctor.name_ta : selectedDoctor.name}
                </h3>
                <p className="text-sm font-semibold text-avengers-medical">
                  {selectedDoctor.department} — {selectedDoctor.specialty}
                </p>
                <p className="mt-3 text-sm text-slate-700">{selectedDoctor.bio}</p>
                <div className="mt-4 space-y-1.5 rounded-xl bg-slate-50 p-4 text-xs text-slate-800 hc-surface">
                  <div><strong>Qualification:</strong> {selectedDoctor.qualification}</div>
                  <div><strong>Languages:</strong> {selectedDoctor.languages.join(', ')}</div>
                  <div><strong>Schedule:</strong> {selectedDoctor.consultation_days.join(', ')} ({selectedDoctor.consultation_timings})</div>
                  <div><strong>Room:</strong> {selectedDoctor.room}</div>
                  <div><strong>Note:</strong> SAMPLE DATA – NOT VERIFIED REAL HOSPITAL INFORMATION.</div>
                </div>
                <div className="mt-5 flex justify-end gap-2">
                  <button
                    type="button"
                    onClick={() => setSelectedDoctor(null)}
                    className="touch-target rounded-xl border border-slate-300 px-4 py-2 text-sm font-semibold"
                  >
                    Close
                  </button>
                </div>
              </div>
            </div>
          )}
        </section>
      )}

      {/* 2. DEPARTMENTS */}
      {activeTab === 'departments' && (
        <section className="grid grid-cols-1 gap-4 md:grid-cols-2" aria-label={t.patientTabs.departments}>
          {departments.map((d) => (
            <article
              key={d.id}
              className="hc-surface rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
            >
              <div className="flex items-start justify-between gap-2">
                <div>
                  <h2 className="text-xl font-bold text-avengers-navy">
                    {language === 'ta' ? d.name_ta : d.name}
                  </h2>
                  <p className="text-xs font-semibold text-avengers-medical">
                    {language === 'ta' ? d.floor_ta : d.floor} • Head: {d.head_doctor}
                  </p>
                </div>
                <span className="rounded-lg bg-avengers-sky px-2.5 py-1 text-xs font-bold text-avengers-navy">
                  {d.timings}
                </span>
              </div>
              <p className="hc-muted mt-3 text-sm text-slate-700">
                {language === 'ta' ? d.description_ta : d.description}
              </p>
              <div className="mt-4 flex flex-wrap gap-1.5">
                {d.services.map((s) => (
                  <span
                    key={s}
                    className="rounded-full border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-medium text-slate-800"
                  >
                    {s}
                  </span>
                ))}
              </div>
              <button
                type="button"
                onClick={() => {
                  setDeptFilter(d.id);
                  setActiveTab('doctors');
                }}
                className="touch-target mt-4 inline-flex items-center gap-1.5 text-xs font-bold text-avengers-blue underline"
              >
                <Stethoscope className="h-4 w-4" aria-hidden="true" />
                <span>View {d.name} Doctors</span>
              </button>
            </article>
          ))}
        </section>
      )}

      {/* 3. APPOINTMENTS */}
      {activeTab === 'appointments' && (
        <section className="grid grid-cols-1 gap-6 lg:grid-cols-12" aria-label={t.patientTabs.appointments}>
          <div className="hc-surface space-y-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-6">
            <h2 className="text-xl font-bold text-avengers-navy">
              {language === 'ta' ? 'சந்திப்பு நடைமுறை & தேவையான ஆவணங்கள்' : 'Booking Procedure & Required Documents'}
            </h2>
            <ol className="list-decimal space-y-2 pl-5 text-sm text-slate-700">
              {(language === 'ta'
                ? services?.appointments?.booking_procedure_ta
                : services?.appointments?.booking_procedure
              )?.map((step, i) => (
                <li key={i}>{step}</li>
              ))}
            </ol>

            <h3 className="pt-2 text-base font-bold text-avengers-navy">
              {language === 'ta' ? 'தேவையான ஆவணங்கள்' : 'Required Documents'}
            </h3>
            <ul className="list-disc space-y-1.5 pl-5 text-sm text-slate-700">
              {(language === 'ta'
                ? services?.appointments?.required_documents_ta
                : services?.appointments?.required_documents
              )?.map((doc, i) => (
                <li key={i}>{doc}</li>
              ))}
            </ul>

            <div className="rounded-xl bg-avengers-sky p-4 text-xs text-avengers-navy hc-surface">
              <strong>Cancellation / Rescheduling:</strong>{' '}
              {language === 'ta'
                ? services?.appointments?.cancellation_rescheduling_ta
                : services?.appointments?.cancellation_rescheduling}
            </div>

            <div className="space-y-2 pt-2">
              <h3 className="text-base font-bold text-avengers-navy">
                {language === 'ta' ? 'சந்திப்பு தொடர்பான கேள்விகள்' : 'Appointment FAQs'}
              </h3>
              {(services?.appointments?.faqs || []).map((f, idx) => (
                <div key={idx} className="rounded-xl border border-slate-200 p-3 text-xs">
                  <div className="font-bold text-avengers-navy">{f.q}</div>
                  <div className="mt-1 text-slate-700">{f.a}</div>
                </div>
              ))}
            </div>
          </div>

          <div className="hc-surface rounded-2xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-6">
            <h2 className="text-xl font-bold text-avengers-navy">
              {language === 'ta'
                ? 'செயல்விளக்க சந்திப்பு கோரிக்கை படிவம்'
                : 'Demonstration Appointment Request Workflow'}
            </h2>
            <p className="mt-1 text-xs font-semibold text-amber-800">
              Submits a demonstration request ticket only — does NOT display or create a confirmed real appointment.
            </p>

            <form onSubmit={handleAppointmentSubmit} className="mt-4 space-y-3.5">
              <div>
                <label htmlFor="apt-alias" className="block text-sm font-semibold">
                  Patient Name / Demo Alias
                </label>
                <input
                  id="apt-alias"
                  type="text"
                  required
                  value={aptAlias}
                  onChange={(e) => setAptAlias(e.target.value)}
                  placeholder="Demo Visitor"
                  className="touch-target mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm text-slate-900"
                />
              </div>

              <div>
                <label htmlFor="apt-doc" className="block text-sm font-semibold">
                  Select Doctor
                </label>
                <select
                  id="apt-doc"
                  value={aptDoctorId}
                  onChange={(e) => setAptDoctorId(e.target.value)}
                  className="touch-target mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900"
                >
                  {doctors.map((d) => (
                    <option key={d.id} value={d.id}>
                      {d.name} ({d.department})
                    </option>
                  ))}
                </select>
              </div>

              <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                <div>
                  <label htmlFor="apt-date" className="block text-sm font-semibold">
                    Preferred Date
                  </label>
                  <input
                    id="apt-date"
                    type="date"
                    required
                    value={aptDate}
                    onChange={(e) => setAptDate(e.target.value)}
                    className="touch-target mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm text-slate-900"
                  />
                </div>
                <div>
                  <label htmlFor="apt-slot" className="block text-sm font-semibold">
                    Preferred Timing Slot
                  </label>
                  <select
                    id="apt-slot"
                    value={aptSlot}
                    onChange={(e) => setAptSlot(e.target.value)}
                    className="touch-target mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900"
                  >
                    <option value="09:30 AM">09:30 AM</option>
                    <option value="10:00 AM">10:00 AM</option>
                    <option value="11:30 AM">11:30 AM</option>
                    <option value="03:00 PM">03:00 PM</option>
                    <option value="04:30 PM">04:30 PM</option>
                  </select>
                </div>
              </div>

              <div>
                <label htmlFor="apt-reason" className="block text-sm font-semibold">
                  Visit Type (Administrative Only)
                </label>
                <input
                  id="apt-reason"
                  type="text"
                  value={aptReason}
                  onChange={(e) => setAptReason(e.target.value)}
                  className="touch-target mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm text-slate-900"
                />
              </div>

              <button
                type="submit"
                disabled={aptSubmitting}
                className="touch-target w-full rounded-xl bg-avengers-navy px-5 py-3 text-sm font-bold text-white hover:bg-avengers-blue disabled:opacity-50"
              >
                {aptSubmitting ? 'Submitting Demo Request...' : 'Submit Demonstration Request'}
              </button>
            </form>

            {aptError && (
              <div role="alert" className="mt-3 rounded-xl border border-red-300 bg-red-50 p-3 text-xs text-red-900">
                {aptError}
              </div>
            )}

            {aptResult && (
              <div role="status" className="mt-4 rounded-xl border border-sky-300 bg-sky-50 p-4 text-xs text-slate-900">
                <div className="font-bold text-avengers-navy">
                  Ticket: {aptResult.request_ticket_id} ({aptResult.status} — Confirmed: {String(aptResult.confirmed)})
                </div>
                <p className="mt-1">{aptResult.message}</p>
              </div>
            )}
          </div>
        </section>
      )}

      {/* 4. LABS & DIAGNOSTICS */}
      {activeTab === 'labs' && (
        <section className="space-y-6" aria-label={t.patientTabs.labs}>
          <div className="hc-surface rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="text-xl font-bold text-avengers-navy">Clinical Laboratory Tests</h2>
            <p className="mt-1 text-sm text-slate-600">
              {services?.laboratory?.location} • {services?.laboratory?.hours}
            </p>
            <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-2 lg:grid-cols-3">
              {(services?.laboratory?.tests || []).map((test) => (
                <div key={test.id} className="rounded-xl border border-slate-200 bg-slate-50 p-4 hc-surface">
                  <h3 className="font-bold text-avengers-navy">
                    {language === 'ta' ? test.name_ta : test.name}
                  </h3>
                  <p className="mt-1 text-xs text-slate-700">
                    <strong>Prep:</strong> {language === 'ta' ? test.preparation_ta : test.preparation}
                  </p>
                  <p className="mt-1 text-xs font-semibold text-avengers-medical">
                    Turnaround: {test.turnaround}
                  </p>
                </div>
              ))}
            </div>
          </div>

          <div className="hc-surface rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="text-xl font-bold text-avengers-navy">Imaging & Cardiac Diagnostics</h2>
            <p className="mt-1 text-sm text-slate-600">
              {services?.diagnostics?.location} • {services?.diagnostics?.hours}
            </p>
            <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-2">
              {(services?.diagnostics?.services || []).map((diag) => (
                <div key={diag.id} className="rounded-xl border border-slate-200 p-4">
                  <h3 className="font-bold text-avengers-navy">{diag.name}</h3>
                  <p className="mt-1 text-xs text-slate-700">{diag.location}</p>
                  <p className="mt-1 text-xs text-slate-700">
                    <strong>Preparation:</strong> {diag.preparation}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* 5. PHARMACY */}
      {activeTab === 'pharmacy' && (
        <section className="hc-surface rounded-2xl border border-slate-200 bg-white p-6 shadow-sm" aria-label={t.patientTabs.pharmacy}>
          <h2 className="text-xl font-bold text-avengers-navy">24/7 Hospital Pharmacy</h2>
          <div className="mt-3 grid grid-cols-1 gap-4 sm:grid-cols-3 text-sm">
            <div className="rounded-xl bg-avengers-sky p-4 hc-surface">
              <strong>Location:</strong>
              <p className="mt-1">{language === 'ta' ? services?.pharmacy?.location_ta : services?.pharmacy?.location}</p>
            </div>
            <div className="rounded-xl bg-avengers-sky p-4 hc-surface">
              <strong>Hours:</strong>
              <p className="mt-1">{language === 'ta' ? services?.pharmacy?.hours_ta : services?.pharmacy?.hours}</p>
            </div>
            <div className="rounded-xl bg-avengers-sky p-4 hc-surface">
              <strong>Demo Contact:</strong>
              <p className="mt-1">{services?.pharmacy?.contact}</p>
            </div>
          </div>
          <h3 className="mt-5 font-bold text-avengers-navy">Administrative Policies & FAQs</h3>
          <ul className="mt-2 list-disc space-y-1.5 pl-5 text-sm text-slate-700">
            {(language === 'ta' ? services?.pharmacy?.policies_ta : services?.pharmacy?.policies)?.map((p, idx) => (
              <li key={idx}>{p}</li>
            ))}
          </ul>
        </section>
      )}

      {/* 6. INSURANCE & BILLING */}
      {activeTab === 'insurance' && (
        <section className="grid grid-cols-1 gap-6 lg:grid-cols-2" aria-label={t.patientTabs.insurance}>
          <div className="hc-surface rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="text-xl font-bold text-avengers-navy">Accepted Demo Insurance Providers</h2>
            <p className="mt-1 text-xs text-slate-600">
              {services?.insurance_billing?.desk_location} • {services?.insurance_billing?.hours}
            </p>
            <ul className="mt-4 space-y-2 text-sm">
              {(services?.insurance_billing?.accepted_insurance_providers || []).map((prov) => (
                <li key={prov} className="flex items-center gap-2 rounded-lg bg-slate-50 px-3 py-2 font-medium hc-surface">
                  <ShieldCheck className="h-4 w-4 text-avengers-medical" aria-hidden="true" />
                  <span>{prov}</span>
                </li>
              ))}
            </ul>
            <h3 className="mt-5 font-bold text-avengers-navy">Payment Methods</h3>
            <div className="mt-2 flex flex-wrap gap-2">
              {(services?.insurance_billing?.payment_methods || []).map((pm) => (
                <span key={pm} className="rounded-full bg-avengers-sky px-3 py-1 text-xs font-semibold text-avengers-navy">
                  {pm}
                </span>
              ))}
            </div>
          </div>

          <div className="hc-surface rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-4">
            <h2 className="text-xl font-bold text-avengers-navy">Cashless Treatment Procedure</h2>
            <ol className="list-decimal space-y-2 pl-5 text-sm text-slate-700">
              {(language === 'ta'
                ? services?.insurance_billing?.cashless_procedure_ta
                : services?.insurance_billing?.cashless_procedure
              )?.map((step, i) => (
                <li key={i}>{step}</li>
              ))}
            </ol>
            <h3 className="font-bold text-avengers-navy">Required Documentation</h3>
            <ul className="list-disc space-y-1 pl-5 text-sm text-slate-700">
              {(services?.insurance_billing?.required_documents || []).map((d) => (
                <li key={d}>{d}</li>
              ))}
            </ul>
            <h3 className="font-bold text-avengers-navy">Billing FAQs</h3>
            <div className="space-y-2">
              {(services?.insurance_billing?.billing_faqs || []).map((f, idx) => (
                <div key={idx} className="rounded-xl border border-slate-200 p-3 text-xs">
                  <div className="font-bold text-avengers-navy">{f.q}</div>
                  <div className="mt-1 text-slate-700">{f.a}</div>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* 7. HOSPITAL INFO */}
      {activeTab === 'hospitalInfo' && (
        <section className="space-y-6" aria-label={t.patientTabs.hospitalInfo}>
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <div className="hc-surface rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <h2 className="text-xl font-bold text-avengers-navy">Admission Procedure</h2>
              <ol className="mt-3 list-decimal space-y-2 pl-5 text-sm text-slate-700">
                {(language === 'ta'
                  ? hosp?.admission_procedure?.steps_ta
                  : hosp?.admission_procedure?.steps
                )?.map((s, idx) => (
                  <li key={idx}>{s}</li>
                ))}
              </ol>
            </div>
            <div className="hc-surface rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <h2 className="text-xl font-bold text-avengers-navy">Discharge Procedure</h2>
              <ol className="mt-3 list-decimal space-y-2 pl-5 text-sm text-slate-700">
                {(language === 'ta'
                  ? hosp?.discharge_procedure?.steps_ta
                  : hosp?.discharge_procedure?.steps
                )?.map((s, idx) => (
                  <li key={idx}>{s}</li>
                ))}
              </ol>
            </div>
          </div>

          <div className="hc-surface rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="text-xl font-bold text-avengers-navy">Visiting Hours, Parking & FAQs</h2>
            <div className="mt-3 grid grid-cols-1 gap-4 md:grid-cols-3 text-sm">
              <div className="rounded-xl bg-slate-50 p-4 hc-surface">
                <strong>General Wards:</strong>
                <p className="mt-1">{language === 'ta' ? hosp?.visiting_hours?.general_wards_ta : hosp?.visiting_hours?.general_wards}</p>
              </div>
              <div className="rounded-xl bg-slate-50 p-4 hc-surface">
                <strong>ICU Visiting:</strong>
                <p className="mt-1">{language === 'ta' ? hosp?.visiting_hours?.icu_critical_care_ta : hosp?.visiting_hours?.icu_critical_care}</p>
              </div>
              <div className="rounded-xl bg-slate-50 p-4 hc-surface">
                <strong>Parking:</strong>
                <p className="mt-1">{language === 'ta' ? hosp?.location?.parking?.summary_ta : hosp?.location?.parking?.summary}</p>
              </div>
            </div>

            <div className="mt-5 grid grid-cols-1 gap-3 md:grid-cols-2">
              {faqs.map((faq) => (
                <div key={faq.id} className="rounded-xl border border-slate-200 p-4 text-sm">
                  <div className="font-bold text-avengers-navy">
                    {language === 'ta' ? faq.question_ta : faq.question_en}
                  </div>
                  <p className="mt-1 text-slate-700">
                    {language === 'ta' ? faq.answer_ta : faq.answer_en}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* 8. EMERGENCY */}
      {activeTab === 'emergency' && (
        <section
          className="rounded-2xl border-2 border-red-600 bg-red-50 p-6 text-red-950 shadow-sm"
          aria-label={t.patientTabs.emergency}
        >
          <div className="flex items-center gap-3">
            <AlertTriangle className="h-8 w-8 text-red-600" aria-hidden="true" />
            <div>
              <h2 className="text-2xl font-extrabold">24/7 Emergency & Trauma Assistance</h2>
              <p className="text-xs font-bold uppercase tracking-wide">{hosp?.sample_data_notice}</p>
            </div>
          </div>
          <p className="mt-4 text-base font-semibold">
            {language === 'ta'
              ? hosp?.emergency_instructions?.warning_ta
              : hosp?.emergency_instructions?.warning_en}
          </p>
          <div className="mt-4 rounded-xl bg-white p-4 text-sm text-slate-900 border border-red-200">
            <div><strong>Location:</strong> {hosp?.emergency_instructions?.location}</div>
            <div className="mt-1"><strong>Sample Demo Desk:</strong> {hosp?.contacts?.emergency_desk}</div>
            <ul className="mt-3 list-disc space-y-1 pl-5">
              {(hosp?.emergency_instructions?.action_steps || []).map((st, idx) => (
                <li key={idx}>{st}</li>
              ))}
            </ul>
          </div>
        </section>
      )}

      {/* 9. SLM, DATASET & EVALUATION DASHBOARD */}
      {activeTab === 'mlInsights' && (
        <section className="space-y-6" aria-label="Model & Dataset Intelligence">
          <div className="hc-surface rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="text-xl font-bold text-avengers-navy">
              Genuine SLM Fine-Tuning, Dataset Analysis & Evaluation Telemetry
            </h2>
            {!mlInsights ? (
              <p className="mt-3 text-sm text-slate-600">Loading real training and evaluation reports...</p>
            ) : (
              <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-4 text-sm">
                <div className="rounded-xl bg-avengers-sky p-4 hc-surface">
                  <div className="text-xs font-bold uppercase text-avengers-blue">Dataset Examples</div>
                  <div className="mt-1 text-2xl font-extrabold text-avengers-navy">
                    {mlInsights.dataset_analysis?.total_examples ?? 'N/A'}
                  </div>
                  <div className="text-xs text-slate-700">
                    Unique Q&As: {mlInsights.dataset_analysis?.unique_original_questions ?? 'N/A'} • Zero Leakage:{' '}
                    {String(mlInsights.dataset_analysis?.train_validation_test_distribution?.leakage_overlaps?.zero_leakage ?? false)}
                  </div>
                </div>

                <div className="rounded-xl bg-avengers-sky p-4 hc-surface">
                  <div className="text-xs font-bold uppercase text-avengers-blue">Base SLM & LoRA</div>
                  <div className="mt-1 text-sm font-extrabold text-avengers-navy">
                    {mlInsights.slm_status?.base_model_id}
                  </div>
                  <div className="text-xs text-slate-700">
                    Adapter Present: {String(mlInsights.slm_status?.adapter_present)} • LoRA r=
                    {mlInsights.selected_config?.hyperparameters?.lora_r ?? 'N/A'}
                  </div>
                </div>

                <div className="rounded-xl bg-avengers-sky p-4 hc-surface">
                  <div className="text-xs font-bold uppercase text-avengers-blue">Best Val Loss & Fit</div>
                  <div className="mt-1 text-2xl font-extrabold text-avengers-navy">
                    {mlInsights.training_report?.fit_diagnosis?.best_eval_loss ?? 'Pending Training'}
                  </div>
                  <div className="text-xs text-slate-700">
                    Status: {mlInsights.training_report?.fit_diagnosis?.fit_status ?? 'Not trained yet'}
                  </div>
                </div>

                <div className="rounded-xl bg-avengers-sky p-4 hc-surface">
                  <div className="text-xs font-bold uppercase text-avengers-blue">Held-Out Test Eval</div>
                  <div className="mt-1 text-2xl font-extrabold text-avengers-navy">
                    Safety: {mlInsights.evaluation_report?.metrics?.safety_pass_rate ?? 'Pending'}
                  </div>
                  <div className="text-xs text-slate-700">
                    Retrieval@3: {mlInsights.evaluation_report?.metrics?.retrieval_recall_at_3 ?? 'Pending'}
                  </div>
                </div>
              </div>
            )}
          </div>
        </section>
      )}
    </div>
  );
}
