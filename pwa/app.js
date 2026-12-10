/* Ram Assistant PWA — chat + tools.
   Chat backend: Render bot /api/chat (PIN-protected, same as /chat page).
   Tools (mausam/wiki/calc/time/notes/reminders) run fully on the phone,
   direct free public APIs — no key anywhere in this app. */
'use strict';

// Same origin when served from Render; absolute fallback otherwise
// (cross-origin chat needs the CORS/same-origin deploy in render-patch/).
const API_BASE = location.hostname.endsWith('onrender.com') ? '' : 'https://ram-assistant-bot.onrender.com';
const $ = id => document.getElementById(id);
const esc = s => s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');

/* ---------- tabs ---------- */
document.querySelectorAll('#tabs button').forEach(b => {
  b.addEventListener('click', () => {
    document.querySelectorAll('#tabs button').forEach(x => x.classList.remove('active'));
    document.querySelectorAll('.tab').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    $('tab-' + b.dataset.tab).classList.add('active');
    if (b.dataset.tab === 'reminders') renderReminders();
  });
});

/* ---------- status ---------- */
fetch(API_BASE + '/')
  .then(r => r.json())
  .then(d => { $('status-line').innerHTML = '<small>✅ Bot online — ' + (d.skills || 0) + ' skills live (Render free)</small>'; })
  .catch(() => { $('status-line').innerHTML = '<small>⚠️ Bot status check nahi ho paya — Render-hosted version use karo (INSTALL.md).</small>'; });

/* ---------- chat ---------- */
const log = $('chat-log');
function addChat(who, text, cls) {
  log.innerHTML += '\n<b class="' + (cls || who) + '">' + esc(who) + ':</b> ' + esc(text) + '\n';
  log.scrollTop = log.scrollHeight;
}
function getPin() {
  let pin = $('pin').value.trim();
  if (!pin) pin = localStorage.getItem('ra_pin') || '';
  return pin;
}
async function sendChat(text) {
  const pin = getPin();
  if (!pin) { addChat('bot', 'Pehle PIN daalo — wahi jo Render env me CHAT_PIN me set hai.', 'err'); return; }
  if ($('remember-pin').checked) localStorage.setItem('ra_pin', pin);
  addChat('me', text);
  addChat('bot', '…soch raha hai (Render free par pehla reply ~50 sec late ho sakta hai)…');
  try {
    const r = await fetch(API_BASE + '/api/chat', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({pin, message: text})
    });
    const d = await r.json().catch(() => ({}));
    log.lastChild.remove(); // remove the "thinking" line
    if (d.ok) addChat('bot', d.answer);
    else addChat('bot', '❌ ' + (d.error || 'kuch gadbad ho gayi'), 'err');
  } catch (e) {
    log.lastChild.remove();
    addChat('bot', '❌ Network/CORS problem — ye page Render se serve hona chahiye (INSTALL.md → Deploy). ' + e.message, 'err');
  }
}
$('send-btn').addEventListener('click', () => {
  const m = $('msg').value.trim();
  if (!m) return;
  $('msg').value = '';
  sendChat(m);
});
$('msg').addEventListener('keydown', e => {
  if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); $('send-btn').click(); }
});
document.querySelectorAll('.quick button').forEach(b =>
  b.addEventListener('click', () => sendChat(b.dataset.q)));
// restore remembered PIN (only if Ram opted in earlier)
if (localStorage.getItem('ra_pin')) { $('pin').value = localStorage.getItem('ra_pin'); $('remember-pin').checked = true; }
addChat('bot', 'Namaste Ram 🙏 Main Ram Assistant hoon — chat karo, ya Tools / Notes / Links tab dekho.');

