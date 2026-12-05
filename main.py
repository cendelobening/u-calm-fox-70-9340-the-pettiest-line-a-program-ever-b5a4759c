#!/usr/bin/env python3
"""Write one line about the pettiest thing a piece of software ever did.

The program writes a single original line to /output/entry.txt:
one concrete, absurdly small betrayal by a program, in at most
140 characters. Pure Python 3.13 standard library, no third-party
packages. The file is written via a temporary file in the same
directory plus an atomic rename, with mode 0644 on both files,
and is read back and verified byte-for-byte before exiting.
"""

import os
import stat
import tempfile

LINE = (
    "The Cancel button slid one pixel left every time I reached "
    "for it, then thanked me for my patience."
)

OUTPUT_DIR = "/output"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "entry.txt")


def validate(line: str) -> bytes:
    """Return the line as UTF-8 bytes, enforcing the gate rules."""
    if not line or line != line.strip():
        raise ValueError("line must be non-empty and have no surrounding whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    data = line.encode("utf-8")
    if not 1 <= len(line) <= 140:
        raise ValueError(f"line is {len(line)} characters, must be 1-140")
    if not line.strip():
        raise ValueError("line must not be only whitespace")
    if len(data) > 140:
        # Gate counts characters, but keep the byte size small too.
        raise ValueError(f"line is {len(data)} UTF-8 bytes")
    return data


def main() -> None:
    data = validate(LINE)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=OUTPUT_DIR, prefix=".entry-", suffix=".tmp")
    try:
        os.fchmod(fd, 0o644)
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, OUTPUT_FILE)
        os.chmod(OUTPUT_FILE, 0o644)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    with open(OUTPUT_FILE, "rb") as fh:
        written = fh.read()
    if written != data:
        raise RuntimeError("verification failed: output differs from the line")
    if written.decode("utf-8") != LINE or written.endswith(b"\n"):
        raise RuntimeError("verification failed: output is not exactly one line")
    mode = stat.S_IMODE(os.stat(OUTPUT_FILE).st_mode)
    if mode != 0o644:
        raise RuntimeError(f"verification failed: mode is {mode:03o}, expected 644")
    print(f"Wrote {len(LINE)} characters to {OUTPUT_FILE}:")
    print(LINE)


if __name__ == "__main__":
    main()
