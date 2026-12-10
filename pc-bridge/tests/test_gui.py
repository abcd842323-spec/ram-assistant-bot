"""Tests for gui.py + bridge GUI commands — stdlib unittest only.

Run:  python3 -m unittest discover -s tests -v
agent-desktop ko fake exec_fn se chalate hain; koi real GUI, koi
network, koi token nahi.
"""

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bridge
import gui
from test_bridge import FakeAPI, make_bridge, update, OWNER


def envelope(data):
    return json.dumps({"version": "2.7", "ok": True,
                       "command": "snapshot", "data": data})


def error_envelope(message):
    return json.dumps({"version": "2.7", "ok": False, "command": "snapshot",
                       "error": {"code": "X", "message": message,
                                 "suggestion": "try again"}})


SAMPLE_TREE = {
    "role": "window", "name": "Notepad", "children": [
        {"role": "button", "name": "Save", "ref_id": "@s1:e2",
         "available_actions": ["Click"]},
        {"role": "button", "name": "Delete file", "ref_id": "@s1:e3",
         "available_actions": ["Click"]},
        {"role": "textbox", "name": "Untitled", "ref_id": "@s1:e4",
         "available_actions": ["Click", "Type"]},
        {"role": "menu", "name": "File", "ref_id": "@s1:e5",
         "available_actions": ["Click"], "children": [
             {"role": "menuitem", "name": "Open", "ref_id": "@s1:e6",
              "available_actions": ["Click"]},
         ]},
    ]}

SNAPSHOT_DATA = {"snapshot_id": "s1", "app": "Notepad", "tree": SAMPLE_TREE}


def fake_exec_factory(responses):
    """responses: argv[1] (command) -> stdout string. Baaki -> ok envelope."""
    calls = []

    def exec_fn(argv, timeout):
        calls.append(argv)
        cmd = argv[1] if len(argv) > 1 else ""
        if cmd in responses:
            return responses[cmd], 0
        return envelope({}), 0

    exec_fn.calls = calls
    return exec_fn


class TestRunGuiCmd(unittest.TestCase):
    def test_ok_envelope_returns_data(self):
        ok, data, err = gui.run_gui_cmd(
            "agent-desktop", ["status"],
            exec_fn=lambda a, t: (envelope({"platform": "windows"}), 0))
        self.assertTrue(ok)
        self.assertEqual(data["platform"], "windows")
        self.assertEqual(err, "")

    def test_error_envelope_returns_message_and_suggestion(self):
        ok, data, err = gui.run_gui_cmd(
            "agent-desktop", ["snapshot"],
            exec_fn=lambda a, t: (error_envelope("No desktop"), 0))
        self.assertFalse(ok)
        self.assertIsNone(data)
        self.assertIn("No desktop", err)
        self.assertIn("try again", err)

    def test_missing_binary_reports_install_hint(self):
        ok, data, err = gui.run_gui_cmd(
            "agent-desktop", ["status"],
            exec_fn=lambda a, t: ("", 127))
        self.assertFalse(ok)
        self.assertIn("gui-agent-install.bat", err)

    def test_bad_json_reports_it(self):
        ok, data, err = gui.run_gui_cmd(
            "agent-desktop", ["status"],
            exec_fn=lambda a, t: ("not json at all", 0))
        self.assertFalse(ok)
        self.assertIn("samajh nahi aaya", err)


class TestSnapshot(unittest.TestCase):
    def test_flattens_tree_and_renders_text(self):
        exec_fn = fake_exec_factory(
            {"snapshot": envelope(SNAPSHOT_DATA)})
        ok, snap = gui.snapshot(exec_fn=exec_fn)
        self.assertTrue(ok)
        refs = [e["ref"] for e in snap["elements"]]
        self.assertIn("@s1:e2", refs)
        self.assertIn("@s1:e6", refs)  # nested child bhi mile
        self.assertEqual(snap["snapshot_id"], "s1")
        self.assertIn("Save", snap["text"])
        self.assertEqual(exec_fn.calls[0][1], "snapshot")
        self.assertIn("-i", exec_fn.calls[0])
        self.assertIn("--compact", exec_fn.calls[0])

    def test_snapshot_with_app_filter(self):
        exec_fn = fake_exec_factory(
            {"snapshot": envelope(SNAPSHOT_DATA)})
        gui.snapshot(app="Notepad", exec_fn=exec_fn)
        self.assertIn("Notepad", exec_fn.calls[0])

    def test_snapshot_error_propagates(self):
        exec_fn = fake_exec_factory(
            {"snapshot": error_envelope("Permission denied")})
        ok, err = gui.snapshot(exec_fn=exec_fn)
        self.assertFalse(ok)
        self.assertIn("Permission denied", err)


