"""Rebuild PitchASM.jar using the upstream MARS LE Mars.jar and JDK 17+."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent


def package(runtime, classes, output):
    manifest = "Manifest-Version: 1.0\r\nMain-Class: PitchMain\r\n\r\n"
    with zipfile.ZipFile(runtime) as upstream, zipfile.ZipFile(
        output, "w", zipfile.ZIP_DEFLATED
    ) as bundle:
        if "mars/mips/instructions/CustomAssembly.class" not in upstream.namelist():
            raise ValueError("Use Mars.jar from MARS LE.")
        for item in upstream.infolist():
            # Only PitchASM is selectable in this command-line distribution.
            if item.filename == "META-INF/MANIFEST.MF" or item.filename.startswith(
                "mars/mips/instructions/customlangs/"
            ):
                continue
            bundle.writestr(item, upstream.read(item))
        bundle.writestr("META-INF/MANIFEST.MF", manifest)
        for item in classes.rglob("*.class"):
            bundle.write(item, item.relative_to(classes))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mars_jar", type=Path, nargs="?", default=ROOT / "vendor" / "Mars.jar")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        classes = Path(temp)
        subprocess.run(["java", "-m", "jdk.compiler/com.sun.tools.javac.Main", "-source", "17", "-target", "17", "-Xlint:-options", "-sourcepath", str(ROOT / "src"), "-cp", str(args.mars_jar),
                        "-d", str(classes), *map(str, (ROOT / "src").glob("*.java"))],
                       check=True)
        result = classes / "PitchASM.jar"
        package(args.mars_jar, classes, result)
        shutil.move(str(result), ROOT / "PitchASM.jar")
