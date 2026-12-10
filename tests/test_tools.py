"""tools.py ke tests — calculator, mausam, wiki, time, kholo.

Live API tests network fail hone par SKIP hote hain (fail nahi) —
baaki sab deterministic unit tests hain (mocked HTTP).
"""
import datetime

import pytest

import tools


# --- calculator ---


@pytest.mark.parametrize(
    "expr,expected",
    [
        ("2+3*4", 14),
        ("(2+3)*4", 20),
        ("10/4", 2.5),
        ("2**10", 1024),
        ("10%3", 1),
        ("7//2", 3),
        ("-5+3", -2),
        ("1,50,000+50,000", 200000),
        ("150000*15*7.1/100", 159750.0),
        ("2.5*4", 10.0),
    ],
)
def test_calc_value(expr, expected):
    assert tools.calc_value(expr) == expected


@pytest.mark.parametrize(
    "expr",
    [
        "2+os.system('x')",
        "__import__('os')",
        "open('/etc/passwd').read()",
        "lambda x: x",
        "[1, 2, 3]",
        "2**99999",  # power bahut bada
        "",
    ],
)
def test_calc_value_rejects_unsafe(expr):
    with pytest.raises((ValueError, SyntaxError)):
        tools.calc_value(expr)


def test_calc_value_zero_division():
    with pytest.raises(ZeroDivisionError):
        tools.calc_value("1/0")


def test_calc_text():
    assert tools.calc_text("2+2") == "🧮 2+2 = 4"
    assert tools.calc_text("10/4") == "🧮 10/4 = 2.5"
    assert "Zero se divide" in tools.calc_text("1/0")
    assert "nahi kar paya" in tools.calc_text("hello")
    assert "Likho: /calc" in tools.calc_text("")
    assert "nahi kar paya" in tools.calc_text("2+")


# --- mausam (mocked HTTP) ---


def _fake_weather_http(url, timeout=12):
    if "geocoding-api" in url:
        return {
            "results": [
                {
                    "name": "Sonbhadra",
                    "country": "India",
                    "latitude": 24.0,
                    "longitude": 83.0,
                }
            ]
        }
    return {
        "current": {
            "temperature_2m": 25.5,
            "relative_humidity_2m": 60,
            "weather_code": 1,
            "wind_speed_10m": 10.0,
        }
    }


def test_weather_text_ok(monkeypatch):
    monkeypatch.setattr(tools, "_http_get_json", _fake_weather_http)
    text = tools.weather_text("Sonbhadra")
    assert "Sonbhadra" in text
    assert "25.5°C" in text
    assert "halke baadal" in text
    assert "60%" in text
    assert "10.0 km/h" in text


def test_weather_city_not_found(monkeypatch):
    monkeypatch.setattr(
        tools, "_http_get_json", lambda url, timeout=12: {"results": []}
    )
    assert "nahi mili" in tools.weather_text("Xyzabcq")


def test_weather_network_fail(monkeypatch):
    def boom(url, timeout=12):
        raise ConnectionError("down")

    monkeypatch.setattr(tools, "_http_get_json", boom)
    assert "network problem" in tools.weather_text("Sonbhadra")


# --- wikipedia (mocked HTTP) ---


def test_wiki_text_ok(monkeypatch):
    monkeypatch.setattr(
        tools,
        "_http_get_json",
        lambda url, timeout=12: {
            "extract": "Taj Mahal is an ivory-white marble mausoleum in Agra, India.",
            "content_urls": {
                "desktop": {"page": "https://en.wikipedia.org/wiki/Taj_Mahal"}
            },
        },
    )
    text = tools.wiki_text("Taj Mahal")
    assert "Taj Mahal is an ivory-white marble mausoleum" in text
    assert "https://en.wikipedia.org/wiki/Taj_Mahal" in text


def test_wiki_text_long_extract_shortened(monkeypatch):
    long_extract = "Pehla sentence. " + "x" * 600 + " Aakhri sentence."
    monkeypatch.setattr(
        tools,
        "_http_get_json",
        lambda url, timeout=12: {"extract": long_extract, "content_urls": {}},
    )
    text = tools.wiki_text("kuch")
    assert len(text) < 600
    assert text.startswith("📚 Pehla sentence.")


def test_wiki_not_found(monkeypatch):
    monkeypatch.setattr(tools, "fetch_wiki_summary", lambda topic: None)
    assert "nahi mila" in tools.wiki_text("Xyzabcq")


def test_wiki_network_fail(monkeypatch):
    def boom(topic):
        raise ConnectionError("down")

    monkeypatch.setattr(tools, "fetch_wiki_summary", boom)
    assert "network problem" in tools.wiki_text("Taj Mahal")


def test_wiki_404_returns_none(monkeypatch):
    import urllib.error

    def fake_get(url, timeout=12):
        raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)

    monkeypatch.setattr(tools, "_http_get_json", fake_get)
    assert tools.fetch_wiki_summary("Xyzabcq") is None


# --- IST time ---


def test_ist_time_text():
    fixed = datetime.datetime(2026, 12, 10, 14, 30, tzinfo=tools.IST)
    text = tools.ist_time_text(fixed)
    assert "Thursday" in text
    assert "10 December 2026" in text
    assert "02:30 PM IST" in text


# --- kholo ---


def test_kholo_links_all_https():
    assert len(tools.KHOLO_LINKS) == 9
    assert all(url.startswith("https://") for _, url in tools.KHOLO_LINKS)


@pytest.mark.parametrize(
    "query,expected",
    [
        ("youtube", "https://www.youtube.com/"),
        ("yt", "https://www.youtube.com/"),
        ("gmail", "https://mail.google.com/"),
        ("blogger", "https://www.blogger.com/"),
        ("truelancer", "https://www.truelancer.com/"),
        ("github", "https://github.com/"),
        ("render", "https://dashboard.render.com/"),
        ("chatgpt", "https://chatgpt.com/"),
        ("claude", "https://claude.ai/"),
        ("Google", "https://www.google.com/"),
    ],
)
def test_find_kholo_link(query, expected):
    assert tools.find_kholo_link(query)[1] == expected


def test_find_kholo_link_unknown():
    assert tools.find_kholo_link("facebook") is None
    assert tools.find_kholo_link("") is None
    assert tools.find_kholo_link("   ") is None


def test_kholo_note_states_limit():
    assert "phone ki app" in tools.KHOLO_NOTE
    assert "browser" in tools.KHOLO_NOTE


# --- LIVE API tests (network fail -> skip, not fail) ---


@pytest.mark.live
def test_live_weather_sonbhadra():
    try:
        place = tools.geocode_city("Sonbhadra")
    except Exception as e:
        pytest.skip(f"network unavailable: {e}")
    assert place is not None
    assert isinstance(place["latitude"], float)
    assert isinstance(place["longitude"], float)
    try:
        cur = tools.fetch_current_weather(place["latitude"], place["longitude"])
    except Exception as e:
        pytest.skip(f"network unavailable: {e}")
    assert "temperature_2m" in cur


@pytest.mark.live
def test_live_wiki_taj_mahal():
    try:
        data = tools.fetch_wiki_summary("Taj Mahal")
    except Exception as e:
        pytest.skip(f"network unavailable: {e}")
    assert data is not None
    assert data.get("extract")
    assert "Taj Mahal" in data["extract"]
