#!/usr/bin/env python3
"""
GUI control — agent-desktop (Vercel Labs, Apache-2.0) se PC ki screen control.

agent-desktop me koi AI model NAHI hota. Wo sirf OS ke accessibility
tree se UI padhta hai (kaunsa button/kis field ka naam kya hai) aur
click/type karta hai. "Dimaag" bridge ka runner hota hai (agy / Gemini
free) — wo tree dekh kar batata hai kis element par kya karna hai.

Isliye is module ko chalane ke liye na GPU chahiye, na paid API key:
  - agent-desktop: `npm install -g agent-desktop` (Windows 10 1809+)
  - Dimaag: bridge ka runner (agy free / Gemini free key)

Commands (verify kiye gaye, agent-desktop 1.4.1, 10 Dec 2026):
  snapshot [--app NAME] [-i] [--compact]   — UI tree JSON, refs ke saath
  screenshot [PATH]                        — PNG file me screenshot
  click <@sid:eN>                          — element par click
  type <@sid:eN> [TEXT]                    — field me text bharo
  press <combo>                            — return / escape / lctrl+s ...
  launch <APP> [--activate]                — app kholo
  list-apps / list-windows                 — khuli apps / windows
  close-app <APP>                          — app band karo
  status                                   — health check

Har command ek JSON envelope deta hai:
  ok=true  -> {"ok": true, "command": ..., "data": {...}}
  ok=false -> {"ok": false, "command": ..., "error": {"code", "message",
               "suggestion"}} — message + suggestion user ko dikhao.

DEPENDENCIES: koi nahi. Sirf Python 3.8+ standard library.
"""

import json
import os
import re
import shutil
import subprocess
import tempfile

DEFAULT_GUI_COMMAND = "agent-desktop"
DEFAULT_GUI_MAX_STEPS = 8

# Snapshot kitna bada ho sakta hai (Telegram + runner context ke liye)
MAX_SNAPSHOT_ELEMENTS = 60
MAX_SNAPSHOT_CHARS = 3500

# In shabdon wala element (Delete, Pay, Buy...) par click karne se pehle
# bridge hamesha Telegram par Approve/Deny puchega.
DANGEROUS_ELEMENT_WORDS = [
    "delete", "remove", "pay", "buy", "purchase", "checkout",
    "place order", "confirm order", "send money", "transfer",
    "withdraw", "format", "uninstall", "empty trash", "reset",
    "subscribe", "confirm payment", "erase", "factory reset",
]

DANGEROUS_PRESS = ["ctrl+alt+del", "ctrl+alt+delete"]

GUI_ACTIONS = ("click", "type", "press", "done", "stop")


# ---------------------------------------------------------------- low level

def gui_available(cmd=DEFAULT_GUI_COMMAND):
    """agent-desktop command mil raha hai ya nahi."""
    return shutil.which(cmd) is not None


def _default_exec(argv, timeout):
    """argv chalao, (stdout, returncode) do. Tests isko fake karte hain."""
    try:
        proc = subprocess.run(
            argv, capture_output=True, text=True, timeout=timeout,
        )
    except FileNotFoundError:
        return "", 127
    except subprocess.TimeoutExpired:
        return "", 124
    return proc.stdout or "", proc.returncode


def run_gui_cmd(cmd, args, timeout=30, exec_fn=None):
    """agent-desktop <args...> chalao.

    Returns (ok, data, error_text):
      ok=True  -> data = envelope ka "data" dict
      ok=False -> error_text = user ko dikhane layak wajah
    exec_fn(argv, timeout) -> (stdout, returncode); tests ke liye.
    """
    argv = [cmd] + list(args)
    run = exec_fn or _default_exec
    try:
        stdout, code = run(argv, timeout)
    except Exception as exc:  # noqa: BLE001 - koi bhi exec error
        return False, None, "GUI command chalane me error: %s" % exc
    if code == 127:
        return False, None, (
            "agent-desktop nahi mila. Pehle gui-agent-install.bat "
            "chalao (SETUP.md dekho).")
    if not (stdout or "").strip():
        return False, None, "agent-desktop se koi jawab nahi aaya."
    try:
        envelope = json.loads(stdout)
    except ValueError:
        return False, None, (
            "agent-desktop ka jawab samajh nahi aaya: %s"
            % (stdout or "")[:200])
    if not isinstance(envelope, dict):
        return False, None, "agent-desktop ka jawab galat format me hai."
    if envelope.get("ok"):
        return True, envelope.get("data") or {}, ""
    err = envelope.get("error") or {}
    msg = err.get("message") or "GUI command fail ho gaya."
    suggestion = err.get("suggestion") or ""
    if suggestion:
        msg = "%s (%s)" % (msg, suggestion)
    return False, None, msg


