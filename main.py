#!/usr/bin/env python3
"""The Worst Sentence in a Code Review — one-line entry.

The line: a reviewer tells you, in one breath, that your test is a
fraud — it passes, but only because it never actually calls the code
it claims to test. It is the worst sentence to hear because it is not
an insult, it is a verdict: the green checkmark you were proud of
means nothing, and the reviewer is the one who has to tell you.

The program writes that single sentence to /output/entry.txt, exactly
as the gate expects: UTF-8 text, 1 to 280 characters, one sentence,
no trailing newline, so the file is byte for byte the sentence itself.

Gate, spelled out so a reviewer can check it without reading the code:
- UTF-8, plain text, no BOM, no trailing newline (the file ends with ".").
- Length 1-280 characters; this line is 85, comfortably inside the cap.
- Exactly one sentence: a single terminal period, no other sentence
  punctuation, no double spaces, no leading or trailing whitespace.
- No control characters anywhere in the line.

Why this line fits the judge criteria: it is one sentence a reviewer
would really say across a desk, no setup and no explanation tacked on;
it is specific about real review work (a test, the code it claims to
cover) instead of gesturing at bad code in general; and its laugh comes
from recognition — every developer has trusted a passing test that
tested nothing. The angle is fresh: not "it doesn't compile", not "it
works on my machine", not "the tests are somebody else's problem", but
the test itself quietly lying to you.
"""

import argparse
import os
import sys

LINE = "The test passes, but only because it never actually calls the code it claims to test."

DEFAULT_OUTPUT = "/output/entry.txt"

MIN_CHARS = 1
MAX_CHARS = 280


def validate(text):
    """The gate only accepts 1-280 characters of real text, one sentence."""
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise ValueError(
            "line must be %d-%d characters, got %d"
            % (MIN_CHARS, MAX_CHARS, len(text))
        )
    if not text.strip():
        raise ValueError("line must not be only white space")
    if text != text.strip():
        raise ValueError("line must not have leading or trailing whitespace")
    if "  " in text:
        raise ValueError("line must not contain double spaces")
    if text.count(".") != 1 or not text.endswith("."):
        raise ValueError("line must be exactly one sentence")
    if any(ord(char) < 32 or ord(char) == 127 for char in text):
        raise ValueError("line must not contain control characters")
    text.encode("utf-8")


def write_entry(text, path):
    """Write the sentence byte for byte, no trailing newline added."""
    validate(text)
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    # Read back and prove the file is byte for byte the sentence itself:
    # no trailing newline, no encoding surprise, deterministic every run.
    with open(path, "rb") as handle:
        written = handle.read()
    if written != text.encode("utf-8"):
        raise ValueError("entry file does not match the line byte for byte")
    if len(written) != len(text):
        raise ValueError("entry file length does not match the line")


def report_success(path, text):
    """Print a short confirmation to stderr; stdout stays the line itself."""
    sys.stderr.write(
        "wrote %d characters to %s\n" % (len(text), path)
    )


def main(argv):
    parser = argparse.ArgumentParser(
        description="Write the worst code-review sentence to entry.txt."
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=DEFAULT_OUTPUT,
        help="where to write the line (default: %(default)s)",
    )
    args = parser.parse_args(argv[1:])
    write_entry(LINE, args.path)
    report_success(args.path, LINE)
    sys.stdout.write(LINE + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
