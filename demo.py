"""Replay the proof of concept using the bundled MARS LE executable."""
from pathlib import Path
import os
import subprocess

ROOT = Path(__file__).resolve().parent


def demonstrate(program, inputs="", status=0):
    command = ["java", "-jar", "PitchASM.jar", "examples/" + program + ".asm"]
    print("$ " + " ".join(command))
    if inputs:
        print("Input lines: " + " ".join(inputs.split()))
    result = subprocess.run(command, cwd=ROOT, input=inputs, capture_output=True, text=True)
    print("Output:" if result.returncode == 0 else "Diagnostic:")
    print((result.stdout or result.stderr).strip().replace(str(ROOT) + os.sep, ""))
    print("Exit code:", result.returncode, end="\n\n")
    if result.returncode != status:
        raise SystemExit("Unexpected exit code")


if __name__ == "__main__":
    demonstrate("scoreboard")
    demonstrate("stoppage")
    demonstrate("shootout", "1\n0\n1\n1\n0\n")
    demonstrate("shootout", "2\n", status=3)
