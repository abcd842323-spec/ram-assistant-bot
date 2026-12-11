/* Mahesh Kumar — Customer Support Chat Widget
   Embed: <script src="https://ram-assistant-bot.onrender.com/widget.js" defer></script>
   Features: AI jawab, quick replies, typing indicator, WhatsApp handoff
   (chat summary ke saath), mobile responsive, koi dependency nahi. */
(function () {
  if (window.__gmkSupportLoaded) return;
  window.__gmkSupportLoaded = true;

  var API = "https://ram-assistant-bot.onrender.com/api/support";
  var WA = "918543083014";
  var history = [];

  /* Page ke hisab se greeting + quick replies:
     cape page = US customers, English; agency page = creators;
     baaki sab = default Hinglish. */
  var PAGE = location.href.toLowerCase();
  var PROFILE = {
    greeting:
      "Namaste! 🙏 Main Mahesh Kumar ki support team se hun. " +
      "Kids printable packs, free tools, ya website/Google profile " +
      "service — kuch bhi poochiye. Order karna ho to bas bata dijiye!",
    quick: [
      "Christmas Pack ka price?",
      "Order kaise karun?",
      "Website banwane ka charge?",
      "Free tools kahan hain?"
    ],
    waDefault: "Namaste! Mujhe kuch poochna hai.",
    waPrefix: "Namaste! Website chat se aa raha hun. Mera sawal: "
  };
  if (PAGE.indexOf("pet-tree-cape") !== -1) {
    PROFILE = {
      greeting:
        "Hi! 👋 Questions about the Pet Christmas Tree Cape — " +
        "price, size or delivery? Ask me here, or tap WhatsApp below.",
      quick: [
        "Pet cape price?",
        "Pet cape size and delivery?",
        "How to order?"
      ],
      waDefault: "Hi! I have a question about the Pet Christmas Tree Cape.",
      waPrefix: "Hi! Coming from the website chat. My question: "
    };
  } else if (PAGE.indexOf("hindi-seekho") !== -1) {
    PROFILE = {
      greeting:
        "Namaste! 🙏 Hindi Seekho ke baare me kuch poochna hai — free " +
        "lessons, plan price ya payment? Bas likh dijiye!",
      quick: [
        "Hindi Seekho plan price?",
        "Free lessons kaun se hain?",
        "Payment kaise karun?"
      ],
      waDefault: "Namaste! Mujhe Hindi Seekho App ke baare me poochna hai.",
      waPrefix: "Namaste! Website chat se aa raha hun. Mera sawal: "
    };
  } else if (
    PAGE.indexOf("free-online-tools") !== -1 ||
    PAGE.indexOf("converter") !== -1 ||
    PAGE.indexOf("compressor") !== -1 ||
    PAGE.indexOf("calculator") !== -1
  ) {
    PROFILE = {
      greeting:
        "Hi! 👋 Need help with this free tool, or looking for another " +
        "calculator or converter? Ask me here.",
      quick: [
        "Is this tool free?",
        "More free tools?",
        "How do I use this tool?"
      ],
      waDefault: "Hi! I have a question about your free tools.",
      waPrefix: "Hi! Coming from the website chat. My question: "
    };
  } else if (PAGE.indexOf("goodmorningkidsrhymes") !== -1) {
    PROFILE = {
      greeting:
        "Namaste! 🙏 Kids printable packs ke baare me kuch poochna " +
        "hai — price, order ya delivery? Bas likh dijiye!",
      quick: [
        "Christmas Pack ka price?",
        "Order kaise karun?",
        "Free tools kahan hain?"
      ],
      waDefault: "Namaste! Mujhe kids printable pack ke baare me poochna hai.",
      waPrefix: "Namaste! Website chat se aa raha hun. Mera sawal: "
    };
  } else if (PAGE.indexOf("agency") !== -1) {
    PROFILE = {
      greeting:
        "Namaste! 🙏 Creator Agency ke baare me kuch poochna hai — " +
        "joining, brand deals, sab bata dunga. Bas likh dijiye!",
      quick: [
        "Agency joining fee?",
        "Agency join kaise karun?",
        "Brand deal kaise milega?"
      ],
      waDefault: "Namaste! Mujhe Creator Agency ke baare me poochna hai.",
      waPrefix: "Namaste! Website chat se aa raha hun. Mera sawal: "
    };
  }

  var css = document.createElement("style");
  css.textContent =
    "#gmk-btn{position:fixed;right:16px;bottom:16px;z-index:99999;width:60px;height:60px;border-radius:50%;border:3px solid #f2c94c;background:#fff;padding:0;cursor:pointer;box-shadow:0 4px 16px rgba(0,0,0,.3);overflow:hidden}" +
    "#gmk-btn img{width:100%;height:100%;object-fit:cover;display:block}" +
    "#gmk-head{display:flex;align-items:center;gap:10px}" +
    "#gmk-head img{width:42px;height:42px;border-radius:50%;background:#fff;object-fit:cover}" +
    ".gmk-card{background:#fff;border:1px solid #d9e0f2;border-radius:14px;overflow:hidden;margin:6px 0;max-width:92%}" +
    ".gmk-card img.ph{width:100%;display:block}" +
    ".gmk-card .bd{padding:10px 12px}" +
    ".gmk-card b{font-size:15px;color:#222}" +
    ".gmk-card .ds{font-size:13px;color:#555;margin:3px 0}" +
    ".gmk-card .pr{font-size:15px;font-weight:700;color:#8a6408}" +
    ".gmk-pay{border-top:1px dashed #d9e0f2;margin-top:10px;padding-top:10px;text-align:center}" +
    ".gmk-pay img.qr{width:180px;height:180px}" +
    ".gmk-pay .upi{font-size:13px;color:#333;margin:6px 0}" +
    ".gmk-done{display:block;width:100%;border:0;background:#25d366;color:#fff;border-radius:999px;padding:10px;font-size:14px;font-weight:600;cursor:pointer;margin-top:8px}" +
    ".gmk-alt{font-size:12.5px;color:#555;margin-top:8px}" +
    "#gmk-btn:hover{background:#0b1026}" +
    "#gmk-box{position:fixed;right:16px;bottom:86px;z-index:99999;width:min(360px,calc(100vw - 24px));height:min(520px,calc(100vh - 110px));background:#fff;border-radius:16px;box-shadow:0 8px 32px rgba(0,0,0,.28);display:none;flex-direction:column;overflow:hidden;font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif}" +
    "#gmk-head{background:#141c3d;color:#fff;padding:12px 16px}" +
    "#gmk-head b{font-size:16px;display:block}" +
    "#gmk-head small{opacity:.92;font-size:12px}" +
    "#gmk-log{flex:1;overflow-y:auto;padding:12px;background:#f4f6fc}" +
    ".gmk-msg{max-width:85%;padding:9px 12px;border-radius:14px;margin:6px 0;font-size:14px;line-height:1.45;white-space:pre-wrap;word-break:break-word}" +
    ".gmk-bot{background:#fff;border:1px solid #d9e0f2;border-bottom-left-radius:4px;color:#222}" +
    ".gmk-me{background:#141c3d;color:#fff;margin-left:auto;border-bottom-right-radius:4px}" +
    ".gmk-msg a{color:#0b5fff}" +
    ".gmk-me a{color:#fff;text-decoration:underline}" +
    "#gmk-quick{padding:6px 10px;display:flex;flex-wrap:wrap;gap:6px;background:#f4f6fc}" +
    ".gmk-chip{border:1px solid #b8860b;background:#fff;color:#8a6408;border-radius:999px;padding:6px 11px;font-size:12.5px;cursor:pointer}" +
    ".gmk-chip:hover{background:#fdf3d7}" +
    "#gmk-wa{display:block;text-align:center;background:#25d366;color:#fff;text-decoration:none;padding:10px;font-size:14px;font-weight:600}" +
    "#gmk-form{display:flex;gap:8px;padding:10px;border-top:1px solid #f0e2d6;background:#fff}" +
    "#gmk-input{flex:1;border:1px solid #ddd;border-radius:999px;padding:10px 14px;font-size:14px;outline:none}" +
    "#gmk-send{border:0;background:#141c3d;color:#fff;border-radius:50%;width:42px;height:42px;font-size:17px;cursor:pointer;flex:none}" +
    ".gmk-typing{color:#999;font-size:13px;padding:4px 2px}" +
    "#gmk-label{position:fixed;right:88px;bottom:30px;z-index:99999;background:#0b1026;color:#f2c94c;font-weight:700;font-size:14px;padding:10px 16px;border-radius:999px;box-shadow:0 6px 20px rgba(0,0,0,.35);cursor:pointer;font-family:system-ui,sans-serif;animation:gmkbob 2s ease-in-out infinite}" +
    "@keyframes gmkbob{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}" +
    "#gmk-btn{animation:gmkpulse 2s infinite}" +
    "@keyframes gmkpulse{0%{box-shadow:0 0 0 0 rgba(242,201,76,.55)}70%{box-shadow:0 0 0 16px rgba(242,201,76,0)}100%{box-shadow:0 0 0 0 rgba(242,201,76,0)}}" +
    "#gmk-bubble{position:fixed;right:16px;bottom:92px;z-index:99999;width:min(270px,calc(100vw - 32px));background:#fff;color:#16213a;border-radius:16px;border-bottom-right-radius:4px;box-shadow:0 10px 32px rgba(0,0,0,.3);padding:14px 16px;font-family:system-ui,sans-serif;font-size:14.5px;line-height:1.5;display:none;cursor:pointer}" +
    "#gmk-bubble b{color:#8a6408}";
  document.head.appendChild(css);

  var btn = document.createElement("button");
  btn.id = "gmk-btn";
  btn.innerHTML = '<img src="https://ram-assistant-bot.onrender.com/widget-assets/avatar.png" alt="Support">';
  btn.setAttribute("aria-label", "Chat karein");
  document.body.appendChild(btn);

  var box = document.createElement("div");
  box.id = "gmk-box";
  box.innerHTML =
    '<div id="gmk-head"><img src="https://ram-assistant-bot.onrender.com/widget-assets/avatar.png" alt="">' +
    '<div><b>Mahesh Kumar</b>' +
    '<small>🟢 Support online hai — kuch bhi poochiye</small></div></div>' +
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
      ? PROFILE.waPrefix + last.text
      : PROFILE.waDefault;
    waLink.href = "https://wa.me/" + WA + "?text=" + encodeURIComponent(text);
  }
  updateWa();

  PROFILE.quick.forEach(function (q) {
    var c = document.createElement("button");
    c.className = "gmk-chip";
    c.textContent = q;
    c.onclick = function () { send(q); };
    quick.appendChild(c);
  });

  function addCard(card) {
    if (!card) return;
    var d = document.createElement('div');
    d.className = 'gmk-card';
    var pay = card.payment || {};
    d.innerHTML =
      '<img class="ph" src="' + card.image + '" alt="">' +
      '<div class="bd"><b>' + esc(card.name) + '</b>' +
      '<div class="ds">' + esc(card.desc) + '</div>' +
      '<div class="pr">' + esc(card.price_label) + '</div>' +
      '<div class="gmk-pay">' +
      '<img class="qr" src="' + pay.qr_url + '" alt="UPI QR">' +
      '<div class="upi">UPI QR scan karke ₹' + pay.amount_inr +
      ' pay karein<br>UPI ID: <b>' + esc(pay.upi_id) + '</b></div>' +
      '<button class="gmk-done">Payment kar diya ✅</button>' +
      '<div class="gmk-alt">International: <a href="' + pay.payhip_link +
      '" target="_blank" rel="noopener">Payhip se buy karein</a>' +
      ' · PayPal: ' + esc(pay.paypal_email) + '</div>' +
      '</div></div>';
    log.appendChild(d);
    log.scrollTop = log.scrollHeight;
    d.querySelector('.gmk-done').onclick = function () {
      send('Maine ' + card.name + ' ke liye payment kar diya hai');
    };
  }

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
        if (d && d.card) addCard(d.card);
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

  var label = document.createElement('div');
  label.id = 'gmk-label';
  label.textContent = '💬 Chat karein';
  document.body.appendChild(label);
  var bubble = document.createElement('div');
  bubble.id = 'gmk-bubble';
  bubble.innerHTML = '<b>Namaste! 🙏</b> Kuch poochna hai ya kaam karwana hai? ' +
    'Yahan dabakar chat karein — price, product, sab jaankari milegi.';
  document.body.appendChild(bubble);
  setTimeout(function () {
    if (box.style.display !== 'flex') bubble.style.display = 'block';
  }, 2500);
  setTimeout(function () { bubble.style.display = 'none'; }, 14000);
  label.onclick = function () { btn.click(); };
  bubble.onclick = function () { bubble.style.display = 'none'; btn.click(); };

  btn.onclick = function () {
    var open = box.style.display === "flex";
    label.style.display = open ? 'block' : 'none';
    bubble.style.display = 'none';
    box.style.display = open ? "none" : "flex";
    btn.innerHTML = open ? '<img src="https://ram-assistant-bot.onrender.com/widget-assets/avatar.png" alt="Support">' : "✕";
    btn.style.fontSize = open ? "" : "22px";
    btn.style.color = "#c2540a";
    if (!open && !greeted) {
      greeted = true;
      add("bot", PROFILE.greeting);
    }
    if (!open) input.focus();
  };
})();
