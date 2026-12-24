"""Qt-aware theme wiring, A1 of the redesign. The only module that
connects `PaletteProvider` (`g7ctlc/palette.py`, framework-agnostic on
purpose) to Qt's own system-theme signal, so widgets have exactly one
place to connect to for "the theme changed, re-fetch your `Palette` and
icons."

`QStyleHints.colorScheme`/`colorSchemeChanged` need Qt 6.5 (confirmed in
A0). Guarded below, not required by `pyproject.toml` -- apt's own PyQt6
lags real Qt releases (Ubuntu 24.04/Mint 22 ships 6.6.1, Ubuntu
22.04/Mint 21 ships ~6.4), and a deb-installed GUI that can only ever
start in dark mode is a cosmetic wobble, not a reason to crash on
launch (`ModuleNotFoundError`/`AttributeError` both reported by real
apt installs, 2026-12-24; see `debian/changelog`).

Also registers the vendored fonts (A1's fonts.py), found genuinely
unwired while building A5's EmptyState: qss.py's QWidget rule has
requested `font-family: "Atkinson Hyperlegible Next"` since A1, but
nothing ever called load_fonts() anywhere in the running app --
QFontDatabase never knew the family existed, so every build through A4
silently fell back to fonts.py's own FALLBACK_CHAIN (Noto Sans/DejaVu
Sans) instead of the chosen typefaces. Not visibly broken (the fallback
chain is real, readable type), just not what A1 actually specified.
"""

from __future__ import annotations

from PyQt6.QtCore import QObject, Qt, pyqtSignal
from PyQt6.QtGui import QGuiApplication, QStyleHints

from g7ctlc.fonts import load_fonts
from g7ctlc.icon_loader import LucideIconLoader
from g7ctlc.palette import Palette, PaletteProvider, ThemeVariant


def _variant_from_qt(scheme: Qt.ColorScheme) -> ThemeVariant:
    if scheme == Qt.ColorScheme.Light:
        return ThemeVariant.LIGHT
    # Qt.ColorScheme.Dark and Qt.ColorScheme.Unknown both fall back to the
    # dark theme -- matches today's app, which has only ever shipped dark.
    return ThemeVariant.DARK


def _detect_initial_variant(style_hints: QStyleHints) -> ThemeVariant:
    """`colorScheme()` doesn't exist before Qt 6.5 -- `getattr`-guarded,
    same pattern as `fonts.py`'s `_try_enable_tabular_figures`, so a
    system still on an older Qt (apt's own PyQt6, see module docstring)
    starts in the existing dark-only default instead of raising
    `AttributeError` on launch.
    """
    get_scheme = getattr(style_hints, "colorScheme", None)
    if get_scheme is None:
        return ThemeVariant.DARK
    return _variant_from_qt(get_scheme())


class ThemeController(QObject):
    """Owns one `PaletteProvider` and one `LucideIconLoader` for the
    application's lifetime. `paletteChanged` is the one signal every
    themed widget connects to; it fires with the new `Palette` already
    current on `provider`, and the icon cache already cleared, so a slot
    can just re-pull both.
    """

    paletteChanged = pyqtSignal(object)  # emits the new Palette

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        style_hints = QGuiApplication.styleHints()
        initial = _detect_initial_variant(style_hints)
        self.provider = PaletteProvider(initial)
        self.icons = LucideIconLoader()
        self.fonts = load_fonts()
        # colorSchemeChanged is as version-gated as colorScheme() itself
        # (both Qt 6.5) -- on an older binding there's simply no live
        # system-theme signal to connect to, not a reason to crash.
        scheme_changed = getattr(style_hints, "colorSchemeChanged", None)
        if scheme_changed is not None:
            scheme_changed.connect(self._on_system_scheme_changed)

    def _on_system_scheme_changed(self, scheme: Qt.ColorScheme) -> None:
        self.set_variant(_variant_from_qt(scheme))

    def set_variant(self, variant: ThemeVariant) -> None:
        """Also reachable directly, for the app's own theme-override
        preference, not only the system signal."""
        if variant is self.provider.variant:
            return
        self.provider.set_variant(variant)
        self.icons.clear_cache()
        self.paletteChanged.emit(self.provider.current)

    @property
    def palette(self) -> Palette:
        return self.provider.current
