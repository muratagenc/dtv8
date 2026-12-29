"""--set KEY=VALUE: session-only config override (JSON value, else text); unknown keys and agents are refused."""
import unittest
from types import SimpleNamespace

from dtv8.cli import _apply_cli_cfg
from dtv8.config import DEFAULT_CONFIG
import copy


def args(*sets):
    return SimpleNamespace(parallel=False, wait_on_limit=False, off="", set=list(sets))


class CliSet(unittest.TestCase):
    def test_values(self):
        cfg = copy.deepcopy(DEFAULT_CONFIG)
        cfg["agents"] = {}
        _apply_cli_cfg(cfg, args("lang=true", "lang_encoder=sonnet", "lang_max_ratio=0.9", 'lang_frozen_form="terse"'))
        self.assertIs(cfg["lang"], True)
        self.assertEqual(cfg["lang_encoder"], "sonnet")
        self.assertEqual(cfg["lang_max_ratio"], 0.9)
        self.assertEqual(cfg["lang_frozen_form"], "terse")

    def test_refused(self):
        for bad in ("nosuchkey=1", "agents={}", "lang"):
            cfg = copy.deepcopy(DEFAULT_CONFIG)
            cfg["agents"] = {}
            with self.assertRaises(SystemExit):
                _apply_cli_cfg(cfg, args(bad))


if __name__ == "__main__":
    unittest.main()
