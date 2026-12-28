import json, tempfile, threading, unittest, urllib.request, urllib.error
from pathlib import Path
from dtv8 import modelfiles as mf
from dtv8.config import TEAM, load_config

AG = {"a": {"type": "cli", "enabled": True, "label": "Paid A"},
      "b": {"type": "api", "api": "ollama", "enabled": False, "label": "Local B"}}


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(); self.home = Path(self.d.name)
    def tearDown(self): self.d.cleanup()

    def test_export_load_roundtrip_and_kind(self):
        mf.export_models(self.home, AG)
        ag, notes = mf.load_model_files(self.home)
        self.assertEqual(set(ag), {"a", "b"}); self.assertEqual(notes, [])
        self.assertEqual(mf.kind_of(ag["b"]), "local"); self.assertEqual(mf.kind_of(ag["a"]), "paid")

    def test_bad_file_skipped(self):
        mf.export_models(self.home, AG)
        (self.home / "models" / "x.json").write_text("{nope")
        ag, notes = mf.load_model_files(self.home)
        self.assertEqual(len(ag), 2); self.assertEqual(len(notes), 1)

    def test_set_enabled_backs_up_and_guards_leader(self):
        mf.export_models(self.home, AG)
        mf.set_enabled(self.home, "b", True, leader="a")
        self.assertTrue(mf.load_model_files(self.home)[0]["b"]["enabled"])
        self.assertTrue(list((self.home / "models").glob("b.json.bak-*")))
        with self.assertRaises(ValueError): mf.set_enabled(self.home, "a", False, leader="a")
        with self.assertRaises(ValueError): mf.set_enabled(self.home, "../x", True)

    def test_load_config_uses_model_files_only_when_present(self):
        (self.home / "config.json").write_text(json.dumps({"agents": {"z": {"type": "cli", "enabled": True}}}))
        cfg, _ = load_config(self.home)
        self.assertIn("z", cfg["agents"])
        mf.export_models(self.home, AG)
        mf.set_enabled(self.home, "b", True)
        cfg, notes = load_config(self.home)
        self.assertEqual(set(cfg["agents"]), {"a", "b"}); self.assertTrue(cfg["agents"]["b"]["enabled"])

    def test_server_live_update(self):
        mf.export_models(self.home, AG)
        srv, tok = mf.make_server(self.home, leader="a")
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{srv.server_address[1]}"
        try:
            self.assertIn("Debate team", urllib.request.urlopen(base + "/").read().decode())
            req = urllib.request.Request(base + "/api/set", json.dumps({"name": "b", "enabled": True}).encode(), {"X-Token": tok})
            urllib.request.urlopen(req)
            team = json.load(urllib.request.urlopen(f"{base}/api/team?t={tok}"))["team"]
            self.assertTrue({m["name"]: m for m in team}["b"]["enabled"])
            bad = urllib.request.Request(base + "/api/set", b"{}", {"X-Token": "wrong"})
            with self.assertRaises(urllib.error.HTTPError): urllib.request.urlopen(bad)
        finally:
            srv.shutdown(); srv.server_close()

    def test_default_team_exports(self):
        self.assertTrue(mf.export_models(self.home, TEAM))

if __name__ == "__main__": unittest.main()
