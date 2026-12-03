#!/usr/bin/env python3
"""Tester tests for the command line contract of generate_cards.py.

These complement test_generate_cards.py (written by the builder) and focus on
the parts of the agreed contract that were not covered there:

  * the ``--help`` / usage surface of the three new options,
  * ``--dry-run`` must not write *and* must not touch an existing output dir,
    and it must not even read the PNGs,
  * the error paths (unknown option, missing PNG dir, output dir is a file),
  * the alternative directories must not leak into the module constants, so a
    later run without arguments still behaves exactly like before,
  * no new (non standard library) dependency was introduced.

Run from the repository root with:

    python3 -m unittest test_generate_cards_cli -v
"""

import ast
import contextlib
import io
import os
import sys
import tempfile
import unittest

import generate_cards

HERE = os.path.dirname(os.path.abspath(__file__))

# Paths that were hard-coded in generate_cards.py before the CLI existed.
EXPECTED_PNG_DIR = "data/gfx/cards/default_800x480"
EXPECTED_OUTPUT_DIR = "src/gui/qt6-qml/resources/cards"

CARD_COUNT = 52


def _run_main(argv):
    """Run generate_cards.main(argv) and return (exit_code, stdout)."""
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        rc = generate_cards.main(argv)
    return rc, stdout.getvalue()


def _listed_pairs(output):
    """Parse the '<idx> <png> -> <svg>' lines of a --dry-run listing."""
    pairs = []
    for line in output.splitlines():
        if "->" not in line:
            continue
        left, right = line.split("->", 1)
        parts = left.split()
        if not parts or not parts[0].isdigit():
            continue
        pairs.append((int(parts[0]), parts[1], right.strip()))
    return pairs


