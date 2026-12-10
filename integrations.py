"""
Ram Assistant Bot — optional integrations (GitHub + Render)

GitHub public repos bina key ke bhi dikhte hain; private repos ke liye
GITHUB_PAT chahiye. Render ke liye RENDER_API_KEY chahiye.
Key na ho to code chupchaap "kaise enable karein" wala jawab deta hai,
kabhi crash nahi karta. Keys kabhi code me mat likho, kabhi chat me mat bhejo.

  GITHUB_PAT     — github.com/settings/tokens par banao (classic, repo scope)
  RENDER_API_KEY — dashboard.render.com -> Account Settings -> API Keys

Sirf stdlib urllib — koi naya package nahi.
"""

import json
import os
import urllib.error
import urllib.request

_USER_AGENT = {"User-Agent": "RamAssistantBot/1.0 (Ram Mahadev personal bot)"}
_GITHUB_API = "https://api.github.com"
_RENDER_API = "https://api.render.com/v1"

RENDER_ENABLE_TEXT = (
    "☁️ Render API key nahi lagi hai.\n\n"
    "Enable karne ke liye:\n"
    "1) dashboard.render.com kholo → Account Settings → API Keys\n"
    "   → 'Create API Key' — key copy karo.\n"
    "2) Render → ram-assistant-bot → Environment → Add:\n"
    "   RENDER_API_KEY = <key>\n"
    "3) Save karte hi service dobara deploy hogi — phir /render status try karo.\n\n"
    "⚠️ Key kabhi chat me mat bhejo, sirf Render ke Environment me daalo."
)


def _get_json(url, token=None, timeout=15):
    """GET, JSON parse. token None ho to bina Authorization (public API). Error par exception."""
    headers = {
        "User-Agent": _USER_AGENT["User-Agent"],
        "Accept": "application/json",
    }
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _short(text, limit=70):
    text = (text or "").strip().replace("\n", " ")
    return text if len(text) <= limit else text[:limit].rstrip() + "…"


# --- GitHub ---


def github_repos_text():
    """Ram ke repos + latest commit. PAT ho to private bhi; na ho to
    public API se public repos (koi key nahi chahiye). Kabhi exception nahi deta."""
    token = os.environ.get("GITHUB_PAT", "").strip()
    public_only = not token
    try:
        if token:
            repos = _get_json(
                _GITHUB_API + "/user/repos?per_page=20&sort=updated&type=owner",
                token,
            )
        else:
            # Public fallback — abcd842323-spec ke public repos, bina key ke.
            repos = _get_json(
                _GITHUB_API + "/users/abcd842323-spec/repos?per_page=20&sort=updated&type=public",
                None,
            )
    except urllib.error.HTTPError as e:
        if e.code in (401, 403) and token:
            return (
                "🐙 GitHub token galat hai ya expire ho gaya (401/403).\n"
                "github.com/settings/tokens par naya token banao (repo scope) "
                "aur Render me GITHUB_PAT update karo."
            )
        if e.code == 403 and not token:
            return (
                "🐙 GitHub public limit (60 requests/hr) khatam ho gaya. "
                "Thodi der baad /github repos dobara try karo, ya GITHUB_PAT lagao."
            )
        return (
            "🐙 GitHub se jawab nahi mil paya (HTTP "
            + str(e.code)
            + "). Thodi der baad /github repos dobara try karo."
        )
    except Exception:
        return (
            "🐙 GitHub se jawab nahi mil paya (network problem). "
            "Thodi der baad /github repos dobara try karo."
        )
    if not repos:
        return "🐙 GitHub par koi repo nahi mila."
    lines = ["🐙 GitHub repos (public, latest update pehle):"] if public_only else ["🐙 GitHub repos (latest update pehle):"]
    for repo in repos[:10]:
        name = repo.get("name", "?")
        owner = (repo.get("owner") or {}).get("login", "")
        commit_msg = ""
        try:
            commits = _get_json(
                _GITHUB_API + "/repos/" + owner + "/" + name + "/commits?per_page=1",
                token,
                timeout=10,
            )
            if commits:
                commit_msg = _short((commits[0].get("commit") or {}).get("message", ""))
        except Exception:
            commit_msg = ""
        line = "• " + name
        if commit_msg:
            line += " — " + commit_msg
        lines.append(line)
    lines.append("\nTotal repos: " + str(len(repos)) + " (pehle 10 dikhaye).")
    if public_only:
        lines.append("(Public repos only — private repos ke liye GITHUB_PAT lagao.)")
    return "\n".join(lines)


# --- Render ---


def render_services_text():
    """Render services + last deploy state. Key na ho to enable instructions.
    Kabhi exception nahi deta."""
    token = os.environ.get("RENDER_API_KEY", "").strip()
    if not token:
        return RENDER_ENABLE_TEXT
    try:
        data = _get_json(_RENDER_API + "/services?limit=20", token)
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            return (
                "☁️ Render API key galat hai ya expire ho gayi (401/403).\n"
                "dashboard.render.com → Account Settings → API Keys par "
                "nayi key banao aur Render me RENDER_API_KEY update karo."
            )
        return (
            "☁️ Render se jawab nahi mil paya (HTTP "
            + str(e.code)
            + "). Thodi der baad /render status dobara try karo."
        )
    except Exception:
        return (
            "☁️ Render se jawab nahi mil paya (network problem). "
            "Thodi der baad /render status dobara try karo."
        )
    services = data if isinstance(data, list) else []
    if not services:
        return "☁️ Render par koi service nahi mili."
    lines = ["☁️ Render services:"]
    for item in services[:10]:
        svc = item.get("service") or {}
        name = svc.get("name", "?")
        svc_type = svc.get("type", "")
        service_id = svc.get("id", "")
        deploy_info = ""
        if service_id:
            try:
                deploys = _get_json(
                    _RENDER_API + "/services/" + service_id + "/deploys?limit=1",
                    token,
                    timeout=10,
                )
                if deploys:
                    d = deploys[0].get("deploy") or {}
                    status = d.get("status", "?")
                    commit = ((d.get("commit") or {}).get("id", "") or "")[:7]
                    deploy_info = " — last deploy: " + status
                    if commit:
                        deploy_info += " (" + commit + ")"
            except Exception:
                deploy_info = ""
        line = "• " + name
        if svc_type:
            line += " (" + svc_type + ")"
        line += deploy_info
        lines.append(line)
    return "\n".join(lines)