class TestDangerousElements(unittest.TestCase):
    def test_delete_pay_buy_are_dangerous(self):
        for name in ["Delete file", "Pay now", "Buy", "Checkout",
                     "Send money", "Format disk"]:
            self.assertTrue(gui.is_dangerous_element({"name": name}), name)

    def test_save_open_are_safe(self):
        for name in ["Save", "Open", "Copy", "Settings"]:
            self.assertFalse(gui.is_dangerous_element({"name": name}), name)


class TestParseGuiAction(unittest.TestCase):
    def test_click_with_ref(self):
        action, err = gui.parse_gui_action(
            '{"action":"click","ref":"@s1:e2"}')
        self.assertEqual(action, {"action": "click", "ref": "@s1:e2"})

    def test_action_inside_extra_text(self):
        action, err = gui.parse_gui_action(
            "Pehle ye karo:\n{\"action\":\"press\",\"key\":\"return\"}\nDone.")
        self.assertEqual(action["action"], "press")
        self.assertEqual(action["key"], "return")

    def test_done_and_stop(self):
        action, _ = gui.parse_gui_action(
            '{"action":"done","summary":"Notepad khul gaya"}')
        self.assertEqual(action["action"], "done")
        action, _ = gui.parse_gui_action('{"action":"stop","summary":"nahi mila"}')
        self.assertEqual(action["action"], "stop")

    def test_no_json_fails(self):
        action, err = gui.parse_gui_action("bas aise hi likh diya")
        self.assertIsNone(action)
        self.assertIn("JSON", err)

    def test_click_without_ref_fails(self):
        action, err = gui.parse_gui_action('{"action":"click"}')
        self.assertIsNone(action)
        self.assertIn("ref", err)

    def test_unknown_action_fails(self):
        action, err = gui.parse_gui_action('{"action":"fly"}')
        self.assertIsNone(action)


class TestGuiActions(unittest.TestCase):
    def test_press_blocks_ctrl_alt_del(self):
        ok, msg = gui.press_key("ctrl+alt+del")
        self.assertFalse(ok)
        self.assertIn("block", msg)

    def test_click_calls_cli_with_ref(self):
        exec_fn = fake_exec_factory({})
        ok, msg = gui.click_ref("@s1:e2", exec_fn=exec_fn)
        self.assertTrue(ok)
        self.assertEqual(exec_fn.calls[0], ["agent-desktop", "click", "@s1:e2"])

    def test_type_calls_cli_with_text(self):
        exec_fn = fake_exec_factory({})
        ok, msg = gui.type_ref("@s1:e4", "hello", exec_fn=exec_fn)
        self.assertTrue(ok)
        self.assertEqual(exec_fn.calls[0],
                         ["agent-desktop", "type", "@s1:e4", "hello"])

    def test_screenshot_saves_to_given_path(self):
        exec_fn = fake_exec_factory({})
        ok, path = gui.take_screenshot("/tmp/x.png", exec_fn=exec_fn)
        self.assertTrue(ok)
        self.assertEqual(path, "/tmp/x.png")
        self.assertEqual(exec_fn.calls[0],
                         ["agent-desktop", "screenshot", "/tmp/x.png"])


