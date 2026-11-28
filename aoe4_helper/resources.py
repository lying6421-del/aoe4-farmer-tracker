from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPixmap


def asset_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS")) / "assets"
    return Path(__file__).resolve().parent.parent / "assets"


def asset_path(name: str) -> Path:
    return asset_root() / name


def resource_icon(name: str) -> QIcon:
    return QIcon(str(asset_path(f"resources/{name}.png")))


def resource_pixmap(name: str, width: int, height: int | None = None) -> QPixmap:
    pixmap = QPixmap(str(asset_path(f"resources/{name}.png")))
    if height is None:
        height = width
    return pixmap.scaled(
        width,
        height,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )


def app_icon() -> QIcon:
    path = asset_path("app.ico")
    if path.exists():
        return QIcon(str(path))
    return resource_icon("gold")


def building_pixmap(key: str, width: int, height: int | None = None) -> QPixmap:
    from .models import BUILDING_ICON_FILES

    return _scaled_pixmap(asset_path(f"buildings/{BUILDING_ICON_FILES[key]}"), width, height)


def unit_pixmap(key: str, width: int, height: int | None = None) -> QPixmap:
    from .models import UNIT_ICON_FILES

    return _scaled_pixmap(asset_path(f"units/{UNIT_ICON_FILES[key]}"), width, height)


def eco_unit_pixmap(key: str, width: int, height: int | None = None) -> QPixmap:
    from .models import ECO_UNIT_ICON_FILES

    return _scaled_pixmap(asset_path(f"eco_units/{ECO_UNIT_ICON_FILES[key]}"), width, height)


def _scaled_pixmap(path: Path, width: int, height: int | None = None) -> QPixmap:
    pixmap = QPixmap(str(path))
    if height is None:
        height = width
    return pixmap.scaled(
        width,
        height,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )
