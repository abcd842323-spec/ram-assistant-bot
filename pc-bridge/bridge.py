#!/usr/bin/env python3
"""
Ram PC Bridge — Telegram se apne PC par AI agent chalao.

Phone par Telegram bot ko message bhejo -> ye script PC par `agy`
(Antigravity CLI, FREE, pehle se installed) ko chalata hai aur
jawab wapas Telegram par bhejta hai.

Runner order (config me badal sakte ho):
  1. agy     - primary, FREE, pehle se installed + signed in (mxo)
  2. claude  - fallback, SIRF tab jab Claude Pro (Rs 1,999/mo) ho.
              Free plan par Claude Code sign-in par ruk jata hai.
  3. gemini  - fallback, FREE AI Studio key chahiye (250 req/day,
              Flash only). Key config.json ya GEMINI_API_KEY env se.

DEPENDENCIES: koi nahi. Sirf Python 3.8+ standard library.
  (python-telegram-bot install karne ki zaroorat NAHI hai.)

SECURITY:
  - Sirf ek Telegram user (owner_id, config me) se baat karta hai.
    Baaki sab ko ignore karta hai, jawab bhi nahi deta.
  - Khatarnak kaam (delete / format / deploy / force-push...) se
    pehle Telegram par Approve/Deny puchega. Bina haan ke nahi hoga.
  - Bot token sirf config.json me hota hai, jo SIRF tumhare PC par
    rehta hai. Kabhi chat me, GitHub par, kisi ko mat bhejo.

Chalane ke liye: start-bridge.bat par double-click karo.

GUI CONTROL (v1.1): agent-desktop (Vercel, free, Apache-2.0) se PC ki
screen control — /screen /apps /ui /click /type /press /launch /gui.
Dimaag wahi runner hota hai; agent-desktop me koi model nahi hota.
PC on + screen unlocked hona chahiye, aur bridge tumhare logged-in
session me chal raha hona chahiye (service ki tarah nahi).
"""

import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import gui

VERSION = "1.1.0"

# ---------------------------------------------------------------- config

DEFAULT_CONFIG = {
    "telegram_bot_token": "PASTE_YOUR_BOT_TOKEN_HERE",
    "owner_id": 5802852969,
    "runner": "agy",
    "workdir": "",
    "timeout_seconds": 600,
    "gemini_api_key": "",
    "gui_command": "agent-desktop",
    "gui_max_steps": 8,
}


def load_config(path):
    """config.json padho; missing keys ko defaults se bharo."""
    cfg = dict(DEFAULT_CONFIG)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            user_cfg = json.load(f)
        if not isinstance(user_cfg, dict):
            raise ValueError("config.json ek JSON object hona chahiye")
        cfg.update(user_cfg)
    cfg["owner_id"] = int(cfg["owner_id"])
    cfg["timeout_seconds"] = int(cfg.get("timeout_seconds") or 600)
    return cfg


# ---------------------------------------------------------------- telegram api (stdlib only)

