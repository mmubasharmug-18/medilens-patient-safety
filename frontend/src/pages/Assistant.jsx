import { motion } from "framer-motion";
import { Bot, Check, Loader2, MessageSquarePlus, Mic, OctagonAlert, Pencil, Phone, SendHorizontal, Square, Trash2, Volume2, VolumeX } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import GlassCard from "../components/GlassCard.jsx";
import { Message, formatStamp } from "../components/ui.jsx";
import { container, item } from "../components/motion.js";
import {
  askAssistant,
  deleteChatSession,
  fetchAssistantStatus,
  fetchChatSession,
  fetchChatSessions,
  fetchSpeechAudio,
  renameChatSession,
} from "../lib/api.js";
import { getActivePatientId } from "../lib/activePatient.js";
import { useAuth } from "../lib/auth.jsx";
import { useLanguage } from "../lib/language.jsx";
import { hasVoice, playAudio, recognitionSupported, speak, startListening, stopSpeaking, synthesisSupported } from "../lib/speech.js";

const VOICE_KEY = "medilens.voiceReply";

function readVoicePreference() {
  try {
    return window.localStorage.getItem(VOICE_KEY) !== "off";
  } catch {
    return true;
  }
}

function saveVoicePreference(on) {
  try {
    window.localStorage.setItem(VOICE_KEY, on ? "on" : "off");
  } catch {
    return;
  }
}

const NO_ENGLISH_VOICE = "No English voice was found on this device, so the answer is shown as text only.";

const SUGGESTIONS = {
  en: [
    "What can I eat with my diabetes medicine?",
    "Can I drink milk with this antibiotic?",
    "What should I do if someone is choking?",
    "Is grapefruit juice safe with my cholesterol tablet?",
  ],
  ur: [
    "ذیابیطس کی دوا کے ساتھ کیا کھا سکتا ہوں؟",
    "کیا اینٹی بائیوٹک کے ساتھ دودھ پی سکتا ہوں؟",
    "ڈینگی کی علامات کیا ہیں؟",
    "اسہال میں او آر ایس کیسے لیں؟",
  ],
  ro: [
    "Diabetes ki dawa ke saath kya kha sakta hoon?",
    "Kya antibiotic ke saath doodh pi sakta hoon?",
    "Dengue ki alamaat kya hain?",
    "Dast mein ORS kaise lein?",
  ],
};

const CONFIDENCE = {
  high: { label: "High confidence", tone: "tone-ok" },
  medium: { label: "Medium confidence", tone: "tone-warn" },
  low: { label: "Low confidence", tone: "tone-warn" },
  none: { label: "No confident answer", tone: "tone-danger" },
};

function Sources({ sources }) {
  if (!sources || sources.length === 0) return null;
  return (
    <details className="mt-3 text-sm">
      <summary className="cursor-pointer text-xs font-bold text-accent">
        {sources.length} {sources.length === 1 ? "source" : "sources"} used
      </summary>
      <ul className="mt-2 space-y-2">
        {sources.map((source, index) => (
          <li key={`${source.doc_id}-${index}`} className="well p-3">
            <p className="text-xs font-extrabold">
              [{index + 1}] {source.title}
            </p>
            <p className="mt-1 text-xs leading-relaxed text-muted">{source.snippet}</p>
            <p className="mt-1 text-[11px] text-muted">
              {source.source}. Licence: {source.licence}
            </p>
          </li>
        ))}
      </ul>
    </details>
  );
}

const DEFAULT_EMERGENCY = {
  banner: "This may be an emergency. Call 1122 now or go to the nearest emergency room.",
  numbers: [
    { name: "Rescue", number: "1122" },
    { name: "Edhi", number: "115" },
  ],
};