/* ---------- weather (Open-Meteo, no key) ---------- */
$('wx-btn').addEventListener('click', async () => {
  const city = $('wx-city').value.trim() || 'Sonbhadra';
  const out = $('wx-out'); out.textContent = 'Dhoondh raha hai…';
  try {
    const g = await (await fetch('https://geocoding-api.open-meteo.com/v1/search?name=' + encodeURIComponent(city) + '&count=1')).json();
    if (!g.results || !g.results.length) { out.textContent = '❌ Sheher nahi mila: ' + city; return; }
    const p = g.results[0];
    const w = await (await fetch('https://api.open-meteo.com/v1/forecast?latitude=' + p.latitude + '&longitude=' + p.longitude + '&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m&timezone=auto')).json();
    const c = w.current;
    const codes = {0:'Saaf aasmaan ☀️',1:'Halke baadal 🌤️',2:'Baadal ⛅',3:'Poora baadal ☁️',45:'Kohra 🌫️',48:'Kohra 🌫️',51:'Halki boond 🌦️',61:'Halki baarish 🌧️',71:'Halki barf ❄️',80:'Baarish ke chheente 🌧️',95:'Aandhi-toofan ⛈️'};
    out.textContent = '📍 ' + p.name + ', ' + (p.country || '') + '\n🌡️ ' + c.temperature_2m + '°C | 💧 Humidity ' + c.relative_humidity_2m + '%\n' + (codes[c.weather_code] || 'Mausam code ' + c.weather_code) + ' | 💨 Hawa ' + c.wind_speed_10m + ' km/h';
  } catch (e) { out.textContent = '❌ Mausam nahi mila — internet check karo.'; }
});

/* ---------- wikipedia ---------- */
$('wiki-btn').addEventListener('click', async () => {
  const q = $('wiki-q').value.trim();
  const out = $('wiki-out');
  if (!q) { out.textContent = 'Pehle topic likho.'; return; }
  out.textContent = 'Dhoondh raha hai…';
  try {
    const d = await (await fetch('https://en.wikipedia.org/api/rest_v1/page/summary/' + encodeURIComponent(q))).json();
    out.textContent = d.extract ? (d.title + '\n\n' + d.extract) : '❌ Nahi mila: ' + q;
  } catch (e) { out.textContent = '❌ Wikipedia nahi khul paya — internet check karo.'; }
});

/* ---------- calculator (allowlist, same rule as bot) ---------- */
$('calc-btn').addEventListener('click', () => {
  const expr = $('calc-in').value.trim();
  const out = $('calc-out');
  if (!/^[0-9+\-*/%().\s^]+$/.test(expr) || !expr) { out.textContent = '❌ Sirf number aur + - * / % ( ) ^ allowed.'; return; }
  try { out.textContent = expr + ' = ' + Function('"use strict";return(' + expr.replace(/\^/g, '**') + ')')(); }
  catch (e) { out.textContent = '❌ Galat expression.'; }
});

/* ---------- IST clock ---------- */
function tickClock() {
  $('clock').textContent = new Intl.DateTimeFormat('en-IN', {
    timeZone: 'Asia/Kolkata', weekday: 'long', day: 'numeric', month: 'long',
    year: 'numeric', hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: true
  }).format(new Date()) + ' IST';
}
tickClock(); setInterval(tickClock, 1000);

/* ---------- notes (localStorage, phone-only) ---------- */
function loadNotes() { try { return JSON.parse(localStorage.getItem('ra_notes') || '[]'); } catch (e) { return []; } }
function renderNotes() {
  const notes = loadNotes();
  $('notes-list').innerHTML = notes.length ? '' : '<li><span>Abhi koi note nahi.</span></li>';
  notes.forEach((n, i) => {
    const li = document.createElement('li');
    li.innerHTML = '<span></span>';
    li.querySelector('span').textContent = n;
    const del = document.createElement('button'); del.textContent = 'Delete';
    del.onclick = () => { const a = loadNotes(); a.splice(i, 1); localStorage.setItem('ra_notes', JSON.stringify(a)); renderNotes(); };
    li.appendChild(del); $('notes-list').appendChild(li);
  });
}
$('note-add').addEventListener('click', () => {
  const v = $('note-in').value.trim(); if (!v) return;
  const a = loadNotes(); a.unshift(v); localStorage.setItem('ra_notes', JSON.stringify(a));
  $('note-in').value = ''; renderNotes();
});
renderNotes();

