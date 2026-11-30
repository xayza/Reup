"""Windows wallpaper accent color for the desktop theme.

The QML theme keeps graphite surfaces for readability and derives its
interactive accent from the current Windows wallpaper.  On non-Windows
systems, or when the wallpaper cannot be read, the previous copper accent is
used as a stable fallback.
"""

from __future__ import annotations

import colorsys
import os
import sys
from collections.abc import Iterable
from pathlib import Path

from PySide6.QtCore import QObject, Property, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QImage, QImageReader
from PySide6.QtQml import QmlNamedElement, QmlSingleton

QML_IMPORT_NAME = "ReupMain"
QML_IMPORT_MAJOR_VERSION = 1

FALLBACK_ACCENT_HEX = "#C4915E"
Pixel = tuple[int, int, int, int]


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def adjust_accent_rgb(rgb: tuple[int, int, int]) -> tuple[int, int, int]:
    """Adjust a wallpaper color so it stays readable on the dark UI."""

    red, green, blue = (channel / 255 for channel in rgb)
    hue, lightness, saturation = colorsys.rgb_to_hls(red, green, blue)
    if saturation < 0.08:
        lightness = 0.62
        saturation = 0.0
    else:
        saturation = _clamp(saturation, 0.35, 0.72)
        lightness = _clamp(lightness, 0.55, 0.68)
    adjusted = colorsys.hls_to_rgb(hue, lightness, saturation)
    return tuple(round(channel * 255) for channel in adjusted)


def choose_accent_from_pixels(pixels: Iterable[Pixel]) -> tuple[int, int, int]:
    """Pick a vibrant dominant color from sampled wallpaper pixels."""

    buckets: dict[tuple[int, int, int], list[int]] = {}
    fallback_total = [0, 0, 0, 0]
    for red, green, blue, alpha in pixels:
        if alpha < 128:
            continue
        fallback_total[0] += red
        fallback_total[1] += green
        fallback_total[2] += blue
        fallback_total[3] += 1
        key = (red >> 4, green >> 4, blue >> 4)
        bucket = buckets.setdefault(key, [0, 0, 0, 0])
        bucket[0] += red
        bucket[1] += green
        bucket[2] += blue
        bucket[3] += 1

    if not buckets:
        fallback = QColor(FALLBACK_ACCENT_HEX)
        return fallback.red(), fallback.green(), fallback.blue()

    best_rgb: tuple[int, int, int] | None = None
    best_score = -1.0
    for red_sum, green_sum, blue_sum, count in buckets.values():
        red = red_sum / count
        green = green_sum / count
        blue = blue_sum / count
        _hue, lightness, saturation = colorsys.rgb_to_hls(red / 255, green / 255, blue / 255)
        lightness_factor = 1.0 - abs(lightness - 0.5) * 0.9
        score = count * (0.35 + saturation) * max(lightness_factor, 0.1)
        if score > best_score:
            best_score = score
            best_rgb = (round(red), round(green), round(blue))

    if best_rgb is None:
        count = max(fallback_total[3], 1)
        best_rgb = (
            round(fallback_total[0] / count),
            round(fallback_total[1] / count),
            round(fallback_total[2] / count),
        )
    return adjust_accent_rgb(best_rgb)


def accent_from_image(image: QImage) -> QColor:
    if image.isNull():
        return QColor(FALLBACK_ACCENT_HEX)
    sample = image.scaled(96, 96, Qt.AspectRatioMode.KeepAspectRatio)
    sample = sample.convertToFormat(QImage.Format.Format_ARGB32)
    pixels: list[Pixel] = []
    for y in range(sample.height()):
        for x in range(sample.width()):
            color = sample.pixelColor(x, y)
            pixels.append((color.red(), color.green(), color.blue(), color.alpha()))
    red, green, blue = choose_accent_from_pixels(pixels)
    return QColor(red, green, blue)


def windows_wallpaper_path() -> Path | None:
    if sys.platform != "win32":
        return None
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop") as key:
            value, _kind = winreg.QueryValueEx(key, "WallPaper")
        path = Path(os.path.expandvars(str(value)))
        if path.is_file():
            return path
    except (OSError, ValueError):
        pass

    appdata = os.environ.get("APPDATA")
    if appdata:
        transcoded = Path(appdata) / "Microsoft" / "Windows" / "Themes" / "TranscodedWallpaper"
        if transcoded.is_file():
            return transcoded
    return None


def windows_accent_color() -> QColor | None:
    if sys.platform != "win32":
        return None
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\DWM") as key:
            value, _kind = winreg.QueryValueEx(key, "AccentColor")
        accent = int(value)
        red = accent & 0xFF
        green = (accent >> 8) & 0xFF
        blue = (accent >> 16) & 0xFF
        adjusted = adjust_accent_rgb((red, green, blue))
        return QColor(*adjusted)
    except (OSError, ValueError):
        return None


def load_wallpaper_accent() -> QColor:
    path = windows_wallpaper_path()
    if path is not None:
        reader = QImageReader(str(path))
        reader.setAutoTransform(True)
        image = reader.read()
        if not image.isNull():
            return accent_from_image(image)
    return windows_accent_color() or QColor(FALLBACK_ACCENT_HEX)


@QmlNamedElement("WallpaperTheme")
@QmlSingleton
class WallpaperTheme(QObject):
    """QML-facing accent color that refreshes when the wallpaper changes."""

    accentChanged = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._accent = load_wallpaper_accent()
        self._signature = self._current_signature()
        self._timer = QTimer(self)
        self._timer.setInterval(30_000)
        self._timer.timeout.connect(self.refresh)
        self._timer.start()

    def _current_signature(self) -> tuple[str, int, int] | None:
        path = windows_wallpaper_path()
        if path is None:
            return None
        try:
            stat = path.stat()
        except OSError:
            return None
        return str(path), stat.st_mtime_ns, stat.st_size

    def _get_accent(self) -> QColor:
        return self._accent

    accentColor = Property(QColor, _get_accent, notify=accentChanged)

    def refresh(self) -> None:
        signature = self._current_signature()
        if signature == self._signature:
            return
        self._signature = signature
        accent = load_wallpaper_accent()
        if accent != self._accent:
            self._accent = accent
            self.accentChanged.emit()
