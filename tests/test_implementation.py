import tempfile
from pathlib import Path
import unittest

from test_contract import run_source


class ImplementationTests(unittest.TestCase):
    def output(self, src, expected, data=""):
        result = run_source(src, data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, expected)

    def failure(self, src, status, message, data=""):
        result = run_source(src, data)
        self.assertEqual(result.returncode, status, result.stderr)
        self.assertIn(message, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_pass_copies_without_altering_source(self):
        self.output("set $t1, 7\npass $t0,$t1\ngoal $t0\nshow $t0\nshow $t1\nwhistle", "8\n7\n")

    def test_bitwise_and(self):
        self.output("set $t0, 6\nset $t1, 3\nand $t0,$t1\nshow $t0\nwhistle", "2\n")

    def test_signed_immediate_limits(self):
        self.output("set $t0,-32768\nshow $t0\nset $t0,32767\nshow $t0\nwhistle", "-32768\n32767\n")

    def test_word_wraps_at_32_bits(self):
        double = "add $t0,$t0\n" * 31
        self.output("set $t0,1\n" + double + "show $t0\nadd $t0,$t0\nshow $t0\nwhistle",
                    "-2147483648\n0\n")

    def test_zero_register(self):
        self.output("set $zero, 5\nshow $zero\nwhistle", "0\n")

    def test_data_slots_are_independent(self):
        self.output("load $t0,31\nshow $t0\nset $t0,-4\nsave $t0,31\nload $t0,0\n"
                    "show $t0\nload $t0,31\nshow $t0\nwhistle", "0\n0\n-4\n")

    def test_backward_zero_branch(self):
        self.output("set $t0,1\njump skip\nagain: goal $t0\nshow $t0\nwhistle\n"
                    "skip: jz $zero,again\n", "2\n")

    def test_nonzero_branch_falls_through(self):
        self.output("set $t0,1\njz $t0,done\nshow $t0\ndone: whistle", "1\n")

    def test_whistle_stops_output(self):
        self.output("whistle\nshow $zero", "")

    def test_kick_zero(self):
        self.output("set $t0,9\nkick $t0\nshow $t0\nwhistle", "0\n", "0\n")

    def test_text_kick(self):
        self.failure("kick $t0", 3, "Invalid kick. Enter 0 or 1.", "goal\n")

    def test_missing_input(self):
        self.failure("kick $t0", 3, "Invalid kick. Enter 0 or 1.")

    def test_unknown_opcode(self):
        self.failure("corner $t0", 2, '"corner" is not a recognized operator')

    def test_invalid_register(self):
        self.failure("show $p0", 2, "operand is of incorrect type")

    def test_slot_out_of_range(self):
        self.failure("save $t0,32", 2, "operand is out of range")

    def test_immediate_out_of_range(self):
        self.failure("set $t0,40000", 2, "operand is out of range")

    def test_all_thirteen_binary_encodings(self):
        # Independent golden words, ordered as in the specification.
        source = """start: set $t0,-1
pass $t0,$t1
add $t0,$t1
sub $t0,$t1
and $t0,$t1
goal $t0
jump start
jz $t0,start
save $t0,31
load $t0,31
kick $t0
show $t0
whistle"""
        expected = """0500ffff 09090000 0d090000 11090000 15090000 19000000
                      1c100000 2100fff8 251f0000 291f0000 2d000000 31000000
                      34000000""".split()
        with tempfile.TemporaryDirectory() as directory:
            dump = Path(directory) / "words.hex"
            result = run_source(source, options=("a", "dump", ".text", "HexText", str(dump)))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(dump.read_text().lower().split(), expected)
