import React, { useEffect, useRef, useState } from 'react';
import {
  AlertTriangle,
  Bot,
  Loader2,
  Mic,
  MicOff,
  Send,
  ShieldCheck,
  Trash2,
  User,
  Volume2,
  VolumeX,
  X,
} from 'lucide-react';
import { api } from '../services/api';

export default function Chatbot({ t, language, isOpen, onClose, embedded = false }) {
  const [messages, setMessages] = useState([
    {
      id: 'welcome',
      role: 'assistant',
      content: t.chat.welcome,
      classification: 'administrative',
      emergency_banner: false,
      sources: [],
    },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [listening, setListening] = useState(false);
  const [speakingId, setSpeakingId] = useState(null);
  const endRef = useRef(null);
  const recognitionRef = useRef(null);

  useEffect(() => {
    setMessages((prev) => {
      if (prev.length === 1 && prev[0].id === 'welcome') {
        return [{ ...prev[0], content: t.chat.welcome }];
      }
      return prev;
    });
  }, [t.chat.welcome]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const stopSpeech = () => {
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    setSpeakingId(null);
  };

  const handleReadAloud = (msg) => {
    if (typeof window === 'undefined' || !('speechSynthesis' in window)) {
      setError('Text-to-speech is not supported in this browser.');
      return;
    }
    if (speakingId === msg.id) {
      stopSpeech();
      return;
    }
    stopSpeech();
    const utter = new SpeechSynthesisUtterance(msg.content);
    utter.lang = /[\u0B80-\u0BFF]/.test(msg.content) ? 'ta-IN' : 'en-IN';
    utter.onend = () => setSpeakingId(null);
    utter.onerror = () => setSpeakingId(null);
    setSpeakingId(msg.id);
    window.speechSynthesis.speak(utter);
  };

  const handleVoiceToggle = () => {
    if (listening && recognitionRef.current) {
      recognitionRef.current.stop();
      setListening(false);
      return;
    }
    const SpeechRec =
      typeof window !== 'undefined' &&
      (window.SpeechRecognition || window.webkitSpeechRecognition);
    if (!SpeechRec) {
      setError('Voice input is not supported in this browser. Please type your question.');
      return;
    }
    setError('');
    const rec = new SpeechRec();
    rec.lang = language === 'ta' ? 'ta-IN' : 'en-IN';
    rec.interimResults = false;
    rec.maxAlternatives = 1;
    rec.onresult = (event) => {
      const transcript = event.results?.[0]?.[0]?.transcript || '';
      if (transcript) {
        setInput((prev) => (prev ? `${prev} ${transcript}` : transcript));
      }
    };
    rec.onerror = () => {
      setListening(false);
    };
    rec.onend = () => {
      setListening(false);
    };
    recognitionRef.current = rec;
    setListening(true);
    rec.start();
  };

  const sendMessage = async (textOverride) => {
    const query = (textOverride ?? input).trim();
    if (!query || loading) return;
    setError('');
    const userMsg = {
      id: `u-${Date.now()}`,
      role: 'user',
      content: query,
    };
    const nextMessages = [...messages, userMsg];
    setMessages(nextMessages);
    if (textOverride === undefined) setInput('');
    setLoading(true);

    try {
      const historyPayload = nextMessages
        .filter((m) => m.id !== 'welcome')
        .slice(-6)
        .map((m) => ({ role: m.role, content: m.content }));

      const res = await api.sendChat({
        message: query,
        language,
        history: historyPayload.slice(0, -1),
        use_slm: true,
      });

      setMessages((prev) => [
        ...prev,
        {
          id: `a-${Date.now()}`,
          role: 'assistant',
          content: res.reply,
          classification: res.classification,
          emergency_banner: res.emergency_banner,
          inference_mode: res.inference_mode,
          sources: res.sources || [],
          latency_ms: res.latency_ms,
        },
      ]);
    } catch (err) {
      setError(err.message || 'Unable to reach Avengers Hospital AI backend.');
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    stopSpeech();
    setError('');
    setMessages([
      {
        id: 'welcome',
        role: 'assistant',
        content: t.chat.welcome,
        classification: 'administrative',
        emergency_banner: false,
        sources: [],
      },
    ]);
  };

  if (!embedded && !isOpen) return null;

  const containerClass = embedded
    ? 'hc-surface flex h-[640px] flex-col rounded-2xl border border-slate-200 bg-white shadow-lg'
    : 'hc-surface fixed bottom-4 right-4 z-50 flex h-[600px] w-[calc(100vw-2rem)] max-w-md flex-col rounded-2xl border border-slate-300 bg-white shadow-2xl';

  return (
    <section className={containerClass} aria-label={t.chat.title}>
      {/* Chat Header */}
      <div className="flex items-center justify-between rounded-t-2xl bg-avengers-navy px-4 py-3 text-white">
        <div className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-full bg-sky-500 text-slate-950">
            <Bot className="h-5 w-5" aria-hidden="true" />
          </div>
          <div>
            <h2 className="text-sm font-bold leading-tight">{t.chat.title}</h2>
            <p className="text-[11px] text-sky-200">{t.chat.subtitle}</p>
          </div>
        </div>
        <div className="flex items-center gap-1">
          <button
            type="button"
            onClick={handleClear}
            className="touch-target inline-flex items-center gap-1 rounded-lg px-2.5 py-1.5 text-xs font-medium text-sky-100 hover:bg-white/10"
            aria-label={t.chat.clear}
            title={t.chat.clear}
          >
            <Trash2 className="h-4 w-4" aria-hidden="true" />
            <span className="hidden sm:inline">{t.chat.clear}</span>
          </button>
          {!embedded && (
            <button
              type="button"
              onClick={onClose}
              className="touch-target inline-flex items-center justify-center rounded-lg p-1.5 text-white hover:bg-white/15"
              aria-label="Close chat assistant"
            >
              <X className="h-5 w-5" aria-hidden="true" />
            </button>
          )}
        </div>
      </div>

      {/* Administrative Safety Strip */}
      <div className="border-b border-sky-100 bg-sky-50 px-4 py-1.5 text-xs font-medium text-sky-950 hc-surface">
        {t.chat.adminNotice}
      </div>

      {/* Messages */}
      <div
        role="log"
        aria-live="polite"
        aria-relevant="additions"
        className="flex-1 space-y-3 overflow-y-auto p-4"
      >
        {messages.map((msg) => {
          const isUser = msg.role === 'user';
          return (
            <div key={msg.id} className={`flex flex-col ${isUser ? 'items-end' : 'items-start'}`}>
              <div
                className={`max-w-[88%] rounded-2xl px-4 py-3 text-sm leading-relaxed shadow-sm ${
                  msg.emergency_banner
                    ? 'border-2 border-red-600 bg-red-50 text-red-950'
                    : isUser
                    ? 'bg-avengers-blue text-white'
                    : 'border border-slate-200 bg-slate-50 text-slate-900 hc-surface'
                }`}
              >
                <div className="mb-1 flex items-center justify-between gap-3 text-[11px] font-bold opacity-80">
                  <span className="inline-flex items-center gap-1">
                    {isUser ? (
                      <User className="h-3.5 w-3.5" aria-hidden="true" />
                    ) : msg.emergency_banner ? (
                      <AlertTriangle className="h-3.5 w-3.5 text-red-600" aria-hidden="true" />
                    ) : (
                      <ShieldCheck className="h-3.5 w-3.5 text-avengers-medical" aria-hidden="true" />
                    )}
                    <span>
                      {isUser
                        ? 'You'
                        : msg.emergency_banner
                        ? 'EMERGENCY SAFETY ALERT'
                        : 'Avengers Assistant'}
                    </span>
                  </span>

                  {!isUser && (
                    <button
                      type="button"
                      onClick={() => handleReadAloud(msg)}
                      className="inline-flex items-center gap-1 rounded px-1.5 py-0.5 text-[11px] font-semibold underline hover:opacity-100"
                      aria-label={speakingId === msg.id ? t.chat.stopReading : t.chat.readAloud}
                    >
                      {speakingId === msg.id ? (
                        <>
                          <VolumeX className="h-3.5 w-3.5" aria-hidden="true" />
                          <span>{t.chat.stopReading}</span>
                        </>
                      ) : (
                        <>
                          <Volume2 className="h-3.5 w-3.5" aria-hidden="true" />
                          <span>{t.chat.readAloud}</span>
                        </>
                      )}
                    </button>
                  )}
                </div>

                <p className="whitespace-pre-line">{msg.content}</p>

                {!isUser && msg.sources && msg.sources.length > 0 && (
                  <div className="mt-2 flex flex-wrap gap-1.5 border-t border-slate-200/80 pt-2 text-[10px]">
                    {msg.sources.map((s) => (
                      <span
                        key={`${msg.id}-${s.doc_id}`}
                        className="rounded-md bg-sky-100 px-2 py-0.5 font-semibold text-sky-900"
                      >
                        Source: {s.source_id}
                      </span>
                    ))}
                    {msg.inference_mode && (
                      <span className="rounded-md bg-slate-200 px-2 py-0.5 font-medium text-slate-700">
                        {msg.inference_mode}
                      </span>
                    )}
                  </div>
                )}
              </div>
            </div>
          );
        })}

        {loading && (
          <div className="flex items-center gap-2 text-sm font-medium text-avengers-blue">
            <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
            <span>{language === 'ta' ? 'பதில் தயாராகிறது...' : 'Generating grounded response...'}</span>
          </div>
        )}

        {error && (
          <div role="alert" className="rounded-xl border border-red-300 bg-red-50 p-3 text-xs font-medium text-red-900">
            {error}
          </div>
        )}
        <div ref={endRef} />
      </div>

      {/* Suggested Questions */}
      <div className="border-t border-slate-200 bg-slate-50 px-3 py-2 hc-surface">
        <div className="mb-1.5 text-[11px] font-bold uppercase tracking-wide text-slate-600 hc-muted">
          {t.chat.suggestedTitle}
        </div>
        <div className="flex gap-1.5 overflow-x-auto pb-1">
          {t.chat.suggested.map((q) => (
            <button
              key={q}
              type="button"
              onClick={() => sendMessage(q)}
              className="shrink-0 rounded-full border border-sky-200 bg-white px-3 py-1.5 text-xs font-medium text-avengers-navy transition hover:border-avengers-blue hover:bg-avengers-sky"
            >
              {q}
            </button>
          ))}
        </div>
      </div>

      {/* Input Bar */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          sendMessage();
        }}
        className="flex items-center gap-2 border-t border-slate-200 p-3"
      >
        <button
          type="button"
          onClick={handleVoiceToggle}
          className={`touch-target inline-flex items-center justify-center rounded-xl border px-3 py-2 transition ${
            listening
              ? 'border-red-600 bg-red-600 text-white'
              : 'border-slate-300 bg-slate-50 text-slate-800 hover:bg-slate-100'
          }`}
          aria-label={listening ? t.chat.voiceStop : t.chat.voiceStart}
          title={listening ? t.chat.voiceStop : t.chat.voiceStart}
        >
          {listening ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4" />}
        </button>

        <label htmlFor="chat-input" className="sr-only">
          {t.chat.placeholder}
        </label>
        <input
          id="chat-input"
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder={t.chat.placeholder}
          className="touch-target flex-1 rounded-xl border border-slate-300 bg-white px-3.5 py-2 text-sm text-slate-900 placeholder:text-slate-400"
        />

        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="touch-target inline-flex items-center gap-1.5 rounded-xl bg-avengers-blue px-4 py-2 text-sm font-bold text-white transition hover:bg-avengers-navy disabled:opacity-50"
          aria-label={t.chat.send}
        >
          <Send className="h-4 w-4" aria-hidden="true" />
          <span className="hidden sm:inline">{t.chat.send}</span>
        </button>
      </form>
    </section>
  );
}
