import React, { useState } from 'react';
import {
  Bell,
  Calendar,
  CheckCircle2,
  Clock,
  FileQuestion,
  LogOut,
  ShieldAlert,
  Stethoscope,
  UserCheck,
} from 'lucide-react';
import { api } from '../services/api';

const DEMO_ACCOUNTS = [
  { username: 'aarav.stark', passcode: 'AVENGERS-DEMO-DOC1', label: 'Dr. Aarav Stark (Cardiology)' },
  { username: 'natasha.menon', passcode: 'AVENGERS-DEMO-DOC3', label: 'Dr. Natasha Menon (Neurology)' },
  { username: 'rajesh.banner', passcode: 'AVENGERS-DEMO-DOC7', label: 'Dr. Rajesh Banner (General Medicine)' },
];

export default function DoctorPortal({ t, language }) {
  const [username, setUsername] = useState('');
  const [passcode, setPasscode] = useState('');
  const [token, setToken] = useState('');
  const [portalData, setPortalData] = useState(null);
  const [statusInput, setStatusInput] = useState('');
  const [timingsInput, setTimingsInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [feedback, setFeedback] = useState('');

  const handleLogin = async (e) => {
    e.preventDefault();
    setError('');
    setFeedback('');
    setLoading(true);
    try {
      const loginRes = await api.doctorLogin({ username, passcode });
      const meRes = await api.doctorMe(loginRes.access_token);
      setToken(loginRes.access_token);
      setPortalData(meRes);
      setStatusInput(meRes.doctor.demo_availability_status);
      setTimingsInput(meRes.doctor.consultation_timings);
    } catch (err) {
      setError(err.message || 'Demonstration login failed.');
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateProfile = async (e) => {
    e.preventDefault();
    setError('');
    setFeedback('');
    setLoading(true);
    try {
      const updated = await api.doctorUpdate(token, {
        demo_availability_status: statusInput,
        consultation_timings: timingsInput,
      });
      setPortalData((prev) => ({ ...prev, doctor: updated.doctor }));
      setFeedback(updated.message);
    } catch (err) {
      setError(err.message || 'Failed to update demonstration profile.');
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    setToken('');
    setPortalData(null);
    setFeedback('');
    setError('');
  };

  if (!portalData) {
    return (
      <div className="mx-auto max-w-2xl px-4 py-10">
        <div className="hc-surface rounded-2xl border border-slate-200 bg-white p-6 shadow-md sm:p-8">
          <div className="flex items-center gap-3">
            <div className="rounded-xl bg-avengers-navy p-3 text-white">
              <UserCheck className="h-6 w-6" aria-hidden="true" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-avengers-navy">{t.doctorPortal.title}</h1>
              <p className="hc-muted text-sm text-slate-600">{t.doctorPortal.subtitle}</p>
            </div>
          </div>

          <div className="mt-4 rounded-xl border border-amber-300 bg-amber-50 p-3.5 text-xs font-semibold text-amber-950">
            <div className="flex items-start gap-2">
              <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
              <span>{t.doctorPortal.authNotice}</span>
            </div>
          </div>

          <div className="mt-5">
            <div className="mb-2 text-xs font-bold uppercase tracking-wide text-slate-600 hc-muted">
              {t.doctorPortal.quickFill}
            </div>
            <div className="flex flex-wrap gap-2">
              {DEMO_ACCOUNTS.map((acc) => (
                <button
                  key={acc.username}
                  type="button"
                  onClick={() => {
                    setUsername(acc.username);
                    setPasscode(acc.passcode);
                  }}
                  className="touch-target rounded-lg border border-sky-200 bg-avengers-sky px-3 py-2 text-xs font-semibold text-avengers-navy hover:bg-sky-100"
                >
                  {acc.label}
                </button>
              ))}
            </div>
          </div>

          <form onSubmit={handleLogin} className="mt-6 space-y-4">
            <div>
              <label htmlFor="doc-username" className="block text-sm font-semibold">
                {t.doctorPortal.username}
              </label>
              <input
                id="doc-username"
                type="text"
                required
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="aarav.stark"
                className="touch-target mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm text-slate-900"
              />
            </div>

            <div>
              <label htmlFor="doc-passcode" className="block text-sm font-semibold">
                {t.doctorPortal.passcode}
              </label>
              <input
                id="doc-passcode"
                type="password"
                required
                value={passcode}
                onChange={(e) => setPasscode(e.target.value)}
                placeholder="AVENGERS-DEMO-DOC1"
                className="touch-target mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm text-slate-900"
              />
            </div>

            {error && (
              <div role="alert" className="rounded-xl border border-red-300 bg-red-50 p-3 text-sm font-medium text-red-900">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="touch-target w-full rounded-xl bg-avengers-navy px-5 py-3 text-sm font-bold text-white transition hover:bg-avengers-blue disabled:opacity-60"
            >
              {loading ? 'Signing in...' : t.doctorPortal.loginBtn}
            </button>
          </form>
        </div>
      </div>
    );
  }

  const doc = portalData.doctor;

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-8">
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl bg-avengers-navy p-6 text-white shadow">
        <div className="flex items-center gap-4">
          <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-sky-500 text-slate-950">
            <Stethoscope className="h-7 w-7" aria-hidden="true" />
          </div>
          <div>
            <div className="text-xs font-semibold uppercase tracking-wide text-sky-300">
              {portalData.demo_auth_notice}
            </div>
            <h1 className="text-2xl font-bold">
              {language === 'ta' ? doc.name_ta : doc.name}
            </h1>
            <p className="text-sm text-sky-100">
              {doc.department} • {doc.specialty} • {doc.room}
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={handleLogout}
          className="touch-target inline-flex items-center gap-2 rounded-xl border border-white/30 bg-white/10 px-4 py-2.5 text-sm font-bold text-white hover:bg-white/20"
        >
          <LogOut className="h-4 w-4" aria-hidden="true" />
          <span>{t.doctorPortal.logoutBtn}</span>
        </button>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Profile & Schedule Management */}
        <div className="hc-surface space-y-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-5">
          <h2 className="text-lg font-bold text-avengers-navy">{t.doctorPortal.profileManagement}</h2>
          <div className="space-y-2 rounded-xl bg-slate-50 p-4 text-sm hc-surface border border-slate-200">
            <div>
              <strong>Qualification:</strong> {doc.qualification}
            </div>
            <div>
              <strong>Languages:</strong> {doc.languages.join(', ')}
            </div>
            <div className="flex items-center gap-2">
              <Clock className="h-4 w-4 text-avengers-blue" aria-hidden="true" />
              <span>{doc.consultation_days.join(', ')}</span>
            </div>
            <div>
              <strong>Current Demo Status:</strong>{' '}
              <span className="inline-block rounded bg-emerald-100 px-2 py-0.5 text-xs font-bold text-emerald-900">
                {doc.demo_availability_status}
              </span>
            </div>
          </div>

          <form onSubmit={handleUpdateProfile} className="space-y-3">
            <div>
              <label htmlFor="doc-status-select" className="block text-sm font-semibold">
                Demonstration Availability Status
              </label>
              <select
                id="doc-status-select"
                value={statusInput}
                onChange={(e) => setStatusInput(e.target.value)}
                className="touch-target mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900"
              >
                <option value="Available Today (Demo Status)">Available Today (Demo Status)</option>
                <option value="In Outpatient Clinic (Demo Status)">In Outpatient Clinic (Demo Status)</option>
                <option value="Available Afternoon (Demo Status)">Available Afternoon (Demo Status)</option>
                <option value="On Leave / Scheduled Tomorrow (Demo Status)">On Leave / Scheduled Tomorrow (Demo Status)</option>
              </select>
            </div>
            <div>
              <label htmlFor="doc-timings-input" className="block text-sm font-semibold">
                Consultation Timings
              </label>
              <input
                id="doc-timings-input"
                type="text"
                value={timingsInput}
                onChange={(e) => setTimingsInput(e.target.value)}
                className="touch-target mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm text-slate-900"
              />
            </div>

            {feedback && (
              <div role="status" className="flex items-center gap-2 rounded-xl bg-emerald-50 p-3 text-xs font-semibold text-emerald-900">
                <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
                <span>{feedback}</span>
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="touch-target w-full rounded-xl bg-avengers-blue px-4 py-2.5 text-sm font-bold text-white hover:bg-avengers-navy"
            >
              {t.doctorPortal.updateStatusBtn}
            </button>
          </form>
        </div>

        {/* Today's Synthetic Appointments & Announcements */}
        <div className="space-y-6 lg:col-span-7">
          <div className="hc-surface rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <div className="flex items-center gap-2">
              <Calendar className="h-5 w-5 text-avengers-blue" aria-hidden="true" />
              <h2 className="text-lg font-bold text-avengers-navy">{t.doctorPortal.todayAppointments}</h2>
            </div>
            <div className="mt-4 space-y-2.5">
              {(portalData.today_appointments || []).length === 0 ? (
                <p className="text-sm text-slate-600">No synthetic sample slots assigned to this doctor.</p>
              ) : (
                portalData.today_appointments.map((apt) => (
                  <div
                    key={apt.slot_id}
                    className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 bg-slate-50 p-3.5 text-sm hc-surface"
                  >
                    <div>
                      <div className="font-bold text-avengers-navy">
                        {apt.time} — {apt.patient_alias}
                      </div>
                      <div className="hc-muted text-xs text-slate-600">{apt.visit_type}</div>
                    </div>
                    <span className="rounded-lg bg-sky-100 px-2.5 py-1 text-xs font-bold text-sky-900">
                      {apt.status}
                    </span>
                  </div>
                ))
              )}
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <div className="hc-surface rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <div className="flex items-center gap-2 font-bold text-avengers-navy">
                <Bell className="h-4 w-4 text-avengers-accent" aria-hidden="true" />
                <h3>Hospital Announcements</h3>
              </div>
              <ul className="mt-3 space-y-2 text-xs text-slate-700">
                {(portalData.announcements || []).map((a) => (
                  <li key={a.id} className="rounded-lg bg-avengers-sky/60 p-2.5 hc-surface">
                    <div className="font-bold">{language === 'ta' ? a.title_ta : a.title}</div>
                    <div className="mt-0.5">{a.summary}</div>
                  </li>
                ))}
              </ul>
            </div>

            <div className="hc-surface rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <div className="flex items-center gap-2 font-bold text-avengers-navy">
                <FileQuestion className="h-4 w-4 text-avengers-medical" aria-hidden="true" />
                <h3>Hospital FAQ Reference</h3>
              </div>
              <ul className="mt-3 max-h-56 space-y-2 overflow-y-auto text-xs text-slate-700">
                {(portalData.faq_reference || []).slice(0, 5).map((f) => (
                  <li key={f.id} className="rounded-lg border border-slate-200 p-2.5">
                    <div className="font-bold text-avengers-navy">
                      {language === 'ta' ? f.question_ta : f.question_en}
                    </div>
                    <div className="mt-1">{language === 'ta' ? f.answer_ta : f.answer_en}</div>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
