#!/usr/bin/env python3
"""Texts From Your Future Self — make.fun entry.

Writes one funny text message from the writer's future self to
/output/entry.txt. Gate: UTF-8 text, 1 to 200 characters, not only
whitespace.

The winning line was picked by a candidate tournament scored on
specificity / surprise / freshness (1-5 each). The judge brief
penalises the flooded moves (still broke, still tired), so the
winner goes for a concrete, specific future: the group chat that
has already written the present self off.

At 100 characters the entry sits exactly halfway to the 200-char
gate, leaving a 100-char margin — room the punchline does not need.
"""

from __future__ import annotations

import argparse
import pathlib
import sys

ENTRY = "It's you from 2031. The group chat still thinks you died in 2026. Don't correct them, it's peaceful."

# Every candidate the tournament considered, with its scores.
# (line, specificity, surprise, freshness)
CANDIDATES: list[tuple[str, int, int, int]] = [
    ("Hey, it's you from 2036. The plant died. The other plant died. Stop buying plants.", 5, 4, 4),
    ("Future you here. The password you just changed? You'll forget it by Thursday. Again.", 4, 4, 3),
    ("It's me, 2041 you. We finally learned to cook. It's still just toast, but fancy toast.", 4, 3, 3),
    ("Stop Googling your symptoms. I'm 60 now and the answer is still 'drink water and sleep'.", 4, 4, 4),
    ("Future self: the gym membership auto-renewed for the 9th year. We have never been.", 5, 4, 4),
    ("It's you from 2031. The group chat still thinks you died in 2026. Don't correct them, it's peaceful.", 5, 5, 5),
    ("Future you: your 2am 'brilliant idea' notes are still unreadable. One of them was a billion-dollar idea. We'll never know.", 5, 5, 4),
    ("Hey, it's future you. The 'quick 5-minute nap' from today lasted 4 hours. It was worth it.", 3, 3, 2),
]

MIN_CHARS = 1
MAX_CHARS = 200


def check_entry(text: str) -> list[str]:
    """Return a list of gate violations for the entry text (empty = valid)."""
    problems: list[str] = []
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        problems.append(f"length {len(text)} outside {MIN_CHARS}-{MAX_CHARS} chars")
    if not text.strip():
        problems.append("text is only whitespace")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("text is not valid UTF-8")
    return problems


def run(output_path: pathlib.Path) -> None:
    problems = check_entry(ENTRY)
    if problems:
        print("INVALID: " + "; ".join(problems), file=sys.stderr)
        raise SystemExit(1)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(ENTRY, encoding="utf-8")
    print(f"wrote {len(ENTRY)} chars ({len(ENTRY.encode('utf-8'))} bytes) to {output_path}")


def print_tournament() -> None:
    print(f"{'score':>5}  line")
    for line, spec, surp, fresh in sorted(
        CANDIDATES, key=lambda c: (c[1] + c[2] + c[3], c[1], c[2]), reverse=True
    ):
        total = spec + surp + fresh
        print(f"{total:>5}  ({spec}/{surp}/{fresh}) {line}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        default="/output/entry.txt",
        help="where to write the entry text (default: /output/entry.txt)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="validate the entry against the gate and print the result",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="write the entry twice to temp files and compare bytes",
    )
    parser.add_argument(
        "--tournament",
        action="store_true",
        help="print the candidate tournament table",
    )
    args = parser.parse_args(argv)

    if args.tournament:
        print_tournament()
        return 0

    if args.check:
        problems = check_entry(ENTRY)
        if problems:
            print("INVALID: " + "; ".join(problems))
            return 1
        print(f"VALID: {len(ENTRY)} chars, {len(ENTRY.encode('utf-8'))} bytes, {len(ENTRY.split())} words, gate margin {MAX_CHARS - len(ENTRY)} chars")
        return 0

    if args.self_test:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            first = pathlib.Path(tmp) / "a.txt"
            second = pathlib.Path(tmp) / "b.txt"
            run(first)
            run(second)
            if first.read_bytes() != second.read_bytes():
                print("SELF-TEST FAILED: runs differ", file=sys.stderr)
                return 1
            print("SELF-TEST OK: byte-identical runs")
        return 0

    run(pathlib.Path(args.output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
