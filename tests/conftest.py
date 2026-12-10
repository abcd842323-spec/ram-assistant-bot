"""Pytest setup — bot folder ko path me daalo, test env vars set karo."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Firestore kabhi na chhedo — tests hamesha local JSON backend use karein.
os.environ.setdefault("STORE_BACKEND", "local")
# Asli token kabhi test me na aaye — dummy token.
os.environ.setdefault("TELEGRAM_BOT_TOKEN", "123456:TESTTOKEN")
# Gemini key default off rakho — fallback tests khud set/unset karte hain.
os.environ.pop("GEMINI_API_KEY", None)


def pytest_configure(config):
    config.addinivalue_line(
        "markers", "live: needs live internet (skips on network failure)"
    )
