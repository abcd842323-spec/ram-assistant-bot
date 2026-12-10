"""
Ram Assistant Bot — storage layer (Firestore + local fallback)

Notes, reminders aur file metadata Firestore me save hote hain
(project: good-morning-kids-17b08 — wahi project jo Morning Routine
Tracker use karta hai). Render free tier ki disk ephemeral hai, isliye
local JSON sirf fallback hai — Firestore na mile to bot phir bhi chalega.

Firestore collections (namespace: `assistant_bot_*`):
  assistant_bot_notes      — {time, tag, text, owner, created_at}
  assistant_bot_reminders  — {time, text, done, owner, created_at}
  assistant_bot_files      — {name, size_kb, telegram_file_id, time, owner, created_at}

File BYTES Firestore me nahi jate — Firestore document database hai.
File metadata (naam, size) Firestore me save hoti hai, lekin file khud
Render ki local disk (data/files/) par rehti hai. Render free tier par
restart/redeploy ke baad file bytes delete ho sakti hain — metadata
Firestore me safe rahegi, file dobara bhejni padegi. (Permanent file
storage ke liye Firebase Storage chahiye hota hai — is bot me nahi hai.)

Credentials — sirf env var se, kabhi hardcode mat karo:
  FIREBASE_CREDENTIALS_JSON — service account JSON, ek line me
      (Firebase console -> Project settings -> Service accounts ->
       Generate new private key). Render par env var me daalo.
  GOOGLE_APPLICATION_CREDENTIALS — service account file ka path
      (local run ke liye).
  STORE_BACKEND=local — Firestore band karke hamesha local JSON use karo.

Agar firebase-admin install nahi hai, ya credentials nahi mile, ya
Firestore se connect nahi ho paya — to bot bina ruke local JSON par
chalega (wahi data/notes.json, data/reminders.json jo pehle se tha).
Firestore security rules se farak nahi padta: Admin SDK rules bypass
karke kaam karta hai (service account se).
"""

import json
import os
import threading

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
FILES_DIR = os.path.join(DATA_DIR, "files")
NOTES_FILE = os.path.join(DATA_DIR, "notes.json")
REMINDERS_FILE = os.path.join(DATA_DIR, "reminders.json")

# Firestore collection names — tracker ki `users/...` collections se alag.
COLLECTION_NOTES = "assistant_bot_notes"
COLLECTION_REMINDERS = "assistant_bot_reminders"
COLLECTION_FILES = "assistant_bot_files"

FIREBASE_PROJECT_ID = "good-morning-kids-17b08"

_lock = threading.Lock()
_init_lock = threading.Lock()


def _load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def _save_json(path, data):
    with _lock:
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, path)


def _display_time(created_at, fallback=""):
    """Firestore timestamp ko 'DD Mon YYYY, HH:MM' me badlo."""
    if created_at is None:
        return fallback
    try:
        # DatetimeWithNanoseconds / datetime dono ko handle karo.
        dt = created_at
        if hasattr(dt, "astimezone"):
            try:
                from zoneinfo import ZoneInfo
                dt = dt.astimezone(ZoneInfo("Asia/Kolkata"))
            except Exception:
                pass
        return dt.strftime("%d %b %Y, %H:%M")
    except Exception:
        return fallback


