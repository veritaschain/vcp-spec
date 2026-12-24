"""Run the offline replay, check both transcripts and rebuild the fixture bytes."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def check_output(command, reference):
    output = subprocess.check_output(command, cwd=HERE)
    if sys.platform == "win32":
        output = output.replace(b"\r\n", b"\n")
    if output != (HERE / reference).read_bytes():
        sys.exit(f"Output differs from {reference}")
    print(f"Matched {reference}")


def main():
    if not __debug__:
        sys.exit("Run without -O so all checks are active.")
    manifest = (HERE / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    for line in manifest:
        digest, name = line.split("  ", 1)
        if sha256((HERE / name).read_bytes()).hexdigest() != digest:
            sys.exit(f"Checksum mismatch for {name}")
    print(f"Verified {len(manifest)} checksums")

    check_output(["node", "replay.mjs"], "results.json")
    check_output([sys.executable, "crosscheck.py"], "python-facts.json")
    with TemporaryDirectory() as temp:
        rebuilt = Path(temp) / "data"
        subprocess.run([sys.executable, "build.py", rebuilt], cwd=HERE, check=True)
        original = HERE / "data"
        names = {p.name for p in original.iterdir()}
        if names != {p.name for p in rebuilt.iterdir()}:
            sys.exit("Rebuilt file list differs from data/")
        for name in sorted(names):
            if (rebuilt / name).read_bytes() != (original / name).read_bytes():
                sys.exit(f"Rebuilt bytes differ for data/{name}")
        print(f"Reproduced all {len(names)} files in data/ byte for byte")


if __name__ == "__main__":
    main()