# ---------------------------------------------------------------- snapshot

def _flatten_tree(node, out, depth=0):
    """Tree ke nodes ko flat list me badlo: ref, role, name, actions."""
    if not isinstance(node, dict) or len(out) >= MAX_SNAPSHOT_ELEMENTS:
        return
    ref = node.get("ref_id") or node.get("ref") or ""
    role = node.get("role") or ""
    name = node.get("name") or ""
    actions = node.get("available_actions") or []
    if ref and role:
        out.append({"ref": ref, "role": role, "name": name,
                    "actions": list(actions)})
    for child in node.get("children") or []:
        _flatten_tree(child, out, depth + 1)


def render_elements(elements):
    """Elements ko ek line each, runner/Telegram ke liye."""
    lines = []
    for el in elements:
        actions = ",".join(el.get("actions") or []) or "-"
        name = (el.get("name") or "").strip()
        lines.append("%s | %s | %s | %s" % (
            el["ref"], el.get("role", ""), name, actions))
    return "\n".join(lines)


def snapshot(app=None, cmd=DEFAULT_GUI_COMMAND, timeout=30, exec_fn=None):
    """UI tree lo. Returns (ok, result_dict_or_error_string).

    result: {"snapshot_id", "app", "elements": [...], "text": "..."}
    """
    args = ["snapshot", "-i", "--compact"]
    if app:
        args += ["--app", app]
    ok, data, err = run_gui_cmd(cmd, args, timeout=timeout, exec_fn=exec_fn)
    if not ok:
        return False, err
    tree = (data or {}).get("tree") or {}
    elements = []
    _flatten_tree(tree, elements)
    text = render_elements(elements)
    if len(text) > MAX_SNAPSHOT_CHARS:
        text = text[:MAX_SNAPSHOT_CHARS] + "\n... (aur elements hain, /ui dobara chalao)"
    return True, {
        "snapshot_id": (data or {}).get("snapshot_id") or "",
        "app": (data or {}).get("app") or (app or ""),
        "elements": elements,
        "text": text,
    }


def find_element(snapshot_result, ref):
    """Snapshot ke elements me ref dhoondo. None = nahi mila."""
    if not snapshot_result:
        return None
    for el in snapshot_result.get("elements") or []:
        if el.get("ref") == ref:
            return el
    return None


def is_dangerous_element(element):
    """Element ka naam khatarnak kaam jaisa hai? (Delete/Pay/Buy...)"""
    name = (element or {}).get("name") or ""
    low = name.lower()
    return any(w in low for w in DANGEROUS_ELEMENT_WORDS)


# ---------------------------------------------------------------- actions

def take_screenshot(path=None, app=None, cmd=DEFAULT_GUI_COMMAND,
                    timeout=30, exec_fn=None):
    """Screenshot lo. path na do to temp file banta hai.
    Returns (ok, filepath_or_error)."""
    if path is None:
        path = os.path.join(tempfile.gettempdir(), "ram-bridge-screen.png")
    args = ["screenshot", path]
    if app:
        args += ["--app", app]
    ok, _data, err = run_gui_cmd(cmd, args, timeout=timeout, exec_fn=exec_fn)
    if not ok:
        return False, err
    return True, path


def click_ref(ref, cmd=DEFAULT_GUI_COMMAND, timeout=30, exec_fn=None):
    ok, _data, err = run_gui_cmd(cmd, ["click", ref],
                                 timeout=timeout, exec_fn=exec_fn)
    return (True, "Click ho gaya: %s" % ref) if ok else (False, err)


def type_ref(ref, text, cmd=DEFAULT_GUI_COMMAND, timeout=30, exec_fn=None):
    ok, _data, err = run_gui_cmd(cmd, ["type", ref, text],
                                 timeout=timeout, exec_fn=exec_fn)
    return (True, "Type ho gaya: %s" % ref) if ok else (False, err)


