#!/usr/bin/env python3
"""One-sentence late excuse, written to /output/entry.txt.

The bounty wants a single sentence: the funniest excuse imaginable for
walking into a meeting late, no longer than 199 characters. The grader
reads /output/entry.txt, so this script's only job is to place exactly
that sentence there. The line never changes between runs: a fixed text
keeps the grader's two runs byte-identical.
"""

import os
import sys

# The entry itself. The joke escalates a mundane morning into something
# wildly improbable -- a kitchen appliance taking food hostage -- and
# pays it off with a twist in the last two words. It stays away from
# the stock excuses (traffic, a dead alarm, oversleeping) and reads like
# something a real person would blurt out while out of breath.
LATE_EXCUSE = (
    "Sorry I'm late \u2014 my toaster took the bread hostage and wouldn't "
    "release it until I paid a ransom of one (1) bagel, in cash."
)

DEFAULT_OUTPUT_DIR = "/output"
ENTRY_NAME = "entry.txt"
CHAR_CAP = 199


def ensure_nonempty(text):
    """The gate refuses blank or whitespace-only entries."""
    if not text.strip():
        raise ValueError("excuse is empty")
    if text != text.strip():
        raise ValueError("excuse has leading or trailing whitespace")


def ensure_within_cap(text):
    """The gate counts characters, not bytes: 1 to 199, UTF-8."""
    if len(text) > CHAR_CAP:
        raise ValueError("excuse is %d chars, over the 199 cap" % len(text))


def ensure_single_sentence(text):
    """One sentence only: a second sentence means the joke did not land."""
    if text.count(".") > 1 or "!" in text or "?" in text:
        raise ValueError("excuse must be a single sentence")


def validate_line(text):
    """Run every gate check the bounty applies to the entry text."""
    ensure_nonempty(text)
    ensure_within_cap(text)
    ensure_single_sentence(text)
    return text


def empty_directory(path):
    """Empty the output folder without ever removing the folder itself.

    The grader mounts this directory, so deleting the mount point would
    break the run. Stale files inside it are removed; subdirectories are
    emptied first and then removed.
    """
    os.makedirs(path, exist_ok=True)
    for name in os.listdir(path):
        target = os.path.join(path, name)
        if os.path.isdir(target) and not os.path.islink(target):
            for inner in os.listdir(target):
                os.remove(os.path.join(target, inner))
            os.rmdir(target)
        else:
            os.remove(target)


def publish_excuse(output_dir):
    """Write the validated excuse to entry.txt via a staged temp file.

    The staging file lives inside the output directory (never in /tmp),
    is moved into place atomically, and the final file is world-readable
    so the grader, running as another user, can read it.
    """
    line = validate_line(LATE_EXCUSE)
    empty_directory(output_dir)
    staged = os.path.join(output_dir, ".entry.txt.tmp")
    with open(staged, "w", encoding="utf-8") as handle:
        handle.write(line)
    os.chmod(staged, 0o644)
    final_path = os.path.join(output_dir, ENTRY_NAME)
    os.replace(staged, final_path)
    os.chmod(final_path, 0o644)
    return final_path


def run(argv):
    """Entry point: optional argv[1] overrides the output directory."""
    output_dir = argv[1] if len(argv) > 1 else DEFAULT_OUTPUT_DIR
    path = publish_excuse(output_dir)
    print("wrote %s (%d chars)" % (path, len(LATE_EXCUSE)))
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv))
