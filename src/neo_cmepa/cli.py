"""Command-line interface for Neo-CMEPA."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .converter import NeoCMEPAConverter


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="neo-cmepa",
        description=f"Convert IPA text to Neo-CMEPA {NeoCMEPAConverter.VERSION} control orthography.",
    )
    parser.add_argument(
        "input",
        nargs="?",
        type=Path,
        help="UTF-8 IPA input file. Reads standard input when omitted.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Write UTF-8 output to this file instead of standard output.",
    )
    parser.add_argument(
        "--resyllabify",
        action="store_true",
        help="Enable checked-vowel-biased resyllabification.",
    )
    parser.add_argument(
        "--geminate-diphthong-glides",
        action="store_true",
        help="Copy intervocalic and diphthong-final glides before a vowel.",
    )
    parser.add_argument(
        "--universal-gemination",
        action="store_true",
        help="Enable experimental coda-driven universal gemination.",
    )
    parser.add_argument(
        "--strict-diphthongs",
        action="store_true",
        help="Give each syllabic vowel its own nucleus. Write glides as j/w or nonsyllabic vowels.",
    )
    parser.add_argument(
        "--no-syllabification",
        action="store_true",
        help="Ignore syllable marks and preserve word spacing. Keep coda/intervocalic ff and ll.",
    )
    parser.add_argument(
        "--no-capitalize-lines",
        action="store_true",
        help="Do not capitalize the first alphabetic character of each line.",
    )
    parser.add_argument(
        "--show-notes",
        action="store_true",
        help="Print approximation and repair notes to standard error.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    text = (
        args.input.read_bytes().decode("utf-8")
        if args.input is not None
        else sys.stdin.read()
    )

    converter = NeoCMEPAConverter()
    converted, notes = converter.convert_text(
        text,
        resyllabify_output=args.resyllabify,
        geminate_diphthong_glides=args.geminate_diphthong_glides,
        universal_gemination=args.universal_gemination,
        capitalize_lines=not args.no_capitalize_lines,
        strict_diphthongs=args.strict_diphthongs,
        no_syllabification=args.no_syllabification,
    )

    if args.output is not None:
        args.output.write_text(converted, encoding="utf-8")
    else:
        sys.stdout.write(converted)

    if args.show_notes:
        for note in notes:
            print(f"note: {note}", file=sys.stderr)
    return 0