class Store:
    """Notes/reminders/file-metadata ka storage.

    backend == "firestore" jab Firebase Admin SDK init ho gaya,
    warna "local" (data/*.json). API dono ke liye ek jaisi hai.
    """

    def __init__(self):
        self._db = None          # firestore client, ya None
        self._backend = None     # "firestore" | "local" | None (not tried)
        self._tried = False

    # --- backend detection (lazy, ek baar) ---

    @property
    def backend(self):
        self._ensure_init()
        return self._backend

    def _ensure_init(self):
        if self._tried:
            return
        with _init_lock:
            if self._tried:
                return
            self._tried = True
            if os.environ.get("STORE_BACKEND", "").strip().lower() == "local":
                print("[store] STORE_BACKEND=local — local JSON use kar raha hoon")
                self._backend = "local"
                return
            self._db = self._init_firestore()
            self._backend = "firestore" if self._db is not None else "local"
            if self._backend == "local":
                print("[store] Firestore nahi mila — local JSON fallback use kar raha hoon")

    def _init_firestore(self):
        """Firebase Admin SDK init karo. Fail ho to None wapas karo (crash mat karo)."""
        try:
            import firebase_admin
            from firebase_admin import credentials, firestore
        except ImportError:
            print("[store] firebase-admin install nahi hai — local fallback")
            return None

        try:
            if not firebase_admin._apps:
                cred = self._load_credentials(credentials)
                if cred is None:
                    return None
                firebase_admin.initialize_app(
                    cred, {"projectId": FIREBASE_PROJECT_ID}
                )
            return firestore.client()
        except Exception as e:
            print(f"[store] Firestore init fail ho gaya, local fallback: {e}")
            return None

    def _load_credentials(self, credentials):
        """Env var se service account credentials banao. Na mile to None."""
        inline = os.environ.get("FIREBASE_CREDENTIALS_JSON", "").strip()
        if inline:
            try:
                data = json.loads(inline)
                if not isinstance(data, dict) or "private_key" not in data:
                    print("[store] FIREBASE_CREDENTIALS_JSON service account JSON nahi lag raha")
                    return None
                return credentials.Certificate(data)
            except (json.JSONDecodeError, ValueError) as e:
                print(f"[store] FIREBASE_CREDENTIALS_JSON parse nahi hua: {e}")
                return None

        path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS", "").strip()
        if path:
            if not os.path.isfile(path):
                print(f"[store] GOOGLE_APPLICATION_CREDENTIALS file nahi mili: {path}")
                return None
            try:
                return credentials.Certificate(path)
            except Exception as e:
                print(f"[store] service account file load nahi hui: {e}")
                return None

        print("[store] Firebase credentials env var nahi mile "
              "(FIREBASE_CREDENTIALS_JSON / GOOGLE_APPLICATION_CREDENTIALS)")
        return None

    # --- generic helpers ---

    def _count(self, collection_name):
        """Collection me kitne documents hain (sirf #n dikhane ke liye)."""
        if self._db is None:
            return None
        try:
            result = self._db.collection(collection_name).count().get()
            return result[0][0].value
        except Exception:
            return None

    def _latest(self, collection_name, limit):
        """Naye pehle, limit tak documents. Firestore se ya [] (fail par)."""
        if self._db is None:
            return []
        try:
            from firebase_admin import firestore as _fs
            docs = (
                self._db.collection(collection_name)
                .order_by("created_at", direction=_fs.Query.DESCENDING)
                .limit(limit)
                .stream()
            )
            return [d.to_dict() or {} for d in docs]
        except Exception as e:
            print(f"[store] Firestore read fail ({collection_name}): {e}")
            return []

    # --- notes ---

    def add_note(self, text, tag="note"):
        """Note save karo. Return: total notes ki ginti (jitni pata chal sake)."""
        from datetime import datetime

        self._ensure_init()
        now = datetime.now().strftime("%d %b %Y, %H:%M")
        if self._db is not None:
            try:
                from firebase_admin import firestore as _fs
                self._db.collection(COLLECTION_NOTES).add(
                    {
                        "time": now,
                        "tag": tag,
                        "text": text,
                        "owner": 5802852969,
                        "created_at": _fs.SERVER_TIMESTAMP,
                    }
                )
                count = self._count(COLLECTION_NOTES)
                return count if count is not None else len(self.list_notes(1000))
            except Exception as e:
                print(f"[store] Firestore note save fail, local fallback: {e}")
                self._db = None
                self._backend = "local"
        notes = _load_json(NOTES_FILE, [])
        notes.append({"time": now, "tag": tag, "text": text})
        _save_json(NOTES_FILE, notes)
        return len(notes)

    def list_notes(self, limit=20):
        self._ensure_init()
        if self._db is not None:
            docs = self._latest(COLLECTION_NOTES, limit)
            out = []
            for d in docs:
                out.append(
                    {
                        "time": _display_time(d.get("created_at"), d.get("time", "")),
                        "tag": d.get("tag", "note"),
                        "text": d.get("text", ""),
                    }
                )
            if out:
                return out
            # Firestore khaali hai — purane local notes bhi dikha do (migration me madad).
            return _load_json(NOTES_FILE, [])[-limit:][::-1]
        return _load_json(NOTES_FILE, [])[-limit:][::-1]

    # --- reminders ---

    def add_reminder(self, text):
        from datetime import datetime

        self._ensure_init()
        now = datetime.now().strftime("%d %b %Y, %H:%M")
        if self._db is not None:
            try:
                from firebase_admin import firestore as _fs
                self._db.collection(COLLECTION_REMINDERS).add(
                    {
                        "time": now,
                        "text": text,
                        "done": False,
                        "owner": 5802852969,
                        "created_at": _fs.SERVER_TIMESTAMP,
                    }
                )
                count = self._count(COLLECTION_REMINDERS)
                return count if count is not None else len(self.list_reminders(1000))
            except Exception as e:
                print(f"[store] Firestore reminder save fail, local fallback: {e}")
                self._db = None
                self._backend = "local"
        rems = _load_json(REMINDERS_FILE, [])
        rems.append({"time": now, "text": text, "done": False})
        _save_json(REMINDERS_FILE, rems)
        return len(rems)

    def list_reminders(self, limit=20):
        self._ensure_init()
        if self._db is not None:
            docs = self._latest(COLLECTION_REMINDERS, limit)
            out = []
            for d in docs:
                out.append(
                    {
                        "time": _display_time(d.get("created_at"), d.get("time", "")),
                        "text": d.get("text", ""),
                        "done": bool(d.get("done", False)),
                    }
                )
            if out:
                return out
            return _load_json(REMINDERS_FILE, [])[-limit:][::-1]
        return _load_json(REMINDERS_FILE, [])[-limit:][::-1]

    # --- file metadata ---
    # File bytes local disk (data/files/) par hi rehte hain; Firestore me
    # sirf metadata jati hai — Render restart par bytes delete ho sakte
    # hain, metadata Firestore me safe rehti hai.

    def record_file(self, name, size_kb, telegram_file_id=""):
        from datetime import datetime

        self._ensure_init()
        now = datetime.now().strftime("%d %b %Y, %H:%M")
        if self._db is not None:
            try:
                from firebase_admin import firestore as _fs
                self._db.collection(COLLECTION_FILES).add(
                    {
                        "name": name,
                        "size_kb": size_kb,
                        "telegram_file_id": telegram_file_id,
                        "time": now,
                        "owner": 5802852969,
                        "created_at": _fs.SERVER_TIMESTAMP,
                    }
                )
            except Exception as e:
                print(f"[store] Firestore file metadata save fail: {e}")
                self._db = None
                self._backend = "local"

    def list_files(self, limit=30):
        """File list: Firestore metadata (agar hai) warna local disk scan."""
        self._ensure_init()
        if self._db is not None:
            docs = self._latest(COLLECTION_FILES, limit)
            names = [d.get("name", "") for d in docs if d.get("name")]
            if names:
                return names
        try:
            names = sorted(os.listdir(FILES_DIR))
        except FileNotFoundError:
            names = []
        return [n for n in names if n != ".gitkeep"]


# Ek shared instance — bot.py aur render_app.py dono yahi use karte hain.
store = Store()
