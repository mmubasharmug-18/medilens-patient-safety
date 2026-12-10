const RECOGNITION_LANG = { en: "en-PK", ur: "ur-PK", ro: "ur-PK" };
const SPEECH_PREFIX = { en: ["en-pk", "en-in", "en-gb", "en"], ur: ["ur-pk", "ur"], ro: ["en-pk", "en-in", "en-gb", "en"] };

const RECOGNITION_ERRORS = {
  "not-allowed": "The microphone is blocked. Click the lock icon next to the address bar and allow the microphone.",
  "service-not-allowed": "The microphone is blocked. Click the lock icon next to the address bar and allow the microphone.",
  "no-speech": "I did not hear anything. Tap the microphone and try again.",
  "audio-capture": "No microphone was found on this computer.",
  network: "Voice typing needs an internet connection in this browser. You can still type your question.",
  "language-not-supported": "This browser does not support voice typing in the selected language.",
};

export function recognitionSupported() {
  return typeof window !== "undefined" && Boolean(window.SpeechRecognition || window.webkitSpeechRecognition);
}

export function synthesisSupported() {
  return typeof window !== "undefined" && "speechSynthesis" in window && "SpeechSynthesisUtterance" in window;
}

export function startListening({ language, onText, onEnd, onError }) {
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  const recognizer = new Recognition();
  recognizer.lang = RECOGNITION_LANG[language] || "en-PK";
  recognizer.interimResults = true;
  recognizer.continuous = false;
  recognizer.maxAlternatives = 1;
  let finalText = "";
  recognizer.onresult = (event) => {
    let interim = "";
    for (let index = event.resultIndex; index < event.results.length; index += 1) {
      const piece = event.results[index][0].transcript;
      if (event.results[index].isFinal) finalText += piece;
      else interim += piece;
    }
    onText(`${finalText}${interim}`.trim());
  };
  recognizer.onerror = (event) => {
    if (event.error === "aborted") return;
    onError(RECOGNITION_ERRORS[event.error] || "Voice typing stopped. Please try again.");
  };
  recognizer.onend = onEnd;
  recognizer.start();
  return recognizer;
}

function loadVoices() {
  return new Promise((resolve) => {
    const synth = window.speechSynthesis;
    const now = synth.getVoices();
    if (now.length > 0) {
      resolve(now);
      return;
    }
    const done = () => {
      synth.removeEventListener("voiceschanged", done);
      resolve(synth.getVoices());
    };
    synth.addEventListener("voiceschanged", done);
    setTimeout(done, 1200);
  });
}

function chooseVoice(voices, language) {
  for (const prefix of SPEECH_PREFIX[language] || SPEECH_PREFIX.en) {
    const found = voices.find((voice) => voice.lang.toLowerCase().replace("_", "-").startsWith(prefix));
    if (found) return found;
  }
  return null;
}

export async function hasVoice(language) {
  if (!synthesisSupported()) return false;
  return chooseVoice(await loadVoices(), language) !== null;
}

function speakable(text) {
  return text
    .replace(/\[\d+\]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function pieces(text) {
  const sentences = text.split(/(?<=[.!?۔؟])\s+/);
  const out = [];
  let current = "";
  for (const sentence of sentences) {
    if ((current + " " + sentence).length > 180 && current) {
      out.push(current);
      current = sentence;
    } else {
      current = current ? `${current} ${sentence}` : sentence;
    }
  }
  if (current) out.push(current);
  return out;
}

let audio = null;

export function stopSpeaking() {
  if (synthesisSupported()) window.speechSynthesis.cancel();
  if (audio) {
    audio.onended = null;
    audio.onerror = null;
    audio.pause();
    URL.revokeObjectURL(audio.dataset.url);
    audio = null;
  }
}

export function playAudio(blob, { onEnd } = {}) {
  stopSpeaking();
  const url = URL.createObjectURL(blob);
  const player = new Audio(url);
  player.dataset.url = url;
  audio = player;
  const finish = () => {
    if (audio === player) {
      URL.revokeObjectURL(url);
      audio = null;
    }
    if (onEnd) onEnd();
  };
  player.onended = finish;
  player.onerror = finish;
  return player.play().catch(finish);
}

export async function speak(text, language, { onStart, onEnd } = {}) {
  if (!synthesisSupported()) return "unsupported";
  const voice = chooseVoice(await loadVoices(), language);
  if (!voice) return "no-voice";
  const clean = speakable(text);
  if (!clean) return "empty";
  const synth = window.speechSynthesis;
  synth.cancel();
  const parts = pieces(clean);
  parts.forEach((part, index) => {
    const utterance = new SpeechSynthesisUtterance(part);
    utterance.voice = voice;
    utterance.lang = voice.lang;
    utterance.rate = 0.95;
    if (index === 0 && onStart) utterance.onstart = onStart;
    if (index === parts.length - 1) {
      utterance.onend = () => onEnd && onEnd();
      utterance.onerror = (event) => {
        if (event.error === "interrupted" || event.error === "canceled") return;
        if (onEnd) onEnd();
      };
    }
    synth.speak(utterance);
  });
  return "ok";
}
