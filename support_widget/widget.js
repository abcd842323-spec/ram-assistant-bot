/* Good Morning Kids — Customer Support Chat Widget
   Embed: <script src="https://ram-assistant-bot.onrender.com/widget.js" defer></script>
   Features: AI jawab, quick replies, typing indicator, WhatsApp handoff
   (chat summary ke saath), mobile responsive, koi dependency nahi. */
(function () {
  if (window.__gmkSupportLoaded) return;
  window.__gmkSupportLoaded = true;

  var API = "https://ram-assistant-bot.onrender.com/api/support";
  var WA = "918543083014";
  var history = [];

  var css = document.createElement("style");
  css.textContent =
    "#gmk-btn{position:fixed;right:16px;bottom:16px;z-index:99999;width:58px;height:58px;border-radius:50%;border:0;background:#ff7a1a;color:#fff;font-size:26px;cursor:pointer;box-shadow:0 4px 16px rgba(0,0,0,.3)}" +
    "#gmk-btn:hover{background:#f06a0a}" +
    "#gmk-box{position:fixed;right:16px;bottom:86px;z-index:99999;width:min(360px,calc(100vw - 24px));height:min(520px,calc(100vh - 110px));background:#fff;border-radius:16px;box-shadow:0 8px 32px rgba(0,0,0,.28);display:none;flex-direction:column;overflow:hidden;font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif}" +
    "#gmk-head{background:#ff7a1a;color:#fff;padding:12px 16px}" +
    "#gmk-head b{font-size:16px;display:block}" +
    "#gmk-head small{opacity:.92;font-size:12px}" +
    "#gmk-log{flex:1;overflow-y:auto;padding:12px;background:#fff7f0}" +
    ".gmk-msg{max-width:85%;padding:9px 12px;border-radius:14px;margin:6px 0;font-size:14px;line-height:1.45;white-space:pre-wrap;word-break:break-word}" +
    ".gmk-bot{background:#fff;border:1px solid #ffe1cc;border-bottom-left-radius:4px;color:#222}" +
    ".gmk-me{background:#ff7a1a;color:#fff;margin-left:auto;border-bottom-right-radius:4px}" +
    ".gmk-msg a{color:#0b5fff}" +
    ".gmk-me a{color:#fff;text-decoration:underline}" +
    "#gmk-quick{padding:6px 10px;display:flex;flex-wrap:wrap;gap:6px;background:#fff7f0}" +
    ".gmk-chip{border:1px solid #ffb37a;background:#fff;color:#c2540a;border-radius:999px;padding:6px 11px;font-size:12.5px;cursor:pointer}" +
    ".gmk-chip:hover{background:#ffe9d6}" +
    "#gmk-wa{display:block;text-align:center;background:#25d366;color:#fff;text-decoration:none;padding:10px;font-size:14px;font-weight:600}" +
    "#gmk-form{display:flex;gap:8px;padding:10px;border-top:1px solid #f0e2d6;background:#fff}" +
    "#gmk-input{flex:1;border:1px solid #ddd;border-radius:999px;padding:10px 14px;font-size:14px;outline:none}" +
    "#gmk-send{border:0;background:#ff7a1a;color:#fff;border-radius:50%;width:42px;height:42px;font-size:17px;cursor:pointer;flex:none}" +
    ".gmk-typing{color:#999;font-size:13px;padding:4px 2px}";
  document.head.appendChild(css);

  var btn = document.createElement("button");
  btn.id = "gmk-btn";
  btn.innerHTML = "💬";
  btn.setAttribute("aria-label", "Chat karein");
  document.body.appendChild(btn);

  var box = document.createElement("div");
  box.id = "gmk-box";
  box.innerHTML =
    '<div id="gmk-head"><b>Good Morning Kids</b>' +
    "<small>🟢 Support online hai — kuch bhi poochiye</small></div>" +
    '<div id="gmk-log"></div>' +
    '<div id="gmk-quick"></div>' +
    '<a id="gmk-wa" target="_blank" rel="noopener">WhatsApp par baat karein</a>' +
    '<div id="gmk-form"><input id="gmk-input" placeholder="Apna sawal likhiye..." autocomplete="off">' +
    '<button id="gmk-send" aria-label="Bhejein">➤</button></div>';
  document.body.appendChild(box);

  var log = box.querySelector("#gmk-log");
  var quick = box.querySelector("#gmk-quick");
  var input = box.querySelector("#gmk-input");
  var waLink = box.querySelector("#gmk-wa");
  var greeted = false;

  function esc(t) {
    return t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }
  function linkify(t) {
    return esc(t).replace(/(https?:\/\/[^\s]+)/g, '<a href="$1" target="_blank" rel="noopener">$1</a>');
  }
  function add(role, text) {
    var d = document.createElement("div");
    d.className = "gmk-msg " + (role === "user" ? "gmk-me" : "gmk-bot");
    d.innerHTML = linkify(text);
    log.appendChild(d);
    log.scrollTop = log.scrollHeight;
    updateWa();
  }
  function updateWa() {
    var last = history.filter(function (h) { return h.role === "user"; }).slice(-1)[0];
    var text = last
      ? "Namaste! Website chat se aa raha hun. Mera sawal: " + last.text
      : "Namaste! Mujhe kuch poochna hai.";
    waLink.href = "https://wa.me/" + WA + "?text=" + encodeURIComponent(text);
  }
  updateWa();

  var QUICK = [
    "Christmas Pack ka price?",
    "Order kaise karun?",
    "Website banwane ka charge?",
    "Free tools kahan hain?"
  ];
  QUICK.forEach(function (q) {
    var c = document.createElement("button");
    c.className = "gmk-chip";
    c.textContent = q;
    c.onclick = function () { send(q); };
    quick.appendChild(c);
  });

  function send(text) {
    text = (text || "").trim();
    if (!text) return;
    add("user", text);
    history.push({ role: "user", text: text });
    input.value = "";
    var typing = document.createElement("div");
    typing.className = "gmk-typing";
    typing.textContent = "Support likh raha hai...";
    log.appendChild(typing);
    log.scrollTop = log.scrollHeight;
    fetch(API, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: text,
        history: history.slice(-7, -1),
        page: location.href
      })
    })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        typing.remove();
        var reply = (d && d.reply) ||
          "Maaf kijiye, kuch dikkat ho gayi. WhatsApp +91 8543083014 par pooch lijiye. 🙏";
        add("bot", reply);
        history.push({ role: "bot", text: reply });
      })
      .catch(function () {
        typing.remove();
        add("bot", "Network dikkat hai. WhatsApp +91 8543083014 par seedha pooch lijiye. 🙏");
      });
  }

  box.querySelector("#gmk-send").onclick = function () { send(input.value); };
  input.addEventListener("keydown", function (e) {
    if (e.key === "Enter") send(input.value);
  });

  btn.onclick = function () {
    var open = box.style.display === "flex";
    box.style.display = open ? "none" : "flex";
    btn.innerHTML = open ? "💬" : "✕";
    if (!open && !greeted) {
      greeted = true;
      add("bot",
        "Namaste! 🙏 Main Good Morning Kids ki support team se hun. " +
        "Kids printable packs, free tools, ya website/Google profile " +
        "service — kuch bhi poochiye. Order karna ho to bas bata dijiye!");
    }
    if (!open) input.focus();
  };
})();