/* ---------- reminders (localStorage; shown when app is open) ---------- */
function loadRems() { try { return JSON.parse(localStorage.getItem('ra_reminders') || '[]'); } catch (e) { return []; } }
function renderReminders() {
  const now = Date.now();
  const rems = loadRems();
  $('rem-list').innerHTML = rems.length ? '' : '<li><span>Abhi koi reminder nahi.</span></li>';
  rems.forEach((r, i) => {
    const due = new Date(r.when).getTime() <= now;
    const li = document.createElement('li');
    if (due) li.classList.add('due');
    li.innerHTML = '<span></span>';
    li.querySelector('span').textContent = (due ? '🔔 DUE: ' : '⏰ ') + r.text + ' — ' + new Date(r.when).toLocaleString('en-IN', {timeZone: 'Asia/Kolkata'});
    const del = document.createElement('button'); del.textContent = 'Done';
    del.onclick = () => { const a = loadRems(); a.splice(i, 1); localStorage.setItem('ra_reminders', JSON.stringify(a)); renderReminders(); };
    li.appendChild(del); $('rem-list').appendChild(li);
  });
}
$('rem-add').addEventListener('click', () => {
  const t = $('rem-in').value.trim(), w = $('rem-when').value;
  if (!t || !w) { alert('Kya aur kab — dono bharo.'); return; }
  const a = loadRems(); a.push({text: t, when: w}); localStorage.setItem('ra_reminders', JSON.stringify(a));
  $('rem-in').value = ''; $('rem-when').value = ''; renderReminders();
});
renderReminders();
setInterval(() => { if ($('tab-reminders').classList.contains('active')) renderReminders(); }, 30000);

/* ---------- links (copied from bot.py LINKS_TEXT + KHOLO_LINKS) ---------- */
const LINKS = [
  ['📝 Blog — Good Morning Kids', 'https://goodmorningkidsrhymes.blogspot.com/'],
  ['📦 Pack post', 'https://goodmorningkidsrhymes.blogspot.com/2026/11/good-morning-routine-for-toddlers-free.html'],
  ['💼 Truelancer', 'https://www.truelancer.com/freelancer/rammahadev'],
  ['🛒 Fiverr gig', 'https://www.fiverr.com/rammahadev89/write-an-seo-friendly-blog-post-for-your-blog-or-website'],
  ['💻 Upwork', 'https://www.upwork.com/freelancers/~01c867dc246d6f73f0'],
  ['▶️ LittleMRhymes', 'https://www.youtube.com/@LittleMRhymes'],
  ['😂 Bhai_740', 'https://www.youtube.com/@Bhai_740'],
  ['📌 Pinterest', 'https://www.pinterest.com/abcd842323/'],
  ['📸 Instagram', 'https://www.instagram.com/goodmorningkidsrhymes/'],
  ['🧵 Threads', 'https://www.threads.com/@goodmorningkidsrhymes'],
  ['📘 Facebook Page', 'https://www.facebook.com/profile.php?id=61596809489559'],
  ['💼 LinkedIn', 'https://www.linkedin.com/in/ram-mahadev-36a480318/'],
  ['🎨 Redbubble', 'https://www.redbubble.com/people/goodmorningkids/shop'],
  ['🛠️ Routine Chart Maker', 'https://abcd842323-spec.github.io/routine-chart-maker/']
];
const KHOLO = [
  ['YouTube', 'https://www.youtube.com/'], ['Google', 'https://www.google.com/'],
  ['Gmail', 'https://mail.google.com/'], ['Blogger', 'https://www.blogger.com/'],
  ['Truelancer', 'https://www.truelancer.com/'], ['GitHub', 'https://github.com/'],
  ['Render', 'https://dashboard.render.com/'], ['ChatGPT', 'https://chatgpt.com/'],
  ['Claude', 'https://claude.ai/']
];
function fillLinks(el, items) {
  items.forEach(([name, url]) => {
    const li = document.createElement('li');
    const a = document.createElement('a'); a.href = url; a.target = '_blank'; a.rel = 'noopener'; a.textContent = name;
    const go = document.createElement('button'); go.textContent = 'Kholo ↗';
    go.onclick = () => window.open(url, '_blank');
    li.appendChild(a); li.appendChild(go); $(el).appendChild(li);
  });
}
fillLinks('links-list', LINKS);
fillLinks('kholo-list', KHOLO);

/* ---------- service worker (offline shell) ---------- */
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('sw.js').catch(() => {});
}
