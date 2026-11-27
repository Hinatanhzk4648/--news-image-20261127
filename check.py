#!/usr/bin/env python3
"""Checks an entry against the bounty's rules: size, shape, and determinism.

Runs main.py twice into two temporary output paths and compares the files
byte for byte. Exits non-zero on the first broken rule.
"""

import hashlib
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LIMIT = 1024 * 1024


def digest(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def run(out_path):
    env = dict(os.environ, ENTRY_OUTPUT=out_path)
    subprocess.run([sys.executable, os.path.join(HERE, "main.py")], check=True,
                   cwd=HERE, env=env, stdout=subprocess.DEVNULL)
    return out_path


def main():
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        first = run(os.path.join(tmp, "a.png"))
        second = run(os.path.join(tmp, "b.png"))
        a, b = digest(first), digest(second)

        from PIL import Image
        with Image.open(first) as img:
            size = img.size
        bytes_used = os.path.getsize(first)

        print("sha256 run 1   %s" % a)
        print("sha256 run 2   %s" % b)
        print("identical bytes %s" % (a == b))
        print("pixels          %dx%d" % size)
        print("file size       %d bytes" % bytes_used)
        print("mode            %o" % (os.stat(first).st_mode & 0o777))

        if a != b:
            failures.append("two runs wrote different bytes")
        if size != (1024, 1024):
            failures.append("image is not 1024x1024")
        if bytes_used > LIMIT:
            failures.append("image is over 1 MiB")
        if (os.stat(first).st_mode & 0o777) != 0o644:
            failures.append("output file mode is not 0644")

    for failure in failures:
        print("FAIL %s" % failure)
    print("PASS" if not failures else "FAILED")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
