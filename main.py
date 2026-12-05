#!/usr/bin/env python3
"""The Router's Alibi - a one-line alibi entry for make.fun.

The entry is a single sentence (85 characters, well inside the
1-140 character gate) written to /output/entry.txt.

Structure of this module, in call order:

1. :func:`build_line` assembles the alibi sentence from its semantic
   parts (address, claim, separator, culprit, twist) so each part of
   the joke is visible and editable on its own line.
2. :func:`validate` enforces the competition gate before anything is
   written: one line, 1-140 UTF-8 characters, no embedded newline.
3. :func:`write_entry` creates the output directory and writes the
   line plus exactly one trailing newline.
4. :func:`verify_entry` reads the file back and compares its bytes
   against the expected payload, so a silent short write can never
   pass unnoticed.

Pure standard library only: ``os`` and ``sys``. No third-party
packages, no network access, no randomness, no time dependence --
the output is fully deterministic.
"""

import os
import sys

# --- Entry content -------------------------------------------------------

# The alibi, split into its semantic parts. Joined with single spaces by
# build_line(); the assembled sentence must read exactly:
#   "Your Honour, I was blinking the whole time - the microwave did
#    it, and it has priors."
_LINE_PARTS = (
    "Your Honour,",
    "I was blinking the whole time",
    "-",
    "the microwave did it,",
    "and it has priors.",
)

# Gate limits from the competition requirements (slug
# u-adzinsyariif-the-router-s-alibi-28df300e): /output/entry.txt must
# hold 1-140 UTF-8 characters on a single line.
MIN_LENGTH = 1
MAX_LENGTH = 140

OUTPUT_PATH = "/output/entry.txt"


# --- Line construction ---------------------------------------------------


def build_line():
    """Assemble the entry sentence from its semantic parts.

    Returns:
        str: The exact 85-character alibi sentence, with no trailing
        newline (the newline is added only at write time).
    """
    line = " ".join(_LINE_PARTS)
    return line


# --- Validation ----------------------------------------------------------


def validate(line):
    """Check *line* against the competition gate.

    The gate requires a single line of 1-140 UTF-8 characters. Anything
    outside that range, anything containing a line break, or anything
    that is not text at all is rejected before a file is touched.

    Args:
        line: The candidate entry sentence.

    Returns:
        str: The validated line, unchanged.

    Raises:
        TypeError: If *line* is not a string.
        ValueError: If *line* violates any gate rule.
    """
    if not isinstance(line, str):
        raise TypeError("entry line must be a string, got %r" % type(line).__name__)
    if "\n" in line or "\r" in line:
        raise ValueError("entry line must be a single line (no line breaks)")
    char_count = len(line)
    if char_count < MIN_LENGTH:
        raise ValueError("entry line is empty (minimum %d character)" % MIN_LENGTH)
    if char_count > MAX_LENGTH:
        raise ValueError(
            "entry line is %d characters, over the %d-character limit"
            % (char_count, MAX_LENGTH)
        )
    # Confirm the line round-trips as UTF-8; the gate counts UTF-8 chars.
    line.encode("utf-8")
    return line


# --- Output --------------------------------------------------------------


def _ensure_output_dir(path):
    """Create the parent directory of *path* if it does not exist."""
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)


def _expected_bytes(line):
    """Return the exact bytes the output file must contain."""
    return (line + "\n").encode("utf-8")


def write_entry(line, path=OUTPUT_PATH):
    """Write *line* plus one trailing newline to *path*.

    Args:
        line: The validated entry sentence (no trailing newline).
        path: Destination file; defaults to ``OUTPUT_PATH``.

    Returns:
        str: The path written to.
    """
    _ensure_output_dir(path)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")
    return path


def verify_entry(line, path=OUTPUT_PATH):
    """Read *path* back and confirm it holds exactly the expected bytes.

    Args:
        line: The entry sentence that should be in the file.
        path: The file to check.

    Raises:
        ValueError: If the file content differs from the expected bytes.
    """
    expected = _expected_bytes(line)
    with open(path, "rb") as handle:
        actual = handle.read()
    if actual != expected:
        raise ValueError(
            "output mismatch in %s: wrote %d bytes, expected %d bytes"
            % (path, len(actual), len(expected))
        )
    return True


# --- Entry point ---------------------------------------------------------


def main(argv=None):
    """Build, validate, write and verify the entry.

    Args:
        argv: Optional argument list; ``--output PATH`` overrides the
            default output path (used for local testing only).

    Returns:
        int: Process exit code (0 on success).
    """
    output_path = OUTPUT_PATH
    args = list(sys.argv[1:] if argv is None else argv)
    if "--output" in args:
        index = args.index("--output")
        try:
            output_path = args[index + 1]
        except IndexError:
            print("error: --output requires a path", file=sys.stderr)
            return 2

    line = build_line()
    validate(line)
    write_entry(line, output_path)
    verify_entry(line, output_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