class TelegramAPI:
    """Telegram Bot API ka chhota sa client — urllib se, koi dependency nahi."""

    def __init__(self, token):
        self.base = "https://api.telegram.org/bot" + token

    def _post(self, method, data):
        body = urllib.parse.urlencode(data).encode("utf-8")
        req = urllib.request.Request(self.base + "/" + method, data=body)
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def get_updates(self, offset=None, timeout=30):
        data = {"timeout": timeout}
        if offset is not None:
            data["offset"] = offset
        try:
            result = self._post("getUpdates", data)
        except (urllib.error.URLError, TimeoutError, OSError):
            return []
        if not result.get("ok"):
            return []
        return result.get("result", [])

    def send_message(self, chat_id, text, reply_markup=None):
        data = {"chat_id": chat_id, "text": text}
        if reply_markup is not None:
            data["reply_markup"] = json.dumps(reply_markup)
        try:
            return self._post("sendMessage", data)
        except (urllib.error.URLError, TimeoutError, OSError):
            return None

    def send_photo(self, chat_id, photo_path, caption=None):
        """Photo bhejo — multipart/form-data, stdlib only."""
        import uuid
        boundary = "----RamBridge" + uuid.uuid4().hex
        try:
            with open(photo_path, "rb") as f:
                photo_bytes = f.read()
        except OSError:
            return None
        filename = os.path.basename(photo_path)
        body = []
        body.append(("--" + boundary).encode())
        body.append(
            ('Content-Disposition: form-data; name="chat_id"').encode())
        body.append(b"")
        body.append(str(chat_id).encode())
        if caption:
            body.append(("--" + boundary).encode())
            body.append(
                ('Content-Disposition: form-data; name="caption"').encode())
            body.append(b"")
            body.append(str(caption).encode())
        body.append(("--" + boundary).encode())
        body.append(
            ('Content-Disposition: form-data; name="photo"; '
             'filename="%s"' % filename).encode())
        body.append(b"Content-Type: image/png")
        body.append(b"")
        body.append(photo_bytes)
        body.append(("--" + boundary + "--").encode())
        data = b"\r\n".join(body) + b"\r\n"
        req = urllib.request.Request(
            self.base + "/sendPhoto", data=data,
            headers={"Content-Type":
                     "multipart/form-data; boundary=" + boundary})
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, OSError):
            return None

    def answer_callback(self, callback_query_id, text=""):
        try:
            return self._post(
                "answerCallbackQuery",
                {"callback_query_id": callback_query_id, "text": text},
            )
        except (urllib.error.URLError, TimeoutError, OSError):
            return None

    def edit_message_text(self, chat_id, message_id, text):
        try:
            return self._post(
                "editMessageText",
                {"chat_id": chat_id, "message_id": message_id, "text": text},
            )
        except (urllib.error.URLError, TimeoutError, OSError):
            return None


# ---------------------------------------------------------------- destructive-command guard

# In patterns par match hote hi pehle Telegram par approval mangi jayegi.
DESTRUCTIVE_PATTERNS = [
    r"\brm\s+(-[a-z]*r[a-z]*|--recursive)\b",          # rm -rf / rm -r
    r"\bdel\s+/[sq]\b",                                # del /s, del /q
    r"\bformat\s+[a-z]:",                              # format C:
    r"\bshutdown\b",
    r"\b(restart|reboot)\b",
    r"\bdeploy\b",
    r"\bgit\s+push\b.*--force",                        # force push
    r"\bdrop\s+(table|database)\b",
    r"\bdelete\s+(from|database)\b",
    r"\bremove-item\b.*-recurse",                      # PowerShell recursive delete
    r"\brmdir\s+/[sq]\b",
    r"\buninstall\b",
    r"\breset\s+--hard\b",
    r"\bclean\s+-fdx\b",
    r"\bmkfs\b",
    r"\bdd\s+if=",                                     # dd disk write
]

DESTRUCTIVE_RE = re.compile("|".join("(?:%s)" % p for p in DESTRUCTIVE_PATTERNS),
                            re.IGNORECASE)


def is_destructive(text):
    """True = pehle approval chahiye, bina haan ke mat chalao."""
    return bool(DESTRUCTIVE_RE.search(text or ""))


# ---------------------------------------------------------------- runners

RUNNERS = ("agy", "claude", "gemini")


def build_command(runner, prompt):
    """Runner ke liye headless (non-interactive) command banao."""
    if runner == "agy":
        return ["agy", "-p", prompt]
    if runner == "claude":
        return ["claude", "-p", prompt]
    if runner == "gemini":
        return ["gemini", "-p", prompt]
    raise ValueError("Unknown runner: %r (agy/claude/gemini me se chuno)" % runner)


def runner_available(runner):
    return shutil.which(runner) is not None


