#!/usr/bin/env python3
"""One sentence, one unpopular truth: the AI babysitting paradox.

We were promised that AI would take our jobs so we could finally relax.
Instead the job changed shape: now we spend the whole day watching over
an AI that does our jobs, badly, while we correct it. The punchline is
the reversal — the tool we built to free us hired us as its unpaid
supervisor. One fixed line, written to a file by this dependency-free
script, verified byte for byte on the way out.
"""

import argparse
import os
import sys

TRUTH = (
    "We built AI to do our jobs so we could finally relax, and now we "
    "spend all day babysitting the AI doing our jobs badly."
)

DEFAULT_PATH = "/output/entry.txt"


def build_bytes():
    """The truth plus one trailing newline, as UTF-8 bytes."""
    return (TRUTH + "\n").encode("utf-8")


def destination():
    """Resolve the output path from OUTPUT_PATH, falling back to default.

    Whitespace-only values count as unset, so an accidental empty export
    never turns the target into a relative path in the current directory.
    """
    raw = os.environ.get("OUTPUT_PATH", "")
    if raw.strip():
        return raw.strip()
    return DEFAULT_PATH


def save(path):
    """Write the truth to path, creating parent dirs, mode 0644."""
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(build_bytes())
    os.chmod(path, 0o644)


def inspect(path):
    """Return (True, '') if the file holds exactly the expected bytes.

    Otherwise return (False, reason) with a distinct reason for each
    failure mode: the file is missing, it cannot be read, or its bytes
    differ from the truth (with both sizes, so a truncation is obvious).
    """
    expected = build_bytes()
    try:
        with open(path, "rb") as handle:
            actual = handle.read()
    except FileNotFoundError:
        return False, "output file is missing: %s" % path
    except OSError as exc:
        return False, "cannot read output file %s: %s" % (path, exc)
    if actual != expected:
        return False, (
            "output file mismatch: %s holds %d bytes, expected %d"
            % (path, len(actual), len(expected))
        )
    return True, ""


def show_info(path):
    """Print the truth's length and target path, then exit without writing."""
    data = build_bytes()
    print(
        "truth: %d chars, %d bytes (+1 newline on disk) -> %s"
        % (len(TRUTH), len(data), path)
    )


def run(argv=None):
    """Parse flags, write and/or verify the truth, then echo it."""
    parser = argparse.ArgumentParser(
        description="Write one unpopular truth about AI to a file."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify the existing output file without writing anything",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="suppress printing the truth to stdout",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="print metadata about the truth and exit without writing",
    )
    args = parser.parse_args(argv)
    target = destination()
    if args.list:
        show_info(target)
        return 0
    if not args.check:
        save(target)
    ok, reason = inspect(target)
    if not ok:
        print("error: %s" % reason, file=sys.stderr)
        return 1
    if not args.quiet:
        print(TRUTH)
    return 0


if __name__ == "__main__":
    sys.exit(run())
