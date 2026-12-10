"""
Ram Assistant Bot — EXPERIMENTAL free video (Hugging Face ZeroGPU).

Ek public HF Space (Gradio API) se asli free video banane ki koshish.
VERIFIED 10 Dec 2026 (live probe):
  Space: ABPro123/wan22-zerogpu — Wan 2.2 (5B) text-to-video, Gradio 5.49.1
  API: POST {space}/gradio_api/queue/join {"data": [prompt, seed, duration],
       "fn_index": 0, "session_hash": ...} -> event_id
       GET  {space}/gradio_api/queue/data?session_hash=... (SSE events)
       file: GET {space}/gradio_api/file=<path>
  Anonymous join WORK karta hai (event_id milta hai, queue rank 0).
  LIMIT: ZeroGPU free quota ~5 min/day per user (free HF account + token);
  anonymous quota usse bhi kam/shared hai — probe me "180s requested vs
  117s left" quota error aaya tha. 1-sec clip ko ~180s GPU lagta hai.
  Isliye ye path REAL hai par UNRELIABLE — hamesha fail ho sakta hai.
  HF_TOKEN env set ho to us account ki apni quota use hoti hai
  (token: https://huggingface.co/settings/tokens — free account, no card).
  Koi card nahi chahiye. Flow/Veo/Kling PAID hain — unhe wire nahi kiya.

Flow: generate_video(prompt) -> (video_bytes, filename)
  Koi bhi failure/timeout par VideoGenError raise hota hai (Hinglish
  reason ke saath) — bot us par Manim prep fallback deta hai.
  Thread me chalane ke liye banaya gaya hai (bot turant reply de,
  video taiyaar hote hi bhej de).
"""
import json
import os
import secrets
import time
import urllib.error
import urllib.request

SPACE_URL = os.environ.get(
    "HF_VIDEO_SPACE", "https://ABPro123-wan22-zerogpu.hf.space"
).rstrip("/")
FN_INDEX = int(os.environ.get("HF_VIDEO_FN_INDEX", "0") or 0)
DEFAULT_DURATION = "1"  # seconds — sabse kam GPU quota kharch
DEFAULT_SEED = 42
MAX_VIDEO_BYTES = 20 * 1024 * 1024  # Telegram 50 MB se safe neeche
JOIN_TIMEOUT = 90  # cold start me join slow ho sakta hai
SSE_CHUNK_TIMEOUT = 60  # SSE stream par har chunk ke liye


class VideoGenError(Exception):
    """Free video nahi ban paya — .reason Hinglish me, Ram ko dikhane layak."""

    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


def _headers():
    headers = {
        "User-Agent": "RamAssistantBot/1.0 (free video probe)",
        "Content-Type": "application/json",
    }
    token = os.environ.get("HF_TOKEN", "").strip()
    if token:
        headers["Authorization"] = "Bearer " + token
    return headers


def _friendly_error(raw):
    raw = (raw or "").strip()
    if "ZeroGPU quota" in raw or "quota" in raw.lower():
        return (
            "🎬 Free GPU quota khatam ho gayi hai (HF ZeroGPU ~5 min/day). "
            "Kal dobara try karo — ya free Hugging Face account ka token "
            "(HF_TOKEN) Render me lagao, usse tumhari apni 5 min/day quota milti hai. "
            "Koi card nahi chahiye."
        )
    if raw:
        short = raw[:200]
        return "🎬 Free video service ne mana kar diya: " + short
    return "🎬 Free video service ne bina wajah bataye mana kar diya."