function Answer({ entry, speaking, onListen, canListen }) {
  const confidence = CONFIDENCE[entry.confidence] || CONFIDENCE.none;
  const emergency = entry.emergency ? (typeof entry.emergency === "object" ? entry.emergency : DEFAULT_EMERGENCY) : null;
  return (
    <div className="space-y-3">
      {emergency && (
        <div role="alert" className="tone-danger well p-4">
          <p className="flex items-center gap-2 text-sm font-extrabold">
            <OctagonAlert size={18} />
            {emergency.banner}
          </p>
          <div className="mt-3 flex flex-wrap gap-2">
            {emergency.numbers.map((entryNumber) => (
              <a key={entryNumber.number} href={`tel:${entryNumber.number}`} className="btn-accent !bg-[var(--danger)]">
                <Phone size={14} />
                {entryNumber.name} {entryNumber.number}
              </a>
            ))}
          </div>
        </div>
      )}
      <div className="well p-4">
        <p dir="auto" className="whitespace-pre-line text-sm leading-relaxed">
          {entry.answer}
        </p>
        <div className="mt-3 flex flex-wrap items-center gap-2">
          <span className={`chip ${confidence.tone}`}>{confidence.label}</span>
          {entry.engine && <span className="chip">{entry.engine}</span>}
          {canListen && (
            <button type="button" onClick={onListen} className="chip cursor-pointer" aria-label={speaking ? "Stop reading the answer" : "Read the answer aloud"}>
              {speaking ? <Square size={12} /> : <Volume2 size={13} />}
              {speaking ? "Stop" : "Listen"}
            </button>
          )}
        </div>
        <Sources sources={entry.sources} />
        <p className="mt-3 text-[11px] leading-relaxed text-muted">{entry.disclaimer || "General information only. It does not replace a doctor or pharmacist."}</p>
      </div>
    </div>
  );
}

