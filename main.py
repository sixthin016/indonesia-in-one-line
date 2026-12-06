#!/usr/bin/env python3
"""Indonesia in One Line -- entrypoint.

Prints the chosen one-line promotion of Indonesia and writes its exact
bytes to entry.txt for the make.fun program/v1 grader.

The line was picked by reading six drafts against the competition's
published judge brief (no pairwise gate was run, per the standing hold
on pairwise gates): one concrete picture -- reef water so clear you
can count the fish beneath your own shadow -- plus a booking nudge
("Indonesia is one flight away"). No travel-advert cliches: no
"paradise", no "hidden gem", no "island of the gods".

Output destination, in precedence order:
  1. first command-line argument (a file path),
  2. $MAKEFUN_OUTPUT_DIR/entry.txt,
  3. /output/entry.txt.
The file holds exactly the line's UTF-8 bytes, no trailing newline.
The line is 144 characters; the em dash (U+2014) takes 3 UTF-8 bytes,
so the file is 146 bytes.
Standard library only; deterministic; no network, no randomness.
"""

import os
import sys

LINE = "Float over Raja Ampat's reef at noon and the water turns so clear you can count the fish beneath your own shadow — Indonesia is one flight away."

MAX_CHARS = 280


def validate(line):
    """Check the competition gate for a one-line entry.

    The gate: UTF-8 text of 1-280 characters, a single line, and not
    whitespace only. Raises ValueError on anything that fails it.
    """
    if not isinstance(line, str):
        raise ValueError("entry must be text, not %s" % type(line).__name__)
    if not line.strip():
        raise ValueError("entry must not be empty or whitespace-only")
    if len(line) > MAX_CHARS:
        raise ValueError(
            "entry must be at most %d characters, got %d"
            % (MAX_CHARS, len(line))
        )
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    line.encode("utf-8")
    return line


def output_path(argv):
    """Resolve where entry.txt goes: argv beats env beats default."""
    if len(argv) > 1:
        return argv[1]
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        return os.path.join(out_dir, "entry.txt")
    return os.path.join("/output", "entry.txt")


def main(argv):
    line = validate(LINE)
    data = line.encode("utf-8")
    path = output_path(argv)
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(data)
    sys.stdout.write(line + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
