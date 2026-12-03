#!/usr/bin/env python3
"""Tests for the command line interface of generate_cards.py.

Run from the repository root with:

    python3 -m unittest test_generate_cards -v

Only the standard library is used (unittest, tempfile, zlib, ...).
"""

import contextlib
import io
import os
import struct
import tempfile
import unittest
import zlib

import generate_cards

HERE = os.path.dirname(os.path.abspath(__file__))

# Values that were hard-coded in generate_cards.py before the CLI was added.
# The defaults of --png-dir / --output-dir must keep pointing there.
EXPECTED_PNG_DIR = "data/gfx/cards/default_800x480"
EXPECTED_OUTPUT_DIR = "src/gui/qt6-qml/resources/cards"


def _write_png(path, width, height, pixel):
    """Write a minimal RGBA PNG filled with `pixel` (r, g, b, a)."""
    def chunk(ctype, payload):
        data = ctype + payload
        return struct.pack('>I', len(payload)) + data + \
            struct.pack('>I', zlib.crc32(data) & 0xffffffff)

    ihdr = struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0)
    raw = b''.join(b'\x00' + bytes(pixel) * width for _ in range(height))
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n')
        f.write(chunk(b'IHDR', ihdr))
        f.write(chunk(b'IDAT', zlib.compress(raw)))
        f.write(chunk(b'IEND', b''))


class DefaultPathsTest(unittest.TestCase):
    """Without arguments the script must behave exactly as before."""

    def test_defaults_match_previously_hardcoded_paths(self):
        args = generate_cards.build_parser().parse_args([])
        self.assertEqual(args.png_dir, EXPECTED_PNG_DIR)
        self.assertEqual(args.output_dir, EXPECTED_OUTPUT_DIR)

    def test_module_constants_are_unchanged(self):
        self.assertEqual(generate_cards.PNG_DIR, EXPECTED_PNG_DIR)
        self.assertEqual(generate_cards.OUTPUT_DIR, EXPECTED_OUTPUT_DIR)

    def test_dry_run_is_off_by_default(self):
        args = generate_cards.build_parser().parse_args([])
        self.assertFalse(args.dry_run)


class AlternativePathsTest(unittest.TestCase):
    """--png-dir / --output-dir override the defaults."""

    def test_alternative_paths_are_parsed(self):
        args = generate_cards.build_parser().parse_args(
            ["--png-dir", "/tmp/in", "--output-dir", "/tmp/out"])
        self.assertEqual(args.png_dir, "/tmp/in")
        self.assertEqual(args.output_dir, "/tmp/out")

    def test_dry_run_flag_is_parsed(self):
        args = generate_cards.build_parser().parse_args(["--dry-run"])
        self.assertTrue(args.dry_run)
        self.assertEqual(args.png_dir, EXPECTED_PNG_DIR)
        self.assertEqual(args.output_dir, EXPECTED_OUTPUT_DIR)

    def test_card_files_use_given_directories(self):
        cards = list(generate_cards.card_files("/in", "/out"))
        self.assertEqual([c[0] for c in cards], list(range(52)))
        self.assertEqual(cards[0][2], os.path.join("/in", "0.png"))
        self.assertEqual(cards[0][3], os.path.join("/out", "0.svg"))
        self.assertEqual(cards[51][2], os.path.join("/in", "51.png"))
        self.assertEqual(cards[51][3], os.path.join("/out", "51.svg"))

    def test_generate_svg_reads_from_given_png_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_png(os.path.join(tmp, "0.png"), 2, 2, (255, 0, 0, 255))
            svg = generate_cards.generate_svg(0, "#FF0000", tmp)
        self.assertTrue(svg.startswith('<svg xmlns='))
        self.assertTrue(svg.endswith('</svg>'))
        # The 2x2 red PNG has ink in every pixel, so rects must be emitted.
        self.assertIn('<rect fill="#FF0000"', svg)

    def test_generate_svg_does_not_fall_back_to_default_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                generate_cards.generate_svg(0, "#FF0000", tmp)


class DryRunTest(unittest.TestCase):
    """--dry-run lists what would be generated and writes nothing."""

    def test_dry_run_lists_cards_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            png_dir = os.path.join(tmp, "png")       # does not exist
            out_dir = os.path.join(tmp, "svg")       # must stay absent
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                rc = generate_cards.main(
                    ["--dry-run", "--png-dir", png_dir, "--output-dir", out_dir])
            output = stdout.getvalue()

            self.assertEqual(rc, 0)
            self.assertFalse(os.path.exists(out_dir))
            listed = [line for line in output.splitlines()
                      if "->" in line and line.strip().split()[0].isdigit()]
            self.assertEqual(len(listed), 52)
            self.assertIn(os.path.join(out_dir, "0.svg"), output)
            self.assertIn(os.path.join(out_dir, "51.svg"), output)
            self.assertIn(os.path.join(png_dir, "0.png"), output)
            self.assertIn("52", output)


class GenerationTest(unittest.TestCase):
    """A real run writes the 52 SVGs into --output-dir."""

    def test_generates_all_cards_into_output_dir(self):
        png_dir = os.path.join(HERE, EXPECTED_PNG_DIR)
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = os.path.join(tmp, "cards")
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                rc = generate_cards.main(
                    ["--png-dir", png_dir, "--output-dir", out_dir])

            self.assertEqual(rc, 0)
            written = sorted(os.listdir(out_dir))
            self.assertEqual(written, sorted(f"{i}.svg" for i in range(52)))
            with open(os.path.join(out_dir, "0.svg")) as f:
                self.assertIn('<rect fill="#FF0000"', f.read())
            with open(os.path.join(out_dir, "51.svg")) as f:
                self.assertIn('<rect fill="#000000"', f.read())


if __name__ == "__main__":
    unittest.main()
