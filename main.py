"""Fastest run-length decoder.

The grader hands each test as the only file in the input directory
(MAKEFUN_INPUT_DIR, default /input) and expects the answer in the
output directory (MAKEFUN_OUTPUT_DIR, default /output) under the same
id with a .out suffix.  When no input directory exists the program
falls back to reading the encoded line from standard input and
writing the decoded string to standard output.

Decoding avoids a per-character Python loop and the re module (whose
import costs more than the decode itself on small tests).  Two
bytes.translate passes, both in C, split the line into its letters
(mapped to 0-25, digits deleted) and its counts (letters turned into
spaces, then split).  A small prebuilt table holds every letter
repeated up to a common count, so the common runs are a table lookup
instead of an allocation; rarer large counts fall back to bytes
multiplication.  Everything is joined once with b''.join.
"""

from os import getenv, listdir
from sys import stdin, stdout

# Letters become spaces so split() yields the count tokens.
_LETTERS_TO_SPACES = bytes.maketrans(
    b"abcdefghijklmnopqrstuvwxyz\r\n", b" " * 28
)
# Letters become 0-25; digits and whitespace are deleted outright.
_LETTERS_TO_INDEX = bytes.maketrans(
    b"abcdefghijklmnopqrstuvwxyz", bytes(range(26))
)
_DELETE = b"0123456789 \t\r\n"

# Benchmarked on the kit's practice and full-size examples, table
# build included: a limit of 20 beat 10/16/32/64/128, because nearly
# every count is below it while the table stays cheap to build.
_TABLE_LIMIT = 20


def decode(data):
    """Decode one run-length encoded line (bytes) to bytes."""
    limit = _TABLE_LIMIT
    rep = []
    for i in range(26):
        full = bytes([97 + i]) * (limit - 1)
        rep.append([full[:n] for n in range(limit)])
    letters = data.translate(_LETTERS_TO_INDEX, _DELETE)
    counts = map(int, data.translate(_LETTERS_TO_SPACES).split())
    return b"".join(
        [
            rep[letter][count]
            if count < limit
            else bytes([letter + 97]) * count
            for letter, count in zip(letters, counts)
        ]
    )


def main():
    input_dir = getenv("MAKEFUN_INPUT_DIR", "/input")
    try:
        name = listdir(input_dir)[0]
    except (OSError, IndexError):
        # No grader input directory: plain stdin -> stdout mode.
        result = decode(stdin.buffer.read())
        stdout.buffer.write(result)
        stdout.buffer.write(b"\n")
        return
    with open(input_dir + "/" + name, "rb") as handle:
        result = decode(handle.read())
    output_dir = getenv("MAKEFUN_OUTPUT_DIR", "/output")
    output_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(output_dir + "/" + output_name, "wb") as handle:
        handle.write(result)
        handle.write(b"\n")


if __name__ == "__main__":
    main()