def _join(prompt, duration, seed):
    session_hash = secrets.token_hex(16)
    body = json.dumps(
        {
            "data": [prompt, seed, duration],
            "fn_index": FN_INDEX,
            "session_hash": session_hash,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        SPACE_URL + "/gradio_api/queue/join", data=body, headers=_headers()
    )
    try:
        with urllib.request.urlopen(req, timeout=JOIN_TIMEOUT) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise VideoGenError(_friendly_error("HTTP " + str(e.code)))
    except VideoGenError:
        raise
    except Exception:
        raise VideoGenError(
            "🎬 Free video service se connect nahi ho paya "
            "(Space down ya cold start slow hai). Thodi der baad dobara try karo."
        )
    event_id = payload.get("event_id")
    if not event_id:
        raise VideoGenError(_friendly_error(str(payload)[:200]))
    return session_hash, event_id


def _poll(session_hash, deadline):
    """SSE stream padho jab tak process_completed na aaye.
    Returns output.data[0] (file dict) ya VideoGenError."""
    req = urllib.request.Request(
        SPACE_URL + "/gradio_api/queue/data?session_hash=" + session_hash,
        headers=_headers(),
    )
    try:
        resp = urllib.request.urlopen(req, timeout=SSE_CHUNK_TIMEOUT)
    except Exception:
        raise VideoGenError(
            "🎬 Free video service se status nahi mil paya (network problem)."
        )
    buf = b""
    try:
        while time.time() < deadline:
            try:
                chunk = resp.read(4096)
            except Exception:
                break
            if not chunk:
                break
            buf += chunk
            while b"\n\n" in buf:
                event_raw, buf = buf.split(b"\n\n", 1)
                for line in event_raw.decode("utf-8", errors="replace").splitlines():
                    if not line.startswith("data:"):
                        continue
                    try:
                        event = json.loads(line[5:].strip())
                    except Exception:
                        continue
                    msg = event.get("msg")
                    if msg == "process_completed":
                        output = event.get("output") or {}
                        if not output.get("success", True):
                            raise VideoGenError(_friendly_error(str(output.get("error", ""))))
                        data = output.get("data") or []
                        if not data:
                            raise VideoGenError(_friendly_error("video file nahi mila"))
                        return data[0]
                    if msg == "close_stream":
                        raise VideoGenError(
                            "🎬 Free video service ne stream band kar diya — "
                            "video nahi ban paya."
                        )
                    # estimation / process_starts / process_generating: bas wait karo
        raise VideoGenError(
            "🎬 Video time par nahi bana (free GPU queue slow hai ya Space busy). "
            "Prep files upar hain — unse video baad me ban jayega."
        )
    finally:
        try:
            resp.close()
        except Exception:
            pass


def _download_file(file_info):
    """Gradio FileData se video bytes download karo (size-capped)."""
    if isinstance(file_info, dict):
        url = file_info.get("url") or ""
        if not url and file_info.get("path"):
            url = "/gradio_api/file=" + file_info["path"]
        filename = file_info.get("orig_name") or "video.mp4"
    else:
        url = str(file_info)
        filename = "video.mp4"
    if not url:
        raise VideoGenError(_friendly_error("video file ka link nahi mila"))
    if url.startswith("/"):
        url = SPACE_URL + url
    req = urllib.request.Request(url, headers=_headers())
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = resp.read(MAX_VIDEO_BYTES + 1)
    except Exception:
        raise VideoGenError("🎬 Video ban gaya, par download nahi ho paya.")
    if len(data) > MAX_VIDEO_BYTES:
        raise VideoGenError(
            "🎬 Video ban gaya par bahut bada hai (20 MB se zyada) — "
            "Telegram par nahi bhej sakta."
        )
    if len(data) < 1000:
        raise VideoGenError("🎬 Video file khaali/adhuri download hui.")
    return data, filename


def generate_video(prompt, duration=DEFAULT_DURATION, seed=DEFAULT_SEED,
                   timeout=720):
    """Free video banane ki poori koshish — success par (bytes, filename),
    kisi bhi failure par VideoGenError (Hinglish reason)."""
    prompt = (prompt or "").strip()
    if not prompt:
        raise VideoGenError("🎬 Video ke liye koi topic nahi diya.")
    if duration not in ("1", "2", "3", "5", "10"):
        duration = DEFAULT_DURATION
    deadline = time.time() + timeout
    session_hash, _event_id = _join(prompt, duration, seed)
    file_info = _poll(session_hash, deadline)
    return _download_file(file_info)
