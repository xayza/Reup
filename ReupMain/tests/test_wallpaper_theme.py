from __future__ import annotations

import colorsys
import os
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from reupmain.desktop.wallpaper_theme import adjust_accent_rgb, choose_accent_from_pixels


ROOT = Path(__file__).resolve().parents[1]


class WallpaperThemeTests(unittest.TestCase):
    def test_adjustment_keeps_accent_readable_on_dark_surfaces(self):
        for rgb in ((20, 40, 180), (240, 220, 40), (30, 30, 30), (250, 250, 250)):
            adjusted = adjust_accent_rgb(rgb)
            _hue, lightness, saturation = colorsys.rgb_to_hls(*(channel / 255 for channel in adjusted))
            self.assertGreaterEqual(lightness, 0.54)
            self.assertLessEqual(lightness, 0.69)
            if rgb[0] != rgb[1] or rgb[1] != rgb[2]:
                self.assertGreaterEqual(saturation, 0.34)

    def test_dominant_vibrant_wallpaper_color_wins_over_gray_background(self):
        pixels = [(35, 35, 35, 255)] * 80 + [(30, 90, 220, 255)] * 45 + [(30, 90, 220, 0)] * 20
        red, green, blue = choose_accent_from_pixels(pixels)
        self.assertGreater(blue, red)
        self.assertGreater(blue, green)

    def test_qml_theme_is_wired_to_wallpaper_accent(self):
        main_py = (ROOT / "src/reupmain/desktop/main.py").read_text(encoding="utf-8")
        main_qml = (ROOT / "src/reupmain/desktop/qml/Main.qml").read_text(encoding="utf-8")
        theme = (ROOT / "src/reupmain/desktop/qml/Theme.qml").read_text(encoding="utf-8")
        self.assertIn("WallpaperTheme", main_py)
        self.assertIn("Theme.wallpaperAccent = WallpaperTheme.accentColor", main_qml)
        self.assertIn("readonly property color interactive: wallpaperAccent", theme)
        self.assertIn("readonly property color focus: Qt.lighter(wallpaperAccent", theme)


if __name__ == "__main__":
    unittest.main()
