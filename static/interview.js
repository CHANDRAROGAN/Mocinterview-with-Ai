const el = id => document.getElementById(id);
const answer = el('answer'), mic = el('mic'), video = el('camera'), orb = el('orb');
const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
const say = t => el('status').textContent = t;
const store = (k, v) => { try { if (v !== undefined) sessionStorage.setItem(k, v); return sessionStorage.getItem(k); } catch { return null; } };
let lang = store('lang') || 'en', listening = false, rec = null, stream = null;

function setLang(l) {
  lang = l; store('lang', l);
  el('question').textContent = el('said').textContent = el('question').dataset[l];
  document.querySelectorAll('[data-lang]').forEach(b => b.setAttribute('aria-pressed', b.dataset.lang === l));
}

function stopListening() {
  listening = false;
  if (rec) rec.stop();
  mic.setAttribute('aria-pressed', 'false');
}

function speak() {
  if (!window.speechSynthesis) return say('This browser cannot read aloud.');
  stopListening();
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(el('question').dataset[lang]);
  u.lang = lang === 'ta' ? 'ta-IN' : 'en-IN';
  const voice = speechSynthesis.getVoices().find(v => v.lang.replace('_', '-').startsWith(lang));
  if (voice) u.voice = voice;
  else if (lang === 'ta') say('No Tamil voice found. Try Microsoft Edge, or read the question on screen.');
  u.onstart = () => orb.classList.add('talking');
  u.onend = u.onerror = () => orb.classList.remove('talking');
  speechSynthesis.speak(u);
}

if (Recognition) {
  rec = new Recognition();
  rec.continuous = true;
  rec.onresult = e => {
    for (let i = e.resultIndex; i < e.results.length; i++)
      if (e.results[i].isFinal) answer.value += (answer.value ? ' ' : '') + e.results[i][0].transcript.trim();
  };
  rec.onerror = e => {
    if (e.error === 'no-speech') return;
    stopListening();
    say(`Voice input stopped (${e.error}). Check mic permission and internet, or type.`);
  };
  rec.onend = () => { if (listening) try { rec.start(); } catch {} };
  mic.onclick = () => {
    if (listening) { stopListening(); return say('Mic off. Check your text, then submit.'); }
    window.speechSynthesis?.cancel();
    orb.classList.remove('talking');
    rec.lang = lang === 'ta' ? 'ta-IN' : 'en-IN';
    try { rec.start(); } catch { return say('Press the mic again.'); }
    listening = true;
    mic.setAttribute('aria-pressed', 'true');
    say(lang === 'ta' ? 'கேட்கிறேன்...' : 'Listening...');
  };
} else mic.disabled = true;

// ---- Body language: rough checks from pose points ----
const TIPS = {
  gone: ['Stay inside the camera frame.', 'கேமரா முன் இருங்கள்.'],
  side: ['Sit in the middle of the screen.', 'திரையின் நடுவில் உட்காருங்கள்.'],
  close: ['You are too close. Move back a little.', 'சற்று பின்னால் நகருங்கள்.'],
  turn: ['Face the camera, do not look to the side.', 'கேமராவை நேராக பாருங்கள்.'],
  tilt: ['Keep your head straight.', 'தலையை நேராக வையுங்கள்.'],
  slope: ['Sit straight with level shoulders.', 'தோள்களை சமமாக வைத்து நேராக உட்காருங்கள்.'],
  hand: ['Keep your hands away from your face.', 'கைகளை முகத்திலிருந்து விலக்கி வையுங்கள்.']
};
const counts = {}, streak = {};
let landmarker = null, loading = false;

function problems(p) {
  if (!p || p[0].visibility < 0.5) return ['gone'];
  const [nose, le, re, lear, rear, ls, rs, lw, rw] = [0, 2, 5, 7, 8, 11, 12, 15, 16].map(i => p[i]);
  const w = video.videoWidth, h = video.videoHeight;
  const slant = (a, b) => Math.abs(Math.atan((a.y - b.y) * h / ((a.x - b.x) * w || 1))) * 180 / Math.PI;
  const ears = Math.abs(lear.x - rear.x) || 0.01;
  const out = [];
  if (Math.abs(nose.x - 0.5) > 0.2) out.push('side');
  if (ears > 0.35) out.push('close');
  if (Math.abs(nose.x - (lear.x + rear.x) / 2) / ears > 0.25) out.push('turn');
  if (slant(le, re) > 12) out.push('tilt');
  if (ls.visibility > 0.6 && rs.visibility > 0.6 && slant(ls, rs) > 8) out.push('slope');
  if ([lw, rw].some(a => a.visibility > 0.5 && Math.hypot(a.x - nose.x, a.y - nose.y) < ears * 1.3)) out.push('hand');
  return out;
}

function check() {
  if (!stream || !video.videoWidth) return;
  const found = problems(landmarker.detectForVideo(video, performance.now()).landmarks[0]);
  for (const k in TIPS) {
    streak[k] = found.includes(k) ? (streak[k] || 0) + 1 : 0;
    if (streak[k] === 3) counts[k] = (counts[k] || 0) + 1; // about 2 seconds in a row
  }
  const bad = Object.keys(TIPS).filter(k => streak[k] >= 3);
  const i = lang === 'ta' ? 1 : 0;
  el('body').textContent = bad.length ? '⚠ ' + bad.map(k => TIPS[k][i]).join(' ') : '✓ Body language looks fine';
}

async function loadCoach() {
  if (landmarker || loading) return;
  loading = true;
  el('body').textContent = 'Loading body language check...';
  try {
    const base = 'https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14';
    const v = await import(base + '/vision_bundle.mjs');
    landmarker = await v.PoseLandmarker.createFromOptions(await v.FilesetResolver.forVisionTasks(base + '/wasm'), {
      baseOptions: { modelAssetPath: 'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task' },
      runningMode: 'VIDEO'
    });
    setInterval(check, 700);
  } catch {
    el('body').textContent = 'Body language check needs internet. The interview still works.';
  }
}

function stopCamera() {
  stream?.getTracks().forEach(t => t.stop());
  stream = video.srcObject = null;
  el('cam').setAttribute('aria-pressed', 'false');
  el('body').textContent = '';
}

async function startCamera() {
  try {
    stream = await navigator.mediaDevices.getUserMedia({ video: true });
    video.srcObject = stream;
    el('cam').setAttribute('aria-pressed', 'true');
    loadCoach();
  } catch { say('Camera not available. Allow it in the browser, or continue without it.'); }
}

function join() { el('join').hidden = true; startCamera(); speak(); }
document.querySelectorAll('[data-lang]').forEach(b => b.onclick = () => { stopListening(); setLang(b.dataset.lang); speak(); });
el('repeat').onclick = speak;
el('cam').onclick = () => stream ? stopCamera() : startCamera();
el('join').onclick = () => { store('live', '1'); join(); };
document.querySelector('form').onsubmit = () => {
  stopListening();
  el('notes').value = landmarker ? (Object.entries(counts).map(([k, n]) => `${TIPS[k][lang === 'ta' ? 1 : 0]} (${n}x)`).join('; ') || 'No posture problems detected.') : '';
};
setLang(lang);
if (store('live')) join();
