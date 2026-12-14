"""Initial language contracts. Set PITCHASM_JAR to test a build elsewhere."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
JAR = Path(os.environ.get("PITCHASM_JAR", ROOT / "PitchASM.jar")).resolve()


def run_file(path, data="", options=()):
    return subprocess.run(["java", "-jar", str(JAR), *options, str(path)],
                          input=data, text=True, capture_output=True, timeout=10)


def run_source(source, data="", options=()):
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "test.asm"
        path.write_text(source + "\n", encoding="utf-8")
        return run_file(path, data, options)


class DesignContracts(unittest.TestCase):
    def check_example(self, name, data, expected):
        result = run_file(ROOT / "examples" / (name + ".asm"), data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, expected)

    def test_home_goal(self):
        self.check_example("scoreboard", "", "3\n1\n")

    def test_three_added_minutes(self):
        self.check_example("stoppage", "", "3\n2\n1\n0\n")

    def test_five_penalties(self):
        self.check_example("shootout", "1\n0\n1\n1\n0\n", "3\n")

    def test_invalid_kick(self):
        result = run_source("kick $t0\nwhistle", "2\n")
        self.assertEqual(result.returncode, 3)
        self.assertIn("Invalid kick. Enter 0 or 1.", result.stderr)

    def test_missing_label(self):
        result = run_source("jump missing")
        self.assertEqual(result.returncode, 2)
        self.assertIn('Symbol "missing" not found in symbol table.', result.stderr)


if __name__ == "__main__":
    unittest.main()