class HelpAndUsageTest(unittest.TestCase):
    """The three new options must be discoverable on the command line."""

    def test_help_mentions_all_three_options(self):
        help_text = generate_cards.build_parser().format_help()
        self.assertIn("--png-dir", help_text)
        self.assertIn("--output-dir", help_text)
        self.assertIn("--dry-run", help_text)

    def test_help_documents_the_defaults(self):
        help_text = generate_cards.build_parser().format_help()
        self.assertIn(EXPECTED_PNG_DIR, help_text)
        self.assertIn(EXPECTED_OUTPUT_DIR, help_text)

    def test_help_option_exits_zero(self):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            with self.assertRaises(SystemExit) as cm:
                generate_cards.main(["--help"])
        self.assertEqual(cm.exception.code, 0)
        self.assertIn("--png-dir", stdout.getvalue())

    def test_unknown_option_is_a_usage_error(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(SystemExit) as cm:
                    generate_cards.main(["--png-dir", "/in", "--nope"])
        self.assertNotEqual(cm.exception.code, 0)


class DryRunContractTest(unittest.TestCase):
    """--dry-run lists, writes nothing and reads nothing."""

    def test_dry_run_lists_every_card_index_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            png_dir = os.path.join(tmp, "png")
            out_dir = os.path.join(tmp, "svg")
            rc, output = _run_main(
                ["--dry-run", "--png-dir", png_dir, "--output-dir", out_dir])
            pairs = _listed_pairs(output)

            self.assertEqual(rc, 0)
            self.assertEqual([p[0] for p in pairs], list(range(CARD_COUNT)))
            for card_idx, png_path, svg_path in pairs:
                self.assertEqual(png_path, os.path.join(png_dir, f"{card_idx}.png"))
                self.assertEqual(svg_path, os.path.join(out_dir, f"{card_idx}.svg"))

    def test_dry_run_does_not_create_output_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = os.path.join(tmp, "deep", "nested", "svg")
            _run_main(["--dry-run", "--output-dir", out_dir])
            self.assertFalse(os.path.exists(os.path.dirname(out_dir)))
            self.assertFalse(os.path.exists(out_dir))

    def test_dry_run_leaves_existing_output_dir_untouched(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = os.path.join(tmp, "cards")
            os.mkdir(out_dir)
            sentinel = os.path.join(out_dir, "sentinel.txt")
            with open(sentinel, "w") as f:
                f.write("keep me")

            rc, output = _run_main(
                ["--dry-run", "--png-dir", os.path.join(HERE, EXPECTED_PNG_DIR),
                 "--output-dir", out_dir])

            self.assertEqual(rc, 0)
            self.assertEqual(len(_listed_pairs(output)), CARD_COUNT)
            self.assertEqual(os.listdir(out_dir), ["sentinel.txt"])
            with open(sentinel) as f:
                self.assertEqual(f.read(), "keep me")

    def test_dry_run_does_not_read_the_pngs(self):
        """A dry run only lists paths, so unreadable PNGs must not matter."""
        with tempfile.TemporaryDirectory() as tmp:
            png_dir = os.path.join(tmp, "png")
            os.mkdir(png_dir)
            for card_idx in range(CARD_COUNT):
                with open(os.path.join(png_dir, f"{card_idx}.png"), "wb") as f:
                    f.write(b"this is not a PNG at all")

            rc, output = _run_main(
                ["--dry-run", "--png-dir", png_dir,
                 "--output-dir", os.path.join(tmp, "svg")])

            self.assertEqual(rc, 0)
            self.assertEqual(len(_listed_pairs(output)), CARD_COUNT)

    def test_dry_run_with_defaults_lists_repo_relative_paths(self):
        rc, output = _run_main(["--dry-run"])
        pairs = _listed_pairs(output)

        self.assertEqual(rc, 0)
        self.assertEqual([p[0] for p in pairs], list(range(CARD_COUNT)))
        self.assertEqual(pairs[0][1], os.path.join(EXPECTED_PNG_DIR, "0.png"))
        self.assertEqual(pairs[0][2], os.path.join(EXPECTED_OUTPUT_DIR, "0.svg"))


class ErrorPathTest(unittest.TestCase):
    """Predictable failures must stay explicit and must not write half a deck."""

    def test_missing_png_dir_raises_and_writes_no_svg(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = os.path.join(tmp, "cards")
            with self.assertRaises(FileNotFoundError):
                _run_main(["--png-dir", os.path.join(tmp, "no-such-dir"),
                           "--output-dir", out_dir])
            svgs = []
            if os.path.isdir(out_dir):
                svgs = [n for n in os.listdir(out_dir) if n.endswith(".svg")]
            self.assertEqual(svgs, [])

    def test_output_dir_that_is_a_file_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_file = os.path.join(tmp, "cards")
            with open(out_file, "w") as f:
                f.write("")
            with self.assertRaises(OSError):
                _run_main(["--png-dir", os.path.join(HERE, EXPECTED_PNG_DIR),
                           "--output-dir", out_file])

    def test_output_dir_is_created_recursively(self):
        png_dir = os.path.join(HERE, EXPECTED_PNG_DIR)
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = os.path.join(tmp, "a", "b", "cards")
            rc, _ = _run_main(["--png-dir", png_dir, "--output-dir", out_dir])
            self.assertEqual(rc, 0)
            self.assertEqual(sorted(os.listdir(out_dir)),
                             sorted(f"{i}.svg" for i in range(CARD_COUNT)))


class NoLeakTest(unittest.TestCase):
    """Alternatives apply to one run only; the defaults stay the old ones."""

    def test_alternative_dirs_do_not_change_module_constants(self):
        with tempfile.TemporaryDirectory() as tmp:
            _run_main(["--dry-run", "--png-dir", os.path.join(tmp, "in"),
                       "--output-dir", os.path.join(tmp, "out")])
        self.assertEqual(generate_cards.PNG_DIR, EXPECTED_PNG_DIR)
        self.assertEqual(generate_cards.OUTPUT_DIR, EXPECTED_OUTPUT_DIR)
        args = generate_cards.build_parser().parse_args([])
        self.assertEqual(args.png_dir, EXPECTED_PNG_DIR)
        self.assertEqual(args.output_dir, EXPECTED_OUTPUT_DIR)

    def test_png_dir_option_does_not_move_the_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = generate_cards.build_parser().parse_args(
                ["--png-dir", os.path.join(tmp, "in")])
        self.assertEqual(args.output_dir, EXPECTED_OUTPUT_DIR)

    def test_output_dir_option_does_not_move_the_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = generate_cards.build_parser().parse_args(
                ["--output-dir", os.path.join(tmp, "out")])
        self.assertEqual(args.png_dir, EXPECTED_PNG_DIR)

    def test_default_png_dir_really_holds_the_52_cards(self):
        png_dir = os.path.join(HERE, EXPECTED_PNG_DIR)
        self.assertTrue(os.path.isdir(png_dir))
        present = set(os.listdir(png_dir))
        # The deck directory also carries flipside.png and the style xml.
        missing = [f"{i}.png" for i in range(CARD_COUNT) if f"{i}.png" not in present]
        self.assertEqual(missing, [])


class NoNewDependencyTest(unittest.TestCase):
    """The CLI must use the standard library only."""

    def test_generate_cards_imports_only_stdlib(self):
        path = os.path.join(HERE, "generate_cards.py")
        with open(path) as f:
            tree = ast.parse(f.read(), path)

        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported.add(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                if node.level == 0 and node.module:
                    imported.add(node.module.split(".")[0])

        allowed = {"argparse", "os", "struct", "zlib"}
        self.assertTrue(imported <= allowed,
                        f"unexpected imports: {sorted(imported - allowed)}")
        stdlib = getattr(sys, "stdlib_module_names", None)
        if stdlib is not None:
            self.assertTrue(imported <= stdlib,
                            f"non-stdlib imports: {sorted(imported - stdlib)}")


if __name__ == "__main__":
    unittest.main()
