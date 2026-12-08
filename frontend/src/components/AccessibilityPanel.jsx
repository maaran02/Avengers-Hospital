import React, { useEffect } from 'react';
import { Accessibility, Eye, Keyboard, Minus, Plus, RotateCcw, Sparkles, Volume2, X } from 'lucide-react';

export default function AccessibilityPanel({
  isOpen,
  onClose,
  t,
  fontScale,
  setFontScale,
  highContrast,
  setHighContrast,
  reduceMotion,
  setReduceMotion,
}) {
  useEffect(() => {
    if (!isOpen) return;
    const onKey = (e) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="a11y-dialog-title"
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/70 p-4"
    >
      <div className="hc-surface w-full max-w-lg rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl">
        <div className="flex items-center justify-between border-b border-slate-200 pb-3">
          <div className="flex items-center gap-2">
            <Accessibility className="h-6 w-6 text-avengers-blue" aria-hidden="true" />
            <h2 id="a11y-dialog-title" className="text-lg font-bold text-avengers-navy">
              {t.a11y.title}
            </h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="touch-target inline-flex items-center justify-center rounded-lg border border-slate-300 px-3 py-2 text-sm font-semibold hover:bg-slate-100"
            aria-label={t.a11y.close}
          >
            <X className="h-4 w-4" aria-hidden="true" />
          </button>
        </div>

        <div className="mt-5 space-y-5">
          {/* Font size */}
          <div className="rounded-xl border border-slate-200 p-4">
            <div className="mb-2 flex items-center justify-between">
              <span className="font-semibold">Text Scale: {Math.round(fontScale * 100)}%</span>
            </div>
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => setFontScale((s) => Math.max(0.85, +(s - 0.1).toFixed(2)))}
                className="touch-target inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-slate-50 px-3 py-2 text-sm font-medium text-slate-900 hover:bg-slate-100"
              >
                <Minus className="h-4 w-4" aria-hidden="true" />
                <span>{t.a11y.decreaseFont}</span>
              </button>
              <button
                type="button"
                onClick={() => setFontScale((s) => Math.min(1.4, +(s + 0.1).toFixed(2)))}
                className="touch-target inline-flex items-center gap-1.5 rounded-lg border border-sky-600 bg-sky-600 px-3 py-2 text-sm font-medium text-white hover:bg-sky-700"
              >
                <Plus className="h-4 w-4" aria-hidden="true" />
                <span>{t.a11y.increaseFont}</span>
              </button>
              <button
                type="button"
                onClick={() => setFontScale(1)}
                className="touch-target inline-flex items-center gap-1.5 rounded-lg border border-slate-300 px-3 py-2 text-sm font-medium hover:bg-slate-100"
              >
                <RotateCcw className="h-4 w-4" aria-hidden="true" />
                <span>{t.a11y.resetFont}</span>
              </button>
            </div>
          </div>

          {/* Toggles */}
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <button
              type="button"
              role="switch"
              aria-checked={highContrast}
              onClick={() => setHighContrast((v) => !v)}
              className={`touch-target flex items-center justify-between rounded-xl border p-3.5 text-left font-medium transition ${
                highContrast
                  ? 'border-yellow-400 bg-slate-900 text-yellow-300'
                  : 'border-slate-300 bg-slate-50 text-slate-900 hover:bg-slate-100'
              }`}
            >
              <span className="flex items-center gap-2">
                <Eye className="h-5 w-5" aria-hidden="true" />
                <span>{t.a11y.highContrast}</span>
              </span>
              <span className="rounded px-2 py-0.5 text-xs font-bold uppercase">
                {highContrast ? 'ON' : 'OFF'}
              </span>
            </button>

            <button
              type="button"
              role="switch"
              aria-checked={reduceMotion}
              onClick={() => setReduceMotion((v) => !v)}
              className={`touch-target flex items-center justify-between rounded-xl border p-3.5 text-left font-medium transition ${
                reduceMotion
                  ? 'border-sky-600 bg-sky-900 text-white'
                  : 'border-slate-300 bg-slate-50 text-slate-900 hover:bg-slate-100'
              }`}
            >
              <span className="flex items-center gap-2">
                <Sparkles className="h-5 w-5" aria-hidden="true" />
                <span>{t.a11y.reduceMotion}</span>
              </span>
              <span className="rounded px-2 py-0.5 text-xs font-bold uppercase">
                {reduceMotion ? 'ON' : 'OFF'}
              </span>
            </button>
          </div>

          {/* Screen-reader & Keyboard Guidance */}
          <div className="space-y-3 rounded-xl bg-sky-50 p-4 text-sm text-slate-800 hc-surface border border-sky-200">
            <div className="flex items-start gap-2">
              <Volume2 className="mt-0.5 h-5 w-5 shrink-0 text-avengers-medical" aria-hidden="true" />
              <div>
                <div className="font-bold">{t.a11y.screenReaderTitle}</div>
                <p className="hc-muted mt-0.5">{t.a11y.screenReaderText}</p>
              </div>
            </div>
            <div className="flex items-start gap-2">
              <Keyboard className="mt-0.5 h-5 w-5 shrink-0 text-avengers-medical" aria-hidden="true" />
              <div>
                <div className="font-bold">{t.a11y.keyboardTitle}</div>
                <p className="hc-muted mt-0.5">{t.a11y.keyboardText}</p>
              </div>
            </div>
          </div>
        </div>

        <div className="mt-5 flex justify-end">
          <button
            type="button"
            onClick={onClose}
            className="touch-target rounded-xl bg-avengers-navy px-5 py-2.5 text-sm font-semibold text-white hover:bg-avengers-blue"
          >
            {t.a11y.close}
          </button>
        </div>
      </div>
    </div>
  );
}
