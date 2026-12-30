"""Run with python docker/check_bridge.py from a Hermes checkout."""
import argparse
import sys
import unittest
from pathlib import Path

from kanban_bridge import BOARDS, command

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hermes_cli.kanban_parser import build_parser


class BridgeTests(unittest.TestCase):
    def test_cli(self):
        parser = argparse.ArgumentParser()
        build_parser(parser.add_subparsers())
        for board in BOARDS:
            for req in (dict(op="list"), dict(op="show", id="t_123"),
                        dict(op="handoff", id="demo", text="--board other; echo hello")):
                args = parser.parse_args(command(board, req)[1:])
                self.assertEqual(args.board, board)
                if req["op"] == "handoff":
                    self.assertTrue(args.triage)
                    self.assertEqual(args.body, req["text"])
                    self.assertEqual(args.idempotency_key, board + ":demo")

    def test_reject(self):
        for req in (dict(op="list", board="interpreters"), dict(op="run"),
                    dict(op="show", id="../x"), dict(op="handoff", id="-x", text="bad"),
                    dict(op="handoff", id="ok", text="x" * 2001)):
            with self.assertRaises(ValueError):
                command("tad", req)


if __name__ == "__main__":
    unittest.main()
