#!/usr/bin/env python3
"""Entry: The Excuse You Blurt Out After Wiping Production.

Writes exactly one line (at most 140 characters, per the bounty gate) to
/output/entry.txt: the excuse a developer blurts out in the first second
after deleting the production database.

The line is a fixed, hand-written string -- this program is not a
generator and takes no input. It is deterministic: every run writes the
exact same bytes. Standard library only, no network, no input files.

Usage:
    python3 main.py                 write /output/entry.txt
    python3 main.py --self-check    verify the line against the gate
                                    (1-140 chars, non-blank, UTF-8)
                                    without writing anything
"""

import hashlib
import os
import sys

LINE = "The backup ran right after I deleted it, so technically we have a perfect backup of nothing."

# The bounty gate: /output/entry.txt must be UTF-8 text of 1 to 140
# characters, not only white space.
MAX_LENGTH = 140
OUTPUT_PATH = "/output/entry.txt"

# SHA-256 of the exact line, recorded so a --self-check run can prove the
# output was not silently altered by an edit.
EXPECTED_SHA256 = "6e37acd25eda9b28189179d8a2810bc1079e4875ddad62a559778953f02aca90"


def validate(line: str) -> None:
    """Raise ValueError if the line would fail the bounty gate.

    Empty and whitespace-only lines are reported separately: an empty
    string means the line was never set, while a whitespace-only string
    means it was set to something that prints as nothing.
    """
    if not line:
        raise ValueError("line is empty")
    if not line.strip():
        raise ValueError("line is only white space")
    if len(line) > MAX_LENGTH:
        raise ValueError(
            "line is %d characters, over the %d-character gate"
            % (len(line), MAX_LENGTH)
        )


def line_sha256(line: str) -> str:
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def self_check() -> int:
    """Verify the line against the gate and its recorded digest."""
    validate(LINE)
    digest = line_sha256(LINE)
    if digest != EXPECTED_SHA256:
        print("self-check FAILED: line digest mismatch", file=sys.stderr)
        print("  got:      %s" % digest, file=sys.stderr)
        print("  expected: %s" % EXPECTED_SHA256, file=sys.stderr)
        return 1
    print("self-check OK: %d chars, sha256 %s" % (len(LINE), digest))
    return 0


def main(argv) -> int:
    if argv and argv[0] in ("--self-check", "--verify"):
        return self_check()
    validate(LINE)
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write(LINE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
