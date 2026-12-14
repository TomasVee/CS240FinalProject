# PitchASM | Module 2
PitchASM registers 13 soccer-scoreboard instructions with MARS LE. The packaged command-line launcher activates the extension and invokes the MARS assembler and simulator. Start in the extracted folder containing PitchASM.jar.

## Run a match
Install Java 17 or later and check it with java -version. The prebuilt JAR runs directly.

    java -jar PitchASM.jar examples/scoreboard.asm
    java -jar PitchASM.jar examples/stoppage.asm
    java -jar PitchASM.jar examples/shootout.asm

For the shootout, type one number and press Return for each of the five kicks. Enter 1, 0, 1, 1, 0 on separate lines. The printed total is 3. In an interactive terminal your typed input will also be visible. To replay all three examples and an invalid kick automatically, run the demo below.

## Demo, tests and machine code
Use Python 3.8 or later and Java 17 or later. On Windows use py in place of python3.

    python3 demo.py
    python3 -m unittest discover -s tests -v
    java -jar PitchASM.jar a dump .text HexText scoreboard.hex examples/scoreboard.asm

The last command writes one eight-digit hexadecimal instruction per line. The demo and tests start a fresh simulator for each run. See results/example_runs.txt for the captured demo, results/test_results.txt for the test log and Proof_of_Concept.mp4 for a short walkthrough of the shootout.

## Build from source
Rebuilding requires a full JDK 17 or later and Python 3.8 or later. The pinned MARS LE runtime and Java sources are included. From this folder run:

    python3 build.py
    python3 -m unittest discover -s tests -v

build.py compiles src/PitchASM.java (instruction definitions) and src/PitchMain.java (launcher) and generates PitchASM.jar. The launcher selects PitchASM before passing command-line arguments to MARS LE. The prebuilt JAR runs without Python. Tests and the rebuild script use only the Python standard library.

## Runtime and license
The upstream runtime is vendor/Mars.jar, distributed with MARSlicense.txt. The runnable bundle uses the MARS LE assembler and simulator classes and omits the sample-language directory. The project source snapshot is https://github.com/johnaedelman/MARS-LE/tree/79096cc97213408265b44637f07f69ac01a680b9 .

## Status
See Progress_Report.pdf for results, design decisions, blocked and remaining work. The instructor's approval of the proposed core instruction set is a course decision.