def press_key(combo, cmd=DEFAULT_GUI_COMMAND, timeout=30, exec_fn=None):
    combo = (combo or "").strip().lower()
    if combo in DANGEROUS_PRESS:
        return False, "Ye key combo block hai: %s" % combo
    ok, _data, err = run_gui_cmd(cmd, ["press", combo],
                                 timeout=timeout, exec_fn=exec_fn)
    return (True, "Key dabayi: %s" % combo) if ok else (False, err)


def launch_app(name, cmd=DEFAULT_GUI_COMMAND, timeout=30, exec_fn=None):
    ok, _data, err = run_gui_cmd(cmd, ["launch", name, "--activate"],
                                 timeout=timeout, exec_fn=exec_fn)
    return (True, "App khul rahi hai: %s" % name) if ok else (False, err)


def close_app(name, cmd=DEFAULT_GUI_COMMAND, timeout=30, exec_fn=None):
    ok, _data, err = run_gui_cmd(cmd, ["close-app", name],
                                 timeout=timeout, exec_fn=exec_fn)
    return (True, "App band ho gayi: %s" % name) if ok else (False, err)


def list_apps(cmd=DEFAULT_GUI_COMMAND, timeout=30, exec_fn=None):
    """Khuli GUI apps ki list. Returns (ok, [names] or error)."""
    ok, data, err = run_gui_cmd(cmd, ["list-apps"],
                                timeout=timeout, exec_fn=exec_fn)
    if not ok:
        return False, err
    apps = (data or {}).get("apps") or (data or {}).get("applications") or []
    names = []
    for a in apps:
        if isinstance(a, dict):
            names.append(a.get("name") or a.get("app") or str(a))
        else:
            names.append(str(a))
    return True, names


# ---------------------------------------------------------------- /gui loop

def build_gui_prompt(task, step, max_steps, snapshot_text):
    """Runner ko snapshot + task dekar ek JSON action mangna."""
    return (
        "Tum ek Windows PC ke GUI agent ho. Task: %s\n"
        "Step %d of %d. Screen ke clickable elements neeche hain "
        "(ref | role | naam | actions):\n\n%s\n\n"
        "Sirf ek JSON object me jawab do, aur kuch nahi:\n"
        '{"action":"click","ref":"@sid:e5"} — button/link par click\n'
        '{"action":"type","ref":"@sid:e5","text":"likhne wala text"} — field me text bharo\n'
        '{"action":"press","key":"return"} — keyboard: return, escape, tab, lctrl+s, lctrl+c\n'
        '{"action":"done","summary":"kya ho gaya, ek line me"}\n'
        '{"action":"stop","summary":"kyun ruk gaya, ek line me"}\n'
        "Rules: ek step me ek hi action; ref hamesha upar wali list se lo, "
        "guess mat karo; jo element list me nahi hai wo click mat karo; "
        "agar task pura ho gaya to done, agar aage badhna impossible hai "
        "to stop."
        % (task, step, max_steps, snapshot_text)
    )


_JSON_RE = re.compile(r"\{.*\}", re.DOTALL)


def parse_gui_action(text):
    """Runner ke jawab se JSON action nikalo.

    Returns (action_dict, error_string). action_dict None = samajh nahi aaya.
    """
    if not text:
        return None, "Runner ne kuch nahi bheja."
    match = _JSON_RE.search(text)
    if not match:
        return None, "Runner ke jawab me JSON action nahi mila."
    try:
        action = json.loads(match.group(0))
    except ValueError:
        return None, "Runner ka JSON samajh nahi aaya."
    if not isinstance(action, dict):
        return None, "Runner ka JSON object nahi hai."
    name = str(action.get("action") or "").strip().lower()
    if name not in GUI_ACTIONS:
        return None, "Unknown action: %r (click/type/press/done/stop me se chuno)" % name
    if name in ("click", "type") and not action.get("ref"):
        return None, "%s ke liye ref chahiye." % name
    if name == "type" and action.get("text") is None:
        return None, "type ke liye text chahiye."
    if name == "press" and not action.get("key"):
        return None, "press ke liye key chahiye."
    action["action"] = name
    return action, ""
