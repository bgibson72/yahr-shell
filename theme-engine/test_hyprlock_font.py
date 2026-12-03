#!/usr/bin/env python3
"""hyprlock.conf must track the Settings UI font."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from yahr_theme import apply, paths, templates


class HyprlockFontTests(unittest.TestCase):
    def test_resolve_ui_font_catalog_keys(self) -> None:
        self.assertEqual(apply.resolve_ui_font({"general": {"uiFont": "Manrope"}}), "Manrope")
        self.assertEqual(apply.resolve_ui_font({"general": {"uiFont": "Source Sans"}}), "Source Sans 3")
        self.assertEqual(apply.resolve_ui_font({"general": {"uiFont": "Space Grotesk"}}), "Space Grotesk")
        self.assertEqual(apply.resolve_ui_font({}), "Inter")

    def test_hyprlock_conf_uses_ui_font(self) -> None:
        palette = {
            "name": "Test",
            "bgBase": "#111111",
            "surface0": "#222222",
            "accentBlue": "#89b4fa",
            "accentGreen": "#a6e3a1",
            "accentRed": "#f38ba8",
            "accentYellow": "#f9e2af",
            "accentCyan": "#89dceb",
            "fgPrimary": "#cdd6f4",
            "fgSecondary": "#bac2de",
            "fgTertiary": "#a6adc8",
        }
        text = templates.hyprlock_conf(palette, ui_font="Manrope")
        self.assertIn("$ui = Manrope", text)
        self.assertIn("$uiBold = Manrope", text)
        self.assertIn("font_family = $uiBold", text)
        self.assertIn("font_family = $ui", text)
        self.assertNotIn("ExtraBold", text)
        self.assertNotIn("$ui = Inter", text)

    def test_hyprlock_path_leaves_checkout_when_symlinked(self) -> None:
        tracked = paths.repo_root() / "hypr" / "hyprlock.conf"
        self.assertTrue(tracked.is_file())
        before = tracked.read_bytes()
        old = os.environ.get("HOME")
        try:
            with tempfile.TemporaryDirectory() as tmp:
                home = Path(tmp) / "home"
                hypr = home / ".config" / "hypr"
                hypr.mkdir(parents=True)
                live = hypr / "hyprlock.conf"
                live.symlink_to(tracked)
                os.environ["HOME"] = str(home)
                self.assertEqual(paths.hyprlock_conf(), home / ".config" / "yahr" / "hyprlock.conf")

                live.unlink()
                live.write_text("$ui = Inter\n")
                self.assertEqual(paths.hyprlock_conf(), live)
        finally:
            if old is None:
                os.environ.pop("HOME", None)
            else:
                os.environ["HOME"] = old
        self.assertEqual(tracked.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
