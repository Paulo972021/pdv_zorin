from __future__ import annotations

import os

import pytest

pytest.importorskip("PySide6")
from PySide6.QtWidgets import QApplication

from app.ui.main_window import MainWindow


def test_main_window_instantiates_without_error() -> None:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

    app = QApplication.instance()
    if app is None:
        app = QApplication([])

    window = MainWindow()

    assert window is not None
    assert window.windowTitle() == "PDV Zorin"

    window.close()