class TestBridgeGuiCommands(unittest.TestCase):
    def _bridge_with_gui(self, runner_outputs):
        """runner_outputs: list of (output, code) — ek per runner call."""
        b, api, _ = make_bridge()
        queue = list(runner_outputs)

        def fake_runner(cmd, workdir, timeout, env):
            if queue:
                return queue.pop(0)
            return "done", 0

        b.runner_fn = fake_runner
        return b, api

    def test_ui_stores_snapshot_and_lists_refs(self):
        b, api, _ = make_bridge()
        # gui.snapshot ko fake karo: real binary ki zaroorat nahi
        orig = gui.snapshot
        gui.snapshot = lambda **kw: (True, {
            "snapshot_id": "s1", "app": "Notepad",
            "elements": [{"ref": "@s1:e2", "role": "button", "name": "Save",
                          "actions": ["Click"]}],
            "text": "@s1:e2 | button | Save | Click"})
        try:
            b.handle_update(update(OWNER, "/ui notepad"))
        finally:
            gui.snapshot = orig
        self.assertIn("@s1:e2", api.last_text())
        self.assertEqual(b.last_snapshot["snapshot_id"], "s1")

    def test_click_without_ui_first_is_refused(self):
        b, api, _ = make_bridge()
        b.handle_update(update(OWNER, "/click @s1:e2"))
        self.assertIn("/ui", api.last_text())

    def test_click_dangerous_element_asks_approval(self):
        b, api, _ = make_bridge()
        b.last_snapshot = {"snapshot_id": "s1", "elements": [
            {"ref": "@s1:e3", "role": "button", "name": "Delete file",
             "actions": ["Click"]}]}
        b.handle_update(update(OWNER, "/click @s1:e3"))
        self.assertEqual(len(b.pending), 1)
        self.assertIn("KHATARNAK", api.last_text())

    def test_gui_loop_clicks_then_does_done(self):
        b, api = self._bridge_with_gui([
            ('{"action":"click","ref":"@s1:e2"}', 0),
            ('{"action":"done","summary":"Save click ho gaya"}', 0),
        ])
        orig_snap = gui.snapshot
        orig_click = gui.click_ref
        gui.snapshot = lambda **kw: (True, {
            "snapshot_id": "s1", "app": "Notepad",
            "elements": [{"ref": "@s1:e2", "role": "button", "name": "Save",
                          "actions": ["Click"]}],
            "text": "@s1:e2 | button | Save | Click"})
        clicked = []
        gui.click_ref = lambda ref, **kw: clicked.append(ref) or (True, "ok")
        try:
            b.handle_update(update(OWNER, "/gui notepad me save dabao"))
        finally:
            gui.snapshot = orig_snap
            gui.click_ref = orig_click
        self.assertEqual(clicked, ["@s1:e2"])
        self.assertIn("Ho gaya", api.last_text())

    def test_gui_loop_stops_on_max_steps(self):
        b, api = self._bridge_with_gui([
            ('{"action":"press","key":"tab"}', 0)] * 20)
        orig_snap = gui.snapshot
        orig_press = gui.press_key
        gui.snapshot = lambda **kw: (True, {
            "snapshot_id": "s1", "app": "X", "elements": [],
            "text": "(koi element nahi)"})
        gui.press_key = lambda key, **kw: (True, "ok")
        try:
            b.handle_update(update(OWNER, "/gui tab dabate raho"))
        finally:
            gui.snapshot = orig_snap
            gui.press_key = orig_press
        self.assertIn("Max 8 steps", api.last_text())

    def test_gui_dangerous_click_pauses_for_approval_then_continues(self):
        b, api = self._bridge_with_gui([
            ('{"action":"click","ref":"@s1:e3"}', 0),
            ('{"action":"done","summary":"Delete ho gaya"}', 0),
        ])
        orig_snap = gui.snapshot
        orig_click = gui.click_ref
        gui.snapshot = lambda **kw: (True, {
            "snapshot_id": "s1", "app": "X",
            "elements": [
                {"ref": "@s1:e3", "role": "button", "name": "Delete file",
                 "actions": ["Click"]}],
            "text": "@s1:e3 | button | Delete file | Click"})
        clicked = []
        gui.click_ref = lambda ref, **kw: clicked.append(ref) or (True, "ok")
        try:
            b.handle_update(update(OWNER, "/gui file delete karo"))
            self.assertEqual(len(b.pending), 1)  # approval par ruka
            self.assertEqual(clicked, [])  # abhi click nahi hua
            approval_id = next(iter(b.pending))
            b.handle_update({"update_id": 2, "callback_query": {
                "id": "q1", "from": {"id": OWNER},
                "data": "approve:" + approval_id}})
        finally:
            gui.snapshot = orig_snap
            gui.click_ref = orig_click
        self.assertEqual(clicked, ["@s1:e3"])
        self.assertIn("Ho gaya", api.last_text())

    def test_status_mentions_gui(self):
        b, api, _ = make_bridge()
        b.handle_update(update(OWNER, "/status"))
        self.assertIn("GUI", api.last_text())

    def test_help_lists_gui_commands(self):
        b, api, _ = make_bridge()
        b.handle_update(update(OWNER, "/help"))
        self.assertIn("/gui", api.last_text())
        self.assertIn("/screen", api.last_text())


class TestSendPhoto(unittest.TestCase):
    def test_send_photo_builds_multipart_request(self):
        import urllib.request
        captured = {}

        class FakeResp:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self):
                return b'{"ok": true, "result": {}}'

        def fake_urlopen(req, timeout=120):
            captured["req"] = req
            return FakeResp()

        orig = urllib.request.urlopen
        urllib.request.urlopen = fake_urlopen
        try:
            api = bridge.TelegramAPI("fake-token")
            with open("/tmp/bridge-photo-test.png", "wb") as f:
                f.write(b"\x89PNG\r\n\x1a\nFAKE")
            result = api.send_photo(111, "/tmp/bridge-photo-test.png",
                                    caption="test")
        finally:
            urllib.request.urlopen = orig
        self.assertEqual(result, {"ok": True, "result": {}})
        req = captured["req"]
        self.assertIn("sendPhoto", req.full_url)
        self.assertIn("multipart/form-data", req.headers["Content-type"])
        self.assertIn(b"test", req.data)
        self.assertIn(b"FAKE", req.data)


class TestConfigGuiDefaults(unittest.TestCase):
    def test_example_config_has_gui_keys(self):
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cfg = bridge.load_config(os.path.join(here, "config.example.json"))
        self.assertEqual(cfg["gui_command"], "agent-desktop")
        self.assertEqual(cfg["gui_max_steps"], 8)


if __name__ == "__main__":
    unittest.main()