export default function Assistant() {
  const { user } = useAuth();
  const [messages, setMessages] = useState([]);
  const [status, setStatus] = useState(null);
  const [text, setText] = useState("");
  const { lang: appLanguage } = useLanguage();
  const language = appLanguage === "en" ? "auto" : appLanguage;
  const [editing, setEditing] = useState(null);
  const speechToken = useRef(0);
  const [personalise, setPersonalise] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [sessions, setSessions] = useState([]);
  const [sessionId, setSessionId] = useState(null);
  const [pending, setPending] = useState(null);
  const [elapsed, setElapsed] = useState(0);
  const [voiceOn, setVoiceOn] = useState(readVoicePreference);
  const [listening, setListening] = useState(false);
  const [speakingId, setSpeakingId] = useState(null);
  const [voiceNote, setVoiceNote] = useState("");
  const endRef = useRef(null);
  const recognizerRef = useRef(null);
  const canSpeak = synthesisSupported();
  const canListen = recognitionSupported();

  const loadSessions = () => fetchChatSessions().then((data) => setSessions(data.sessions)).catch(() => {});

  useEffect(() => {
    loadSessions();
    fetchAssistantStatus().then(setStatus).catch(() => {});
  }, []);

  const openSession = async (id) => {
    setError("");
    try {
      const data = await fetchChatSession(id);
      setSessionId(id);
      setMessages(data.messages);
    } catch (failure) {
      setError(failure.message);
    }
  };

  const newChat = () => {
    speechToken.current += 1;
    setEditing(null);
    stopSpeaking();
    setSpeakingId(null);
    setSessionId(null);
    setMessages([]);
    setError("");
  };

  const rename = async (entry) => {
    const title = window.prompt("New heading for this chat", entry.title);
    if (!title || !title.trim()) return;
    try {
      const data = await renameChatSession(entry.id, title.trim());
      setSessions(data.sessions);
    } catch (failure) {
      setError(failure.message);
    }
  };

  const remove = async (entry) => {
    if (!window.confirm(`Delete the chat "${entry.title}"?`)) return;
    try {
      const data = await deleteChatSession(entry.id);
      setSessions(data.sessions);
      if (entry.id === sessionId) newChat();
    } catch (failure) {
      setError(failure.message);
    }
  };

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages.length, busy, pending]);

  useEffect(() => {
    if (!busy) {
      setElapsed(0);
      return undefined;
    }
    const started = Date.now();
    const timer = setInterval(() => setElapsed(Math.floor((Date.now() - started) / 1000)), 1000);
    return () => clearInterval(timer);
  }, [busy]);

  useEffect(
    () => () => {
      stopSpeaking();
      if (recognizerRef.current) recognizerRef.current.abort();
    },
    [],
  );

  const stopListening = () => {
    if (recognizerRef.current) recognizerRef.current.stop();
  };

  const toggleListening = () => {
    if (listening) {
      stopListening();
      return;
    }
    stopSpeaking();
    setSpeakingId(null);
    setError("");
    setVoiceNote("");
    const before = text.trim();
    setListening(true);
    try {
      recognizerRef.current = startListening({
        language,
        onText: (spoken) => setText(`${before} ${spoken}`.trim().slice(0, 500)),
        onEnd: () => {
          setListening(false);
          recognizerRef.current = null;
        },
        onError: (message) => {
          setError(message);
          setListening(false);
        },
      });
    } catch {
      setListening(false);
      setError("Voice typing could not start. Please try again.");
    }
  };

  const readAloud = async (entry, id) => {
    if (!canSpeak) return;
    const token = speechToken.current + 1;
    speechToken.current = token;
    setVoiceNote("");
    const banner = entry.emergency && typeof entry.emergency === "object" ? `${entry.emergency.banner}. ` : "";
    const lang = entry.language || "en";
    const finished = () => setSpeakingId((current) => (current === id ? null : current));
    setSpeakingId(id);
    if (lang !== "ur") {
      const voiceLang = lang === "ro" ? "ro" : "en";
      if (!(await hasVoice("en"))) {
        setVoiceNote(NO_ENGLISH_VOICE);
        finished();
        return;
      }
      if (lang === "ro") setVoiceNote("Roman Urdu is read with an English voice so that it matches the text. Choose اردو in Settings for an Urdu voice.");
      await speak(`${banner}${entry.answer}`, voiceLang, { onEnd: finished });
      return;
    }
    try {
      if (await hasVoice("ur")) {
        await speak(`${banner}${entry.answer}`, "ur", { onEnd: finished });
        return;
      }
      const blob = await fetchSpeechAudio(id);
      if (speechToken.current !== token) return;
      await playAudio(blob, { onEnd: finished });
    } catch (failure) {
      if (speechToken.current !== token) return;
      setVoiceNote(failure.message);
      finished();
    }
  };

  const toggleListen = (entry) => {
    if (speakingId === entry.id) {
      speechToken.current += 1;
      stopSpeaking();
      setSpeakingId(null);
      return;
    }
    readAloud(entry, entry.id);
  };

  const toggleVoice = () => {
    const next = !voiceOn;
    setVoiceOn(next);
    saveVoicePreference(next);
    if (!next) {
      speechToken.current += 1;
      stopSpeaking();
      setSpeakingId(null);
      setVoiceNote("");
    }
  };

  const ask = async (question, replaceId = null) => {
    const clean = question.trim();
    if (!clean || busy) return;
    const before = messages;
    if (replaceId) {
      const index = messages.findIndex((entry) => entry.id === replaceId);
      setMessages(messages.slice(0, Math.max(index, 0)));
      setEditing(null);
    }
    stopListening();
    speechToken.current += 1;
    stopSpeaking();
    setSpeakingId(null);
    setVoiceNote("");
    setBusy(true);
    setPending(clean);
    setError("");
    setText("");
    try {
      const result = await askAssistant({ question: clean, language, patient_id: getActivePatientId(), personalise, session_id: sessionId, replace_id: replaceId });
      setSessionId(result.session_id);
      loadSessions();
      const id = result.message_id;
      const entry = { id, ts: new Date().toISOString(), question: clean, ...result, emergency: result.emergency };
      setMessages((previous) => [...previous, entry]);
      setPending(null);
      if (voiceOn) readAloud(entry, id);
    } catch (failure) {
      setError(failure.message);
      if (replaceId) setMessages(before);
      else setText(clean);
    } finally {
      setPending(null);
      setBusy(false);
    }
  };

  const submit = (event) => {
    event.preventDefault();
    ask(text);
  };

  const modelLine = status
    ? status.ollama_model
      ? `Local model ready (Ollama): ${status.ollama_model}`
      : status.loaded
      ? `Local model ready: ${status.model_file}`
      : status.model_file
        ? "Model file found but not loaded yet. It loads on the first question."
        : "No language model installed. Answers show the matching passages from the knowledge base."
    : "";

  return (
    <motion.div variants={container} initial="hidden" animate="show">
      <motion.div variants={item} className="mb-6 flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight sm:text-4xl">Health Assistant</h1>
          <p className="mt-1.5 text-sm text-muted">
            Ask about food, medicine habits and first aid. Answers come only from the local knowledge base, with sources.
          </p>
        </div>
      </motion.div>

      <div className="grid gap-4 lg:grid-cols-[17rem_minmax(0,1fr)]">
      <GlassCard className="p-4 lg:max-h-[78vh] lg:overflow-y-auto">
        <p className="mb-3 text-xs font-bold uppercase tracking-wide text-muted">Your chats</p>
        {sessions.length === 0 ? (
          <p className="text-xs leading-relaxed text-muted">Your chats are saved here with a heading taken from your first question.</p>
        ) : (
          <ul className="space-y-1.5">
            {sessions.map((entry) => (
              <li key={entry.id} className={`well flex items-start gap-1 p-2 ${entry.id === sessionId ? "!border-accent" : ""}`}>
                <button type="button" onClick={() => openSession(entry.id)} className="min-w-0 flex-1 cursor-pointer text-left">
                  <span dir="auto" className="block truncate text-sm font-bold">
                    {entry.title}
                  </span>
                  <span className="block text-[11px] text-muted">
                    {formatStamp(entry.updated_at)} · {entry.messages} {entry.messages === 1 ? "question" : "questions"}
                  </span>
                </button>
                <button type="button" onClick={() => rename(entry)} aria-label={`Rename ${entry.title}`} className="cursor-pointer p-1 text-muted hover:text-ink">
                  <Pencil size={13} />
                </button>
                <button type="button" onClick={() => remove(entry)} aria-label={`Delete ${entry.title}`} className="cursor-pointer p-1 text-muted hover:text-ink">
                  <Trash2 size={13} />
                </button>
              </li>
            ))}
          </ul>
        )}
      </GlassCard>
      <GlassCard className="p-4 sm:p-6">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3 text-xs text-muted">
          <span className="flex items-center gap-2">
            <Bot size={14} />
            {modelLine}
          </span>
          <span className="flex items-center gap-3">
            <label className="flex cursor-pointer items-center gap-2 font-semibold">
              <input
                type="checkbox"
                checked={personalise && user.assistant_personalise}
                disabled={!user.assistant_personalise}
                onChange={(event) => setPersonalise(event.target.checked)}
              />
              Use my profile
            </label>
            {canSpeak && (
              <button type="button" onClick={toggleVoice} aria-pressed={voiceOn} className={`chip cursor-pointer ${voiceOn ? "!border-accent !text-accent" : ""}`}>
                {voiceOn ? <Volume2 size={13} /> : <VolumeX size={13} />}
                Voice reply: {voiceOn ? "On" : "Off"}
              </button>
            )}
            <button type="button" onClick={newChat} className="chip cursor-pointer">
              <MessageSquarePlus size={13} />
              New chat
            </button>
          </span>
        </div>

        <div className="max-h-[60vh] min-h-[16rem] space-y-5 overflow-y-auto pr-1" aria-live="polite">
          {messages.length === 0 && !pending && (
            <div className="well p-5">
              <p className="text-sm font-bold">Try one of these</p>
              <div className="mt-3 flex flex-wrap gap-2">
                {SUGGESTIONS[language === "auto" ? "en" : language].map((suggestion) => (
                  <button key={suggestion} type="button" onClick={() => ask(suggestion)} className="chip cursor-pointer text-left">
                    {suggestion}
                  </button>
                ))}
              </div>
              <p className="mt-4 text-xs leading-relaxed text-muted">
                The assistant does not diagnose, does not give medicine doses and never tells you to stop or change a prescribed medicine. In an
                emergency call 1122.
              </p>
            </div>
          )}
          {messages.map((entry) => (
            <div key={entry.id} className="space-y-2">
              {editing && editing.id === entry.id ? (
                <form
                  onSubmit={(event) => {
                    event.preventDefault();
                    ask(editing.text, entry.id);
                  }}
                  className="well ml-auto flex w-full max-w-[85%] flex-col gap-2 p-3"
                >
                  <textarea
                    value={editing.text}
                    onChange={(event) => setEditing({ id: entry.id, text: event.target.value })}
                    maxLength={500}
                    rows={2}
                    dir="auto"
                    aria-label="Edit your question"
                    className="w-full resize-none bg-transparent text-sm font-medium text-ink outline-none"
                  />
                  <div className="flex justify-end gap-2">
                    <button type="button" onClick={() => setEditing(null)} className="chip cursor-pointer">
                      Cancel
                    </button>
                    <button type="submit" disabled={busy || !editing.text.trim()} className="btn-accent cursor-pointer !px-4 !py-1.5 disabled:opacity-50">
                      <Check size={14} />
                      Send again
                    </button>
                  </div>
                </form>
              ) : (
                <div className="flex items-center justify-end gap-2">
                  <button
                    type="button"
                    onClick={() => setEditing({ id: entry.id, text: entry.question })}
                    disabled={busy}
                    aria-label="Edit this question"
                    title="Edit this question"
                    className="cursor-pointer p-1 text-muted hover:text-ink disabled:opacity-40"
                  >
                    <Pencil size={14} />
                  </button>
                  <p dir="auto" className="max-w-[85%] rounded-2xl rounded-br-md bg-[var(--accent)] px-4 py-2.5 text-sm font-semibold text-white">
                    {entry.question}
                  </p>
                </div>
              )}
              <Answer entry={entry} canListen={canSpeak} speaking={speakingId === entry.id} onListen={() => toggleListen(entry)} />
              <p className="text-right text-[11px] text-muted">{formatStamp(entry.ts)}</p>
            </div>
          ))}
          {pending && (
            <div className="space-y-2">
              <div className="flex justify-end">
                <p dir="auto" className="max-w-[85%] rounded-2xl rounded-br-md bg-[var(--accent)] px-4 py-2.5 text-sm font-semibold text-white">
                  {pending}
                </p>
              </div>
              <div className="well flex items-center gap-3 p-4" role="status" aria-live="polite">
                <Loader2 size={18} className="shrink-0 animate-spin text-accent" />
                <div className="min-w-0">
                  <p className="text-sm font-bold">Finding the answer{elapsed > 0 ? ` (${elapsed}s)` : ""}</p>
                  <p className="text-xs text-muted">
                    {elapsed >= 8 && status?.ollama_model
                      ? "The local model is thinking. The first answer after starting Ollama can take up to a minute."
                      : "Searching the knowledge base and writing the reply."}
                  </p>
                </div>
              </div>
            </div>
          )}
          <div ref={endRef} />
        </div>

        <form onSubmit={submit} className="mt-4 flex gap-3">
          {canListen && (
            <button
              type="button"
              onClick={toggleListening}
              disabled={busy}
              aria-pressed={listening}
              aria-label={listening ? "Stop voice typing" : "Type with your voice"}
              title={listening ? "Stop" : "Speak your question"}
              className={`well flex w-12 shrink-0 cursor-pointer items-center justify-center disabled:opacity-50 ${listening ? "!border-accent text-accent" : ""}`}
            >
              {listening ? <Square size={16} /> : <Mic size={18} />}
            </button>
          )}
          <input
            value={text}
            onChange={(event) => setText(event.target.value)}
            maxLength={500}
            placeholder={listening ? "Listening... speak now" : "Type your question"}
            aria-label="Your question"
            dir="auto"
            className="well min-w-0 flex-1 bg-transparent px-4 py-3 text-sm font-medium text-ink outline-none"
          />
          <button type="submit" disabled={busy || !text.trim()} className="btn-accent cursor-pointer disabled:opacity-50">
            <SendHorizontal size={16} />
            Ask
          </button>
        </form>
        {listening && (
          <p className="mt-2 flex items-center gap-2 text-xs font-semibold text-accent" role="status">
            <span className="inline-block h-2 w-2 animate-pulse rounded-full bg-[var(--accent)]" />
            Listening. Your words appear in the box. Check them, fix any mistake, then press Ask.
          </p>
        )}
        {voiceNote && <p className="mt-2 text-xs leading-relaxed text-muted">{voiceNote}</p>}
        <div className="mt-3">
          <Message>{error}</Message>
        </div>
        {canListen && (
          <p className="mt-2 text-[11px] leading-relaxed text-muted">
            Voice typing uses your browser's speech service, so it needs internet. To speak Urdu, choose اردو or Roman Urdu in Settings first (English listens for English). Spoken Urdu is typed in Urdu script. Urdu answers are read with an Urdu voice on this computer if there is one, otherwise with the offline voice built into the server.
          </p>
        )}
        {!canListen && (
          <p className="mt-2 text-[11px] leading-relaxed text-muted">Voice typing works in Google Chrome and Microsoft Edge.</p>
        )}
      </GlassCard>
      </div>
    </motion.div>
  );
}