def run_task(runner, prompt, config, runner_fn=None):
    """Task chalao, (output, returncode) wapas do. Output kata hua milega."""
    env = dict(os.environ)
    if runner == "gemini":
        key = env.get("GEMINI_API_KEY") or config.get("gemini_api_key") or ""
        if not key:
            return ("Gemini CLI ko free AI Studio key chahiye.\n"
                    "aistudio.google.com se key banao aur config.json me "
                    "gemini_api_key me daalo, ya GEMINI_API_KEY env var set karo.\n"
                    "Free key = 250 requests/day, Flash model only.", 2)
        env["GEMINI_API_KEY"] = key

    cmd = build_command(runner, prompt)
    workdir = config.get("workdir") or None
    timeout = config.get("timeout_seconds", 600)

    if runner_fn is not None:  # tests ke liye injection
        return runner_fn(cmd, workdir, timeout, env)

    try:
        proc = subprocess.run(
            cmd,
            cwd=workdir,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except FileNotFoundError:
        return ("%s command nahi mila. Pehle install karo (SETUP.md dekho)."
                % runner, 127)
    except subprocess.TimeoutExpired:
        return ("Task %d second me pura nahi hua, rok diya gaya. "
                "Chhota task bhejo ya timeout_seconds badhao."
                % timeout, 124)

    out = (proc.stdout or "") + (proc.stderr or "")
    out = out.strip()
    if not out:
        out = "(koi output nahi aaya, exit code %d)" % proc.returncode
    return out, proc.returncode


def chunk_text(text, limit=3800):
    """Telegram ka 4096-char limit — lambe jawab ko tukdon me todo."""
    if len(text) <= limit:
        return [text]
    chunks, start = [], 0
    while start < len(text):
        end = min(start + limit, len(text))
        # line break par todna behtar hai
        if end < len(text):
            nl = text.rfind("\n", start, end)
            if nl > start:
                end = nl + 1
        chunks.append(text[start:end])
        start = end
    return chunks


# ---------------------------------------------------------------- bridge logic

HELP_TEXT = (
    "Ram PC Bridge v%s — phone se PC control.\n\n"
    "Bas message likho, PC par %s chalega aur jawab yahin aayega.\n\n"
    "Commands:\n"
    "/status - PC + runner ki haalat\n"
    "/use agy|claude|gemini - runner badlo\n"
    "/cancel - pending approval radd karo\n"
    "/help - ye madad\n\n"
    "GUI control (screen dekhna + click karna):\n"
    "/screen - screen ka screenshot bhejo\n"
    "/apps - khuli apps ki list\n"
    "/ui [app] - screen ke buttons/fields ki list (ref ke saath)\n"
    "/click @sid:e5 - list wale ref par click karo\n"
    "/type @sid:e5 text - field me text bharo\n"
    "/press return - keyboard key dabao\n"
    "/launch notepad - app kholo\n"
    "/gui <kaam> - agent khud screen dekh kar kaam kare (max 8 steps)\n\n"
    "Khatarnak kaam (delete/deploy/force-push...) se pehle main\n"
    "Approve/Deny puchunga. PC band hote hi bridge band."
)


class Bridge:
    def __init__(self, config, api, runner_fn=None):
        self.config = config
        self.api = api
        self.runner = config.get("runner", "agy")
        self.runner_fn = runner_fn
        self.pending = {}  # approval_id -> {"chat_id","prompt","message_id"}
        self.last_snapshot = None  # /ui ka aakhri result (ref check ke liye)

    # -- helpers ------------------------------------------------------
    def reply(self, chat_id, text):
        for chunk in chunk_text(text):
            self.api.send_message(chat_id, chunk)

    def is_owner(self, user_id):
        return user_id == self.config["owner_id"]

    # -- commands -----------------------------------------------------
    def cmd_status(self, chat_id):
        lines = ["PC Bridge status:", "Runner: %s" % self.runner]
        for r in RUNNERS:
            state = "installed" if runner_available(r) else "NOT installed"
            lines.append("  %s: %s" % (r, state))
        if self.runner == "claude":
            lines.append("Note: Claude Code ko Pro (Rs 1,999/mo) chahiye.")
        if self.runner == "gemini":
            key = os.environ.get("GEMINI_API_KEY") or self.config.get("gemini_api_key")
            lines.append("Gemini key: %s" % ("set hai" if key else "NAHI hai"))
        gui_cmd = self.config.get("gui_command", gui.DEFAULT_GUI_COMMAND)
        lines.append("GUI (agent-desktop): %s"
                     % ("installed" if gui.gui_available(gui_cmd)
                        else "NOT installed — gui-agent-install.bat chalao"))
        lines.append("Pending approval: %d" % len(self.pending))
        self.reply(chat_id, "\n".join(lines))

    def cmd_use(self, chat_id, arg):
        arg = (arg or "").strip().lower()
        if arg not in RUNNERS:
            self.reply(chat_id, "Runner inme se chuno: agy, claude, gemini.\n"
                                "Jaise: /use gemini")
            return
        if not runner_available(arg) and self.runner_fn is None:
            self.reply(chat_id, "%s installed nahi lag raha. Phir bhi set kar "
                                "diya — /status se check karo." % arg)
        self.runner = arg
        self.reply(chat_id, "Runner badal diya: %s" % arg)

    # -- GUI control --------------------------------------------------
    def _gui_cmd(self):
        return self.config.get("gui_command", gui.DEFAULT_GUI_COMMAND)

    def _ask_gui_approval(self, chat_id, question, pending):
        """Approve/Deny buttons ke saath approval mango. Returns approval_id."""
        approval_id = "appr-%d" % int(time.time() * 1000)
        self.pending[approval_id] = pending
        markup = {"inline_keyboard": [[
            {"text": "Haan, karo", "callback_data": "approve:" + approval_id},
            {"text": "Nahi, ruko", "callback_data": "deny:" + approval_id},
        ]]}
        self.api.send_message(chat_id, question, reply_markup=markup)
        return approval_id

    def cmd_screen(self, chat_id):
        self.api.send_message(chat_id, "Screenshot le raha hoon... 📸")
        ok, path = gui.take_screenshot(cmd=self._gui_cmd())
        if not ok:
            self.reply(chat_id, "Screenshot nahi le paya:\n%s" % path)
            return
        result = self.api.send_photo(chat_id, path, caption="PC ki screen")
        if result is None:
            self.reply(chat_id, "Screenshot liya, par Telegram par bhejne me "
                                "error aaya. File: %s" % path)
            return
        try:
            os.remove(path)
        except OSError:
            pass

    def cmd_apps(self, chat_id):
        ok, names = gui.list_apps(cmd=self._gui_cmd())
        if not ok:
            self.reply(chat_id, "Apps ki list nahi mili:\n%s" % names)
            return
        if not names:
            self.reply(chat_id, "Koi GUI app khuli nahi dikh rahi.")
            return
        self.reply(chat_id, "Khuli apps:\n- " + "\n- ".join(names[:30]))

    def cmd_ui(self, chat_id, app):
        self.api.send_message(chat_id, "Screen padh raha hoon... 🔍")
        ok, snap = gui.snapshot(app=app or None, cmd=self._gui_cmd())
        if not ok:
            self.reply(chat_id, "Screen padh nahi paya:\n%s" % snap)
            return
        self.last_snapshot = snap
        text = snap.get("text") or "(koi clickable element nahi mila)"
        self.reply(chat_id, "Screen — %s\n"
                            "Click karne ke liye /click <ref> likho, "
                            "jaise /click %s\n\n%s"
                   % (snap.get("app") or "desktop",
                      (snap["elements"][0]["ref"]
                       if snap.get("elements") else "@...:e1"), text))

    def cmd_click(self, chat_id, ref):
        ref = (ref or "").strip()
        if not ref.startswith("@"):
            self.reply(chat_id, "Ref aise likho: /click @sid:e5\n"
                                "Pehle /ui chalao, wahan se ref copy karo.")
            return
        element = gui.find_element(self.last_snapshot, ref)
        if element is None:
            self.reply(chat_id, "Ye ref aakhri /ui list me nahi mila.\n"
                                "Pehle /ui chalao, phir usi list ka ref do.")
            return
        if gui.is_dangerous_element(element):
            self._ask_gui_approval(
                chat_id,
                "YE KHATARNAK LAG RAHA HAI — is par click karun?\n\n"
                "%s (%s)\n\nBina tumhari haan ke nahi karunga."
                % (element.get("name"), element.get("role")),
                {"kind": "gui_click", "chat_id": chat_id,
                 "action": {"action": "click", "ref": ref}})
            return
        ok, msg = gui.click_ref(ref, cmd=self._gui_cmd())
        self.reply(chat_id, msg)

    def cmd_type(self, chat_id, arg):
        parts = (arg or "").split(None, 1)
        if len(parts) < 2 or not parts[0].startswith("@"):
            self.reply(chat_id, "Aise likho: /type @sid:e5 likhne wala text\n"
                                "Pehle /ui chalao, wahan se ref copy karo.")
            return
        ref, text = parts[0], parts[1]
        if gui.find_element(self.last_snapshot, ref) is None:
            self.reply(chat_id, "Ye ref aakhri /ui list me nahi mila.\n"
                                "Pehle /ui chalao, phir usi list ka ref do.")
            return
        ok, msg = gui.type_ref(ref, text, cmd=self._gui_cmd())
        self.reply(chat_id, msg)

    def cmd_press(self, chat_id, combo):
        if not (combo or "").strip():
            self.reply(chat_id, "Aise likho: /press return\n"
                                "(return, escape, tab, lctrl+s ...)")
            return
        ok, msg = gui.press_key(combo, cmd=self._gui_cmd())
        self.reply(chat_id, msg)

    def cmd_launch(self, chat_id, name):
        if not (name or "").strip():
            self.reply(chat_id, "Aise likho: /launch notepad")
            return
        ok, msg = gui.launch_app(name.strip(), cmd=self._gui_cmd())
        self.reply(chat_id, msg)

    def _gui_step_timeout_config(self):
        cfg = dict(self.config)
        cfg["timeout_seconds"] = min(int(cfg.get("timeout_seconds", 600)), 120)
        return cfg

    def run_gui_loop(self, chat_id, task, start_step=0):
        """GUI task: snapshot -> runner action -> execute, max N steps.

        Khatarnak click aaye to approval mangkar ruk jata hai; approve
        hone par handle_callback wapas yahin se continue karta hai.
        """
        max_steps = int(self.config.get("gui_max_steps",
                                        gui.DEFAULT_GUI_MAX_STEPS))
        step = start_step
        while step < max_steps:
            step += 1
            ok, snap = gui.snapshot(cmd=self._gui_cmd())
            if not ok:
                self.reply(chat_id, "GUI task ruk gaya — screen padh nahi "
                                    "paya:\n%s" % snap)
                return
            self.last_snapshot = snap
            prompt = gui.build_gui_prompt(task, step, max_steps,
                                          snap.get("text") or "")
            output, code = run_task(self.runner, prompt,
                                    self._gui_step_timeout_config(),
                                    self.runner_fn)
            if code != 0:
                self.reply(chat_id, "GUI task ruk gaya — runner ne jawab "
                                    "nahi diya (exit %d):\n%s"
                           % (code, output[:1000]))
                return
            action, err = gui.parse_gui_action(output)
            if action is None:
                self.reply(chat_id, "GUI task ruk gaya — runner ka action "
                                    "samajh nahi aaya: %s\nJawab tha: %s"
                           % (err, output[:500]))
                return
            name = action["action"]
            if name in ("done", "stop"):
                self.reply(chat_id, "%s\n%s"
                           % ("Ho gaya ✅" if name == "done" else "Ruk gaya ⏸",
                              action.get("summary") or ""))
                return
            if name == "click":
                element = gui.find_element(snap, action.get("ref"))
                if element is None:
                    self.reply(chat_id, "GUI task ruk gaya — runner ne galat "
                                        "ref diya: %s" % action.get("ref"))
                    return
                if gui.is_dangerous_element(element):
                    self._ask_gui_approval(
                        chat_id,
                        "GUI task step %d: YE KHATARNAK LAG RAHA HAI — "
                        "is par click karun?\n\n%s (%s)\n\nTask: %s"
                        % (step, element.get("name"),
                           element.get("role"), task),
                        {"kind": "gui_loop", "chat_id": chat_id,
                         "task": task, "step": step,
                         "action": action})
                    return
                ok, msg = gui.click_ref(action["ref"], cmd=self._gui_cmd())
            elif name == "type":
                ok, msg = gui.type_ref(action["ref"], action.get("text", ""),
                                       cmd=self._gui_cmd())
            else:  # press
                ok, msg = gui.press_key(action.get("key", ""),
                                        cmd=self._gui_cmd())
            self.api.send_message(chat_id, "Step %d: %s — %s"
                                  % (step, name, "ok ✅" if ok else msg))
            if not ok:
                self.reply(chat_id, "GUI task ruk gaya: %s" % msg)
                return
        self.reply(chat_id, "Max %d steps ho gaye, task adhoora hai.\n"
                            "Chhota task bhejo ya /gui dobara chalao."
                   % max_steps)

    def cmd_gui(self, chat_id, task):
        task = (task or "").strip()
        if not task:
            self.reply(chat_id, "Aise likho: /gui notepad kholo aur hello likho\n"
                                "(agent screen dekh kar khud click karega, "
                                "max 8 steps)")
            return
        if not gui.gui_available(self._gui_cmd()):
            self.reply(chat_id, "agent-desktop installed nahi hai.\n"
                                "Pehle gui-agent-install.bat chalao (SETUP.md dekho).")
            return
        if is_destructive(task):
            self._ask_gui_approval(
                chat_id,
                "YE KHATARNAK LAG RAHA HAI, pehle confirm karo:\n\n%s\n\n"
                "Bina tumhari haan ke nahi chalega." % task,
                {"kind": "gui_start", "chat_id": chat_id, "task": task})
            return
        self.api.send_message(chat_id, "GUI task shuru — screen dekh raha "
                                       "hoon... 🖱️")
        self.run_gui_loop(chat_id, task)

    # -- task flow ----------------------------------------------------
    def handle_task(self, chat_id, prompt):
        if is_destructive(prompt):
            approval_id = "appr-%d" % int(time.time() * 1000)
            self.pending[approval_id] = {
                "kind": "task", "chat_id": chat_id, "prompt": prompt,
            }
            markup = {"inline_keyboard": [[
                {"text": "Haan, karo", "callback_data": "approve:" + approval_id},
                {"text": "Nahi, ruko", "callback_data": "deny:" + approval_id},
            ]]}
            self.api.send_message(
                chat_id,
                "YE KHATARNAK LAG RAHA HAI, pehle confirm karo:\n\n%s\n\n"
                "Bina tumhari haan ke nahi chalega." % prompt,
                reply_markup=markup,
            )
            return
        self.run_and_reply(chat_id, prompt)

    def run_and_reply(self, chat_id, prompt):
        self.api.send_message(chat_id, "Chal raha hai (%s)... ⏳" % self.runner)
        output, code = run_task(self.runner, prompt, self.config, self.runner_fn)
        if code != 0:
            output = "Exit code %d\n%s" % (code, output)
        self.reply(chat_id, output)

    def handle_callback(self, callback):
        query_id = callback.get("id", "")
        data = callback.get("data", "")
        user = callback.get("from", {})
        if not self.is_owner(user.get("id")):
            self.api.answer_callback(query_id, "Tum owner nahi ho.")
            return
        action, _, approval_id = data.partition(":")
        pending = self.pending.pop(approval_id, None)
        if pending is None:
            self.api.answer_callback(query_id, "Ye approval ab valid nahi hai.")
            return
        chat_id = pending["chat_id"]
        kind = pending.get("kind", "task")
        if action == "approve":
            self.api.answer_callback(query_id, "Approved — chala raha hoon.")
            if kind == "task":
                self.run_and_reply(chat_id, pending["prompt"])
            elif kind == "gui_start":
                self.api.send_message(chat_id, "GUI task shuru — screen dekh "
                                               "raha hoon... 🖱️")
                self.run_gui_loop(chat_id, pending["task"])
            elif kind == "gui_click":
                act = pending["action"]
                ok, msg = gui.click_ref(act["ref"], cmd=self._gui_cmd())
                self.reply(chat_id, msg)
            elif kind == "gui_loop":
                act = pending["action"]
                ok, msg = gui.click_ref(act["ref"], cmd=self._gui_cmd())
                self.api.send_message(chat_id, "Step %d: click — %s"
                                      % (pending["step"],
                                         "ok ✅" if ok else msg))
                if ok:
                    self.run_gui_loop(chat_id, pending["task"],
                                      start_step=pending["step"])
                else:
                    self.reply(chat_id, "GUI task ruk gaya: %s" % msg)
        else:
            self.api.answer_callback(query_id, "Radd kar diya.")
            self.api.send_message(chat_id, "Radd kar diya — kuch nahi chalaya.")

    # -- update routing -----------------------------------------------
    def handle_update(self, update):
        if "callback_query" in update:
            self.handle_callback(update["callback_query"])
            return
        msg = update.get("message") or {}
        user = msg.get("from", {})
        if not self.is_owner(user.get("id")):
            return  # owner nahi hai to bilkul ignore, jawab bhi nahi
        chat_id = msg.get("chat", {}).get("id")
        text = (msg.get("text") or "").strip()
        if not chat_id or not text:
            return
        if text.startswith("/"):
            parts = text.split(None, 1)
            cmd = parts[0].split("@")[0].lower()
            arg = parts[1] if len(parts) > 1 else ""
            if cmd == "/start" or cmd == "/help":
                self.reply(chat_id, HELP_TEXT % (VERSION, self.runner))
            elif cmd == "/status":
                self.cmd_status(chat_id)
            elif cmd == "/use":
                self.cmd_use(chat_id, arg)
            elif cmd == "/cancel":
                self.pending.clear()
                self.reply(chat_id, "Pending approvals radd kar diye.")
            elif cmd == "/screen":
                self.cmd_screen(chat_id)
            elif cmd == "/apps":
                self.cmd_apps(chat_id)
            elif cmd == "/ui":
                self.cmd_ui(chat_id, arg)
            elif cmd == "/click":
                self.cmd_click(chat_id, arg)
            elif cmd == "/type":
                self.cmd_type(chat_id, arg)
            elif cmd == "/press":
                self.cmd_press(chat_id, arg)
            elif cmd == "/launch":
                self.cmd_launch(chat_id, arg)
            elif cmd == "/gui":
                self.cmd_gui(chat_id, arg)
            else:
                self.reply(chat_id, "Ye command nahi janta. /help likho.")
            return
        self.handle_task(chat_id, text)

    def poll_forever(self):
        offset = None
        print("Ram PC Bridge v%s chal raha hai. Runner: %s"
              % (VERSION, self.runner), flush=True)
        print("Band karne ke liye Ctrl+C dabao.", flush=True)
        while True:
            updates = self.api.get_updates(offset=offset, timeout=30)
            for update in updates:
                offset = update["update_id"] + 1
                try:
                    self.handle_update(update)
                except Exception as exc:  # ek message se bridge na mare
                    print("Update handle karte waqt error: %r" % exc, flush=True)
            time.sleep(0.5)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    cfg_path = os.path.join(here, "config.json")
    try:
        config = load_config(cfg_path)
    except Exception as exc:
        print("config.json padhne me error: %s" % exc)
        print("config.example.json ko copy karke config.json banao.")
        return 1
    token = config.get("telegram_bot_token", "")
    if not token or token.startswith("PASTE_"):
        print("ERROR: config.json me telegram_bot_token nahi bhara.")
        print("BotFather se bot banao, token config.json me daalo (SETUP.md dekho).")
        return 1
    api = TelegramAPI(token)
    bridge = Bridge(config, api)
    try:
        bridge.poll_forever()
    except KeyboardInterrupt:
        print("\nBridge band ho gaya.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
