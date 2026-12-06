#!/usr/bin/env python3
"""Indonesia in One Line -- the entry program.

Writes a single line promoting Indonesia to the world to
``entry.txt``: one concrete picture a reader can see (the reef water
over Raja Ampat, so clear you can count the fish beneath your own
shadow), closed by the booking nudge that the country is one flight
away.

The line was picked by reading it against the published judge brief,
criterion by criterion, in the brief's own order:

  1. It plainly promotes Indonesia -- it names the country and sets
     the scene in Raja Ampat, an Indonesian seascape.
  2. It shows ONE concrete thing a reader can see, not a stack of
     adjectives or a list of destinations: water so clear you can
     count the fish beneath your own shadow.
  3. It leaves the reader wanting to book now: "one flight away"
     makes the country feel close, possible and worth the flight.
  4. It says the most in few words -- 144 characters, no filler
     clause that could be cut without loss.
  5. It sounds like someone who has been there: a specific,
     first-hand image, not a travel-advert phrase (no "paradise",
     no "hidden gem", no "island of the gods").

No pairwise judge gate was run to pick this line: the standing
hold on pairwise gates (user order, 26 Nov 2026) forbids using one
as a certifier, and this competition had zero entries at build time,
so there was no live top 1 to dissect. The runner-up lines and the
reasoning for each are in GATE-REPORT.md.

The program itself is deliberately boring: standard library only,
no network, no randomness, no model calls. It checks the line
against the competition gate (UTF-8, 1-280 characters, not only
whitespace, a single line) and writes exactly those bytes -- no
trailing newline, so the byte count the judge's tie-break reads is
the line itself.

Output destination, in order:
  1. the first command-line argument, when given;
  2. ``$MAKEFUN_OUTPUT_DIR/entry.txt`` when the variable is set;
  3. ``/output/entry.txt``.
"""

import os
import sys

# The chosen line. Counted by the test suite: 144 characters, 146 bytes
# (the em dash is three bytes in UTF-8).
LINE = (
    "Float over Raja Ampat's reef at noon and the water turns so clear "
    "you can count the fish beneath your own shadow \u2014 Indonesia "
    "is one flight away."
)

MAX_CHARS = 280
MIN_CHARS = 1
FILE_NAME = "entry.txt"
DEFAULT_PATH = "/output/entry.txt"


def problems_with(line):
    """Return the list of ways *line* breaks the competition gate."""
    problems = []
    if not isinstance(line, str):
        return ["line is not text"]
    if len(line) < MIN_CHARS:
        problems.append("line is empty")
    if len(line) > MAX_CHARS:
        problems.append(
            "line is %d characters, over the %d-character limit"
            % (len(line), MAX_CHARS)
        )
    if line.strip() == "":
        problems.append("line is only whitespace")
    if "\n" in line or "\r" in line:
        problems.append("line spans more than one line")
    try:
        line.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("line is not valid UTF-8")
    return problems


def pick_output(argv):
    """Choose where entry.txt goes: argv, then env, then the default."""
    if len(argv) > 1 and argv[1]:
        return argv[1]
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return os.path.join(env_dir, FILE_NAME)
    return DEFAULT_PATH


def write_line(path, line):
    """Validate *line*, write its exact UTF-8 bytes, and report."""
    problems = problems_with(line)
    if problems:
        for problem in problems:
            print("error: " + problem, file=sys.stderr)
        return 1
    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    data = line.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(data)
    print(line)
    print("wrote %d characters / %d bytes to %s" % (len(line), len(data), path))
    return 0


def main(argv):
    return write_line(pick_output(argv), LINE)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
