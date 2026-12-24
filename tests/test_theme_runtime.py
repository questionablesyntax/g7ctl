"""ThemeController tests, decision D6 (2026-12-24). Runs headless
(offscreen platform); skipped entirely if PyQt6 is absent, same as the
other g7ctlc test modules.

No test exercised ThemeController in isolation before this -- its
`colorScheme()`/`colorSchemeChanged` guard (added for D6) is the actual
fix for the reported crash (AttributeError: 'QStyleHints' object has no
attribute 'colorScheme', apt-installed PyQt6 below Qt 6.5), so it needs
its own direct coverage, not just a hope that it fires correctly when
exercised indirectly through main_window/app tests on this environment's
much newer PyQt6.
"""
import os
import unittest
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PyQt6.QtWidgets import QApplication
except ImportError:  # pragma: no cover - depends on the environment
    QApplication = None


@unittest.skipIf(QApplication is None, "PyQt6 not installed")
class DetectInitialVariantTest(unittest.TestCase):
    """Direct tests of `_detect_initial_variant`, no QApplication needed --
    it only touches the `style_hints` object it's handed."""

    def test_missing_colorScheme_falls_back_to_dark(self):
        """The actual bug: a `QStyleHints`-shaped stub with no
        `colorScheme` attribute at all, matching PyQt6 < 6.5. Must not
        raise AttributeError."""
        from g7ctlc.palette import ThemeVariant
        from g7ctlc.theme_runtime import _detect_initial_variant

        class OldStyleHints:
            pass

        self.assertEqual(_detect_initial_variant(OldStyleHints()), ThemeVariant.DARK)

    def test_present_colorScheme_light_is_honoured(self):
        from PyQt6.QtCore import Qt

        from g7ctlc.palette import ThemeVariant
        from g7ctlc.theme_runtime import _detect_initial_variant

        class NewStyleHints:
            def colorScheme(self):
                return Qt.ColorScheme.Light

        self.assertEqual(_detect_initial_variant(NewStyleHints()), ThemeVariant.LIGHT)

    def test_present_colorScheme_dark_is_honoured(self):
        from PyQt6.QtCore import Qt

        from g7ctlc.palette import ThemeVariant
        from g7ctlc.theme_runtime import _detect_initial_variant

        class NewStyleHints:
            def colorScheme(self):
                return Qt.ColorScheme.Dark

        self.assertEqual(_detect_initial_variant(NewStyleHints()), ThemeVariant.DARK)


@unittest.skipIf(QApplication is None, "PyQt6 not installed")
class ThemeControllerOldQtTest(unittest.TestCase):
    """End-to-end: construct a real ThemeController against a style-hints
    stub shaped like PyQt6 < 6.5 (no colorScheme, no colorSchemeChanged).
    This is the exact crash reported from a real apt install (Mint 21,
    2026-12-24) -- ThemeController() used to call both unconditionally."""

    app = None

    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_construction_does_not_raise_without_colorScheme_api(self):
        from g7ctlc.palette import ThemeVariant
        from g7ctlc.theme_runtime import ThemeController

        class OldStyleHints:
            pass

        with mock.patch(
            "g7ctlc.theme_runtime.QGuiApplication.styleHints",
            return_value=OldStyleHints(),
        ):
            controller = ThemeController()
        self.assertEqual(controller.palette, controller.provider.current)
        self.assertEqual(controller.provider.variant, ThemeVariant.DARK)
