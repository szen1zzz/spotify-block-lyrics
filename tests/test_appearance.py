import curses
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from spotify_block_lyrics.appearance import (
    DEFAULT,
    PRESETS,
    ColorMenu,
    load_color,
    save_color,
    terminal_index,
)


class AppearanceTests(unittest.TestCase):
    def test_colors_are_validated_and_saved_independently(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(Path, "home", return_value=Path(folder)),
        ):
            self.assertEqual(load_color(), DEFAULT)
            save_color("#8FC7FF")
            self.assertEqual(load_color(), "#8fc7ff")
            self.assertEqual(len(list(Path(folder).rglob("*.json"))), 1)
            with self.assertRaises(ValueError):
                save_color("invalid")

    def test_menu_selects_one_preset(self):
        menu = ColorMenu()
        menu.active = True
        menu.handle(curses.KEY_DOWN)
        self.assertEqual(menu.handle(10), PRESETS[1][1])
        self.assertFalse(menu.active)

    def test_letter_navigation(self):
        menu = ColorMenu()
        menu.active = True
        menu.handle(ord("s"))
        self.assertEqual(menu.selection, 1)
        menu.handle(ord("W"))
        self.assertEqual(menu.selection, 0)
        menu.handle(ord("S"))
        self.assertEqual(menu.handle(10), PRESETS[1][1])

    def test_custom_hex_and_cancel(self):
        menu = ColorMenu()
        menu.active = True
        menu.selection = len(PRESETS)
        menu.handle(10)
        for char in "91d6ac":
            menu.handle(ord(char))
        self.assertEqual(menu.handle(10), "#91d6ac")
        menu.active = True
        self.assertIsNone(menu.handle(27))
        self.assertFalse(menu.active)

    def test_terminal_indices_are_in_range(self):
        for _, value in PRESETS:
            self.assertTrue(0 <= terminal_index(value, 256) < 256)
            self.assertTrue(0 <= terminal_index(value, 8) < 8)


if __name__ == "__main__":
    unittest.main()
