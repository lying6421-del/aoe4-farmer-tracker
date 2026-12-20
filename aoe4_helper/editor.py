from __future__ import annotations

import copy
import json
import os
import sys
import time
import zipfile
from html import escape
from pathlib import Path

from PySide6.QtCore import QDate, QEvent, QPoint, QPointF, QLocale, QProcess, QRect, QSize, Qt, QTimer, Signal
from PySide6.QtGui import (
    QAction,
    QColor,
    QCloseEvent,
    QFont,
    QFontMetrics,
    QIcon,
    QPainter,
    QPen,
    QPolygon,
    QWindow,
)
from PySide6.QtWidgets import (
    QAbstractSpinBox,
    QAbstractItemView,
    QApplication,
    QCalendarWidget,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    QSplitter,
    QStyle,
    QSystemTrayIcon,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from .hotkey import GlobalHotkey
from .cheats import CHEAT_CATEGORIES
from .i18n import (
    configure as configure_language,
    current_language,
    set_language,
    difficulty_storage,
    strategy_storage,
    tr,
    tr_age,
    tr_building,
    tr_difficulty,
    tr_eco_unit,
    tr_resource,
    tr_strategy,
    tr_unit,
)
from .models import (
    AGE_COLORS,
    AGE_KEYS,
    ALL_CIVILIZATIONS,
    BASE_CIVILIZATIONS,
    BUILDING_KEYS,
    ECO_UNIT_KEYS,
    UNIT_KEYS,
    VARIANT_CIVILIZATIONS,
    eco_units_for_civ,
    BuildFlow,
    BuildNode,
    RESOURCE_KEYS,
    count_delta,
    format_time,
    new_id,
    parse_time,
)
from .overlay import FlowOverlay
from .resources import app_icon, building_pixmap, eco_unit_pixmap, resource_pixmap, unit_pixmap
from .settings import SettingsDialog
from .storage import FlowRepository
from .theme import APP_QSS

STRATEGIES = ["标准上本", "经济优先", "快攻压制", "稳健防守", "针对性调配", "自定义"]
DIFFICULTIES = ["入门", "进阶", "熟练", "高手"]


def force_latin_numerals(spin: QSpinBox) -> QSpinBox:
    spin.setLocale(QLocale("C"))
    return spin


class NoWheelSpinBox(QSpinBox):
    """禁用滚轮改值的数值框：滚轮事件忽略并交给父级（页面正常滚动），
    只保留上下按钮和手动输入两种改值方式，防止编辑时误触。"""

    def wheelEvent(self, event) -> None:  # noqa: N802
        event.ignore()


class ResourceMarker(QToolButton):
    """资源图标按钮：点击切换「TC 新补农民默认去采该资源」。"""

    def __init__(self, key: str) -> None:
        super().__init__()
        self.key = key
        self.setObjectName("ResourceMarker")
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setIcon(QIcon(resource_pixmap(key, 34, 26)))
        self.setIconSize(QSize(32, 24))
        self.setFixedSize(38, 28)
        self.toggled.connect(self._refresh_tooltip)
        self._refresh_tooltip()

    def _refresh_tooltip(self, *_args) -> None:
        name = tr_resource(self.key)
        if self.isChecked():
            self.setToolTip(tr("marker_tooltip_on", name=name))
        else:
            self.setToolTip(tr("marker_tooltip_off", name=name))

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        if not self.isChecked():
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(QColor("#2b2114"), 1))
        painter.setBrush(QColor("#f2b74a"))
        painter.drawEllipse(QPointF(self.width() - 8, 8), 5.5, 5.5)


class SectionToggle(QToolButton):
    """折叠开关：实心三角形，收起朝右、展开旋转 90° 朝下。"""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setCheckable(True)
        self.setFixedSize(18, 18)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setObjectName("SectionToggle")

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        width, height = self.width(), self.height()
        painter.translate(width / 2, height / 2)
        painter.rotate(90 if self.isChecked() else 0)
        painter.translate(-width / 2, -height / 2)
        side = 10
        triangle = QPolygon(
            [
                QPoint((width - side) // 2, (height - side) // 2),
                QPoint((width + side) // 2, height // 2),
                QPoint((width - side) // 2, (height + side) // 2),
            ]
        )
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#8a7757") if self.underMouse() else QColor("#6d5c40"))
        painter.drawPolygon(triangle)


class CollapsibleSection(QWidget):
    """可折叠分区：标题旁一个实心三角形，点击展开/收起内容。"""

    toggled = Signal(bool)

    def __init__(
        self,
        title: str,
        tooltip: str,
        content: QWidget,
        expanded: bool = False,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 2, 0, 0)
        layout.setSpacing(2)
        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        header.setSpacing(4)
        self.toggle = SectionToggle(self)
        self.toggle.setChecked(expanded)
        self.toggle.setToolTip(tr("section_toggle_tooltip"))
        header.addWidget(self.toggle)
        title_label = QLabel(title)
        title_label.setObjectName("NodeTotal")
        title_label.setToolTip(tooltip)
        title_label.setCursor(Qt.CursorShape.PointingHandCursor)
        header.addWidget(title_label)
        header.addStretch(1)
        self.badge = QLabel("")
        self.badge.setObjectName("Muted")
        header.addWidget(self.badge)
        layout.addLayout(header)
        self.content = content
        self.content.setVisible(expanded)
        layout.addWidget(self.content)
        # 点击标题文字也能折叠
        title_label.mousePressEvent = lambda _event: self.toggle.toggle()
        self.toggle.toggled.connect(self._on_toggled)

    def _on_toggled(self, checked: bool) -> None:
        self.content.setVisible(checked)
        self.toggled.emit(checked)

    def is_expanded(self) -> bool:
        return self.toggle.isChecked()

    def set_badge(self, text: str) -> None:
        self.badge.setText(text)


class AgeFlag(QWidget):
    """向右飘的旗帜标签：颜色随时代变化，叠在节点卡片最上层。"""

    def __init__(self, age: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.age = age if age in AGE_KEYS else "dark"
        self.setFixedSize(92, 22)
        # 旗帜只是展示标签，不拦截鼠标，避免挡住下方的标题输入框
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setToolTip(tr_age(self.age))

    def set_age(self, age: str) -> None:
        if age in AGE_KEYS and age != self.age:
            self.age = age
            self.setToolTip(tr_age(self.age))
            self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        color = QColor(AGE_COLORS[self.age])
        tip = 14
        width, height = self.width(), self.height()
        banner = QPolygon(
            [
                QPoint(0, 0),
                QPoint(width - tip, 0),
                QPoint(width, height // 2),
                QPoint(width - tip, height),
                QPoint(0, height),
            ]
        )
        painter.setPen(QPen(color.darker(130), 1))
        painter.setBrush(color)
        painter.drawPolygon(banner)
        painter.setPen(QColor("#ffffff"))
        font = QFont("Microsoft YaHei UI", 10)
        font.setBold(True)
        painter.setFont(font)
        painter.drawText(
            QRect(0, 0, width - tip + 4, height),
            Qt.AlignmentFlag.AlignCenter,
            tr_age(self.age),
        )


class NodeCard(QFrame):
    NOTE_MIN_HEIGHT = 38

    changed = Signal()
    remove_requested = Signal(str)
    duplicate_requested = Signal(str)
    move_requested = Signal(str, int)
    validation_failed = Signal(str)

    def __init__(self, flow: BuildFlow, node: BuildNode, index: int, count: int) -> None:
        super().__init__()
        self.flow = flow
        self.node = node
        node.villager_count = node.total  # 农民数是四项之和的派生值
        self.index = index
        self._loading = False
        self.setObjectName("NodeCard")
        self.setFixedWidth(264)
        # 高度随折叠状态自适应
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

        layout = QVBoxLayout(self)
        # 顶部预留时代旗帜标签的悬浮空间
        layout.setContentsMargins(10, 20, 10, 9)
        layout.setSpacing(6)

        header = QHBoxLayout()
        number = QLabel(tr("node_number", n=f"{index + 1:02d}"))
        number.setObjectName("NodeNumber")
        header.addWidget(number)
        self.title_edit = QLineEdit(node.title)
        self.title_edit.setObjectName("NodeTitle")
        self.title_edit.setPlaceholderText(tr("node_title_placeholder"))
        self.title_edit.setMaxLength(40)
        header.addWidget(self.title_edit, 1)
        layout.addLayout(header)

        timing = QGridLayout()
        timing.setHorizontalSpacing(6)
        timing.setVerticalSpacing(3)
        timing.addWidget(QLabel(tr("label_time")), 0, 0)
        self.time_edit = QLineEdit(format_time(node.time_seconds))
        self.time_edit.setFixedWidth(64)
        self.time_edit.setToolTip(tr("time_tooltip"))
        timing.addWidget(self.time_edit, 0, 1)
        villager_label = QLabel(tr("label_villagers"))
        villager_label.setToolTip(tr("villagers_tooltip"))
        timing.addWidget(villager_label, 0, 2)
        # 只读展示：四项资源之和，不可编辑（QSpinBox 只读在自定义样式下不渲染文本，改用只读输入框）
        self.villager_value = QLineEdit(tr("villager_value", n=node.total))
        self.villager_value.setObjectName("ReadonlyValue")
        self.villager_value.setReadOnly(True)
        self.villager_value.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.villager_value.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.villager_value.setFixedWidth(66)
        self.villager_value.setToolTip(tr("villager_value_tooltip"))
        timing.addWidget(self.villager_value, 0, 3)
        # 时代选择：决定右上角旗帜标签的颜色
        timing.addWidget(QLabel(tr("label_age")), 1, 0)
        self.age_combo = QComboBox()
        for key in AGE_KEYS:
            self.age_combo.addItem(tr_age(key), key)
        self.age_combo.setCurrentIndex(AGE_KEYS.index(node.age if node.age in AGE_KEYS else "dark"))
        self.age_combo.setToolTip(tr("age_combo_tooltip"))
        timing.addWidget(self.age_combo, 1, 1, 1, 3)
        layout.addLayout(timing)

        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("color: #e6e1d8;")
        layout.addWidget(line)

        resource_grid = QGridLayout()
        resource_grid.setHorizontalSpacing(7)
        resource_grid.setVerticalSpacing(2)
        self.resource_spins: dict[str, QSpinBox] = {}
        self.resource_markers: dict[str, ResourceMarker] = {}
        for row, key in enumerate(RESOURCE_KEYS):
            marker = ResourceMarker(key)
            marker.setChecked(node.new_villager_resource == key)
            marker.toggled.connect(lambda checked, resource=key: self._marker_toggled(resource, checked))
            self.resource_markers[key] = marker
            resource_grid.addWidget(marker, row, 0)
            name = QLabel(tr_resource(key))
            resource_grid.addWidget(name, row, 1)
            spin = force_latin_numerals(NoWheelSpinBox())
            spin.setRange(0, 99)
            spin.setSuffix(tr("suffix_vills"))
            spin.setValue(getattr(node, key))
            spin.setFixedWidth(88)
            spin.valueChanged.connect(lambda value, resource=key: self._resource_changed(resource, value))
            self.resource_spins[key] = spin
            resource_grid.addWidget(spin, row, 2)
        # v1.9：建造行（石头下方）——建造农民数，计入编码第五位，不计入农民总数
        # v1.10：图标升级为可点击金色标记（新产农民去建造）
        build_row = len(RESOURCE_KEYS)
        build_marker = ResourceMarker("build")
        build_marker.setChecked(node.new_villager_resource == "build")
        self.resource_markers["build"] = build_marker
        build_marker.toggled.connect(lambda checked: self._marker_toggled("build", checked))
        resource_grid.addWidget(build_marker, build_row, 0)
        build_name = QLabel(tr_resource("build"))
        resource_grid.addWidget(build_name, build_row, 1)
        self.build_spin = force_latin_numerals(NoWheelSpinBox())
        self.build_spin.setRange(0, 99)
        self.build_spin.setSuffix(tr("suffix_vills"))
        self.build_spin.setValue(node.build)
        self.build_spin.setFixedWidth(88)
        self.build_spin.valueChanged.connect(self._build_changed)
        resource_grid.addWidget(self.build_spin, build_row, 2)
        layout.addLayout(resource_grid)

        code_row = QHBoxLayout()
        code_label = QLabel(tr("label_code"))
        code_label.setObjectName("NodeTotal")
        code_row.addWidget(code_label)
        # 编码只读：由肉/木/金/石四项资源数+建造农民数自动汇总，不允许手动编辑
        self.code_edit = QLineEdit(node.code)
        self.code_edit.setObjectName("CodeEdit")
        self.code_edit.setReadOnly(True)
        self.code_edit.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.code_edit.setToolTip(tr("code_tooltip"))
        code_row.addWidget(self.code_edit, 1)
        layout.addLayout(code_row)

        self.building_spins, self.building_section = self._build_count_section(
            layout,
            tr("section_buildings"),
            tr("section_buildings_tooltip"),
            BUILDING_KEYS,
            tr_building,
            building_pixmap,
            node.buildings,
            tr("suffix_buildings"),
            self._building_changed,
        )
        self.unit_spins, self.unit_section = self._build_count_section(
            layout,
            tr("section_units"),
            tr("section_units_tooltip"),
            UNIT_KEYS,
            tr_unit,
            unit_pixmap,
            node.units,
            tr("suffix_count"),
            self._unit_changed,
        )
        self.eco_spins, self.eco_section = self._build_eco_section(layout)

        self.note_edit = QPlainTextEdit(node.note)
        self.note_edit.setObjectName("NodeNote")
        self.note_edit.setPlaceholderText(tr("note_placeholder"))
        # 高度自适应内容：文案有多长框就有多长；节点总高度超出页面时才出纵向滚动条
        self.note_edit.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.note_edit.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.note_edit.setFixedHeight(self.NOTE_MIN_HEIGHT)
        layout.addWidget(self.note_edit)

        footer = QHBoxLayout()
        footer.setSpacing(4)
        left_button = QPushButton("←")
        left_button.setObjectName("SmallButton")
        left_button.setToolTip(tr("tooltip_move_left"))
        left_button.setEnabled(index > 0)
        left_button.clicked.connect(lambda: self.move_requested.emit(self.node.id, -1))
        footer.addWidget(left_button)
        right_button = QPushButton("→")
        right_button.setObjectName("SmallButton")
        right_button.setToolTip(tr("tooltip_move_right"))
        right_button.setEnabled(index < count - 1)
        right_button.clicked.connect(lambda: self.move_requested.emit(self.node.id, 1))
        footer.addWidget(right_button)
        footer.addStretch(1)
        duplicate_button = QPushButton(tr("node_copy"))
        duplicate_button.setObjectName("SmallButton")
        duplicate_button.clicked.connect(lambda: self.duplicate_requested.emit(self.node.id))
        footer.addWidget(duplicate_button)
        delete_button = QPushButton(tr("node_delete"))
        delete_button.setObjectName("SmallButton")
        delete_button.clicked.connect(lambda: self.remove_requested.emit(self.node.id))
        footer.addWidget(delete_button)
        layout.addLayout(footer)

        self.title_edit.textChanged.connect(self._title_changed)
        self.note_edit.textChanged.connect(self._note_changed)
        self.time_edit.editingFinished.connect(self._time_changed)
        self.age_combo.currentIndexChanged.connect(self._age_changed)
        self._sync_note_height()

        # 时代旗帜标签：叠在节点卡片最上层（右上角，悬浮于边框之上）
        self.age_flag = AgeFlag(node.age, self)
        self.age_flag.move(self.width() - self.age_flag.width() - 6, 0)
        self.age_flag.raise_()

    def _build_count_grid(
        self,
        keys: tuple[str, ...],
        name_fn,
        pixmap_fn,
        values: dict[str, int],
        suffix: str,
        handler,
    ) -> tuple[QWidget, dict[str, QSpinBox]]:
        content = QWidget()
        grid = QGridLayout(content)
        grid.setContentsMargins(4, 0, 0, 0)
        grid.setHorizontalSpacing(4)
        grid.setVerticalSpacing(2)
        spins: dict[str, QSpinBox] = {}
        for position, key in enumerate(keys):
            row = position // 2
            column = (position % 2) * 2
            icon = QLabel()
            icon.setPixmap(pixmap_fn(key, 26, 26))
            icon.setFixedSize(28, 28)
            icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
            icon.setToolTip(name_fn(key))
            grid.addWidget(icon, row, column)
            spin = force_latin_numerals(NoWheelSpinBox())
            spin.setRange(0, 99)
            spin.setSuffix(f" {suffix}" if suffix else "")
            spin.setValue(values.get(key, 0))
            spin.setFixedWidth(82)
            spin.setToolTip(tr("count_tooltip", name=name_fn(key)))
            spin.valueChanged.connect(lambda value, item=key: handler(item, value))
            spins[key] = spin
            grid.addWidget(spin, row, column + 1)
        return content, spins

    def _build_count_section(
        self,
        layout: QVBoxLayout,
        label_text: str,
        label_tooltip: str,
        keys: tuple[str, ...],
        name_fn,
        pixmap_fn,
        values: dict[str, int],
        suffix: str,
        handler,
    ) -> tuple[dict[str, QSpinBox], CollapsibleSection]:
        content, spins = self._build_count_grid(keys, name_fn, pixmap_fn, values, suffix, handler)
        section = CollapsibleSection(
            label_text,
            label_tooltip,
            content,
            expanded=any(values.get(key, 0) > 0 for key in keys),
        )
        section.toggled.connect(lambda _checked: self._reflow())
        self._update_section_badge(section, values, keys)
        layout.addWidget(section)
        return spins, section

    def _build_eco_section(self, layout: QVBoxLayout) -> tuple[dict[str, QSpinBox], CollapsibleSection]:
        """特色经济单位：与流程文明绑定，只有对应文明才有内容，否则大栏目为空。"""
        keys = eco_units_for_civ(self.flow.civilization)
        spins: dict[str, QSpinBox] = {}
        if keys:
            content, spins = self._build_count_grid(
                keys,
                tr_eco_unit,
                eco_unit_pixmap,
                self.node.eco_units,
                tr("suffix_count"),
                self._eco_unit_changed,
            )
        else:
            content = QWidget()
            empty_layout = QVBoxLayout(content)
            empty_layout.setContentsMargins(22, 0, 0, 2)
            empty = QLabel(tr("eco_empty"))
            empty.setObjectName("Muted")
            empty_layout.addWidget(empty)
        section = CollapsibleSection(
            tr("section_eco"),
            tr("section_eco_tooltip"),
            content,
            expanded=any(self.node.eco_units.get(key, 0) > 0 for key in keys),
        )
        section.toggled.connect(lambda _checked: self._reflow())
        self._update_section_badge(section, self.node.eco_units, keys)
        layout.addWidget(section)
        return spins, section

    @staticmethod
    def _update_section_badge(section: CollapsibleSection, values: dict[str, int], keys) -> None:
        total = sum(int(values.get(key, 0)) for key in keys)
        section.set_badge(tr("badge_total", n=total) if total > 0 else "")

    def _reflow(self) -> None:
        self.adjustSize()
        self.updateGeometry()

    def _changed(self) -> None:
        if not self._loading:
            self.changed.emit()

    def _age_changed(self, combo_index: int) -> None:
        if self._loading:
            return
        age = self.age_combo.itemData(combo_index)
        if age not in AGE_KEYS:
            return
        self.node.age = age
        self.age_flag.set_age(age)
        self._changed()

    def _title_changed(self, text: str) -> None:
        self.node.title = text
        self._changed()

    def _note_changed(self) -> None:
        self.node.note = self.note_edit.toPlainText()
        # 等布局更新后再按视觉行数重算高度，避免拿到旧的换行信息
        QTimer.singleShot(0, self._sync_note_height)
        self._changed()

    def _sync_note_height(self) -> None:
        """备注框随内容增高；节点总高度超出可视页面时封顶并出纵向滚动条。"""
        # QPlainTextEdit 的 document().size() 返回行数而非像素，需按视觉行数 × 行距计算
        document = self.note_edit.document()
        metrics = QFontMetrics(self.note_edit.font())
        lines = 0
        block = document.firstBlock()
        while block.isValid():
            lines += max(1, block.layout().lineCount())
            block = block.next()
        margins = self.note_edit.contentsMargins()
        frame = self.note_edit.frameWidth() * 2
        needed = lines * metrics.lineSpacing() + margins.top() + margins.bottom() + frame + 4
        window = self.window()
        page_height = window.height() if isinstance(window, QWidget) and window is not self else 800
        # 节点在画布中的可用高度 ≈ 窗口高度 − 菜单/头部/边距占用 − 卡片其余内容高度
        card_others = max(0, self.height() - self.note_edit.height())
        available = max(self.NOTE_MIN_HEIGHT, page_height - 250 - card_others)
        height = max(self.NOTE_MIN_HEIGHT, min(round(needed), available))
        if height != self.note_edit.height():
            self.note_edit.setFixedHeight(height)
            self._reflow()

    def _resource_changed(self, resource: str, value: int) -> None:
        if self._loading:
            return
        setattr(self.node, resource, value)
        self._sync_from_resources()
        self._refresh_allocation()
        self._changed()

    def _sync_from_resources(self) -> None:
        """农民数=四项资源+建造之和，并据此按产农耗时换算时间。"""
        self.node.villager_count = self.node.total
        self.flow.sync_node(self.node, "villagers")
        self._refresh_timing()

    def _build_changed(self, value: int) -> None:
        if self._loading:
            return
        self.node.build = value
        self.code_edit.setText(self.node.code)
        # v1.12：建造与其他资源一样联动农民数与产农耗时
        self._sync_from_resources()
        self._changed()

    def _marker_toggled(self, resource: str, checked: bool) -> None:
        if self._loading:
            return
        if checked:
            self.node.new_villager_resource = resource
            self._loading = True
            for key, marker in self.resource_markers.items():
                if key != resource and marker.isChecked():
                    marker.setChecked(False)
            self._loading = False
        elif self.node.new_villager_resource == resource:
            self.node.new_villager_resource = ""
        self.resource_markers[resource]._refresh_tooltip()
        self._changed()

    def _building_changed(self, building: str, value: int) -> None:
        if self._loading:
            return
        if value > 0:
            self.node.buildings[building] = value
        else:
            self.node.buildings.pop(building, None)
        self._update_section_badge(self.building_section, self.node.buildings, BUILDING_KEYS)
        self._changed()

    def _unit_changed(self, unit: str, value: int) -> None:
        if self._loading:
            return
        if value > 0:
            self.node.units[unit] = value
        else:
            self.node.units.pop(unit, None)
        self._update_section_badge(self.unit_section, self.node.units, UNIT_KEYS)
        self._changed()

    def _eco_unit_changed(self, unit: str, value: int) -> None:
        if self._loading:
            return
        if value > 0:
            self.node.eco_units[unit] = value
        else:
            self.node.eco_units.pop(unit, None)
        self._update_section_badge(self.eco_section, self.node.eco_units, eco_units_for_civ(self.flow.civilization))
        self._changed()

    def _refresh_allocation(self) -> None:
        self._loading = True
        for key in RESOURCE_KEYS:
            self.resource_spins[key].setValue(getattr(self.node, key))
        self.build_spin.setValue(self.node.build)
        self.code_edit.setText(self.node.code)
        self._loading = False

    def _time_changed(self) -> None:
        if self._loading:
            return
        try:
            self.node.time_seconds = parse_time(self.time_edit.text())
        except ValueError:
            self.validation_failed.emit(tr("time_invalid"))
            self.time_edit.setText(format_time(self.node.time_seconds))
            return
        self._refresh_timing()
        self._changed()

    def _refresh_timing(self) -> None:
        self._loading = True
        self.time_edit.setText(format_time(self.node.time_seconds))
        self.villager_value.setText(tr("villager_value", n=self.node.total))
        self._loading = False


class FlowArrow(QWidget):
    def __init__(self, previous: BuildNode, current: BuildNode) -> None:
        super().__init__()
        self.previous = previous
        self.current = current
        self.setFixedSize(84, 250)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = QPen(QColor("#b9a47e"), 2)
        painter.setPen(pen)
        y = 170
        painter.drawLine(13, y, 71, y)
        painter.setBrush(QColor("#b08b51"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPolygon(QPolygon([QPoint(71, y - 5), QPoint(80, y), QPoint(71, y + 5)]))

        painter.setPen(QColor("#8a795c"))
        font = QFont("Microsoft YaHei UI", 9)
        painter.setFont(font)
        seconds = max(0, self.current.time_seconds - self.previous.time_seconds)
        villagers = self.current.villager_count - self.previous.villager_count
        painter.drawText(self.rect().adjusted(0, 115, 0, 0), Qt.AlignmentFlag.AlignHCenter, f"+{format_time(seconds)}")
        sign = "+" if villagers >= 0 else ""
        painter.drawText(
            self.rect().adjusted(0, 136, 0, 0),
            Qt.AlignmentFlag.AlignHCenter,
            tr("arrow_villager_delta", sign=sign, n=villagers),
        )
        extras: list[str] = []
        for key, change in count_delta(self.previous.buildings, self.current.buildings, BUILDING_KEYS).items():
            if change > 0:
                extras.append(tr("arrow_added", n=change, name=tr_building(key)))
        for key, change in count_delta(self.previous.units, self.current.units, UNIT_KEYS).items():
            if change > 0:
                extras.append(tr("arrow_added", n=change, name=tr_unit(key)))
        for key, change in count_delta(self.previous.eco_units, self.current.eco_units, ECO_UNIT_KEYS).items():
            if change > 0:
                extras.append(tr("arrow_added", n=change, name=tr_eco_unit(key)))
        for offset, text in enumerate(extras[:3]):
            painter.drawText(
                self.rect().adjusted(0, 196 + offset * 18, 0, 0),
                Qt.AlignmentFlag.AlignHCenter,
                text,
            )
        if len(extras) > 3:
            self.setToolTip(tr("arrow_extras_tooltip", items="\n".join(extras)))


class FlowCanvas(QScrollArea):
    node_changed = Signal()
    add_requested = Signal()
    remove_requested = Signal(str)
    duplicate_requested = Signal(str)
    move_requested = Signal(str, int)
    validation_failed = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setMinimumHeight(320)
        self.content = QWidget()
        self.layout = QHBoxLayout(self.content)
        self.layout.setContentsMargins(14, 12, 14, 10)
        self.layout.setSpacing(0)
        self.layout.addStretch(1)
        self.setWidget(self.content)
        self.arrows: list[FlowArrow] = []

    def set_flow(self, flow: BuildFlow) -> None:
        while self.layout.count():
            item = self.layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.arrows.clear()
        if not flow.nodes:
            empty = QPushButton(tr("canvas_empty"))
            empty.setMinimumSize(360, 110)
            empty.clicked.connect(self.add_requested.emit)
            self.layout.addWidget(empty, 0, Qt.AlignmentFlag.AlignCenter)
        for index, node in enumerate(flow.nodes):
            if index:
                arrow = FlowArrow(flow.nodes[index - 1], node)
                self.arrows.append(arrow)
                self.layout.addWidget(arrow, 0, Qt.AlignmentFlag.AlignTop)
            card = NodeCard(flow, node, index, len(flow.nodes))
            card.changed.connect(self._card_changed)
            card.remove_requested.connect(self.remove_requested.emit)
            card.duplicate_requested.connect(self.duplicate_requested.emit)
            card.move_requested.connect(self.move_requested.emit)
            card.validation_failed.connect(self.validation_failed.emit)
            self.layout.addWidget(card, 0, Qt.AlignmentFlag.AlignTop)
        self.layout.addStretch(1)

    def _card_changed(self) -> None:
        for arrow in self.arrows:
            arrow.update()
        self.node_changed.emit()

    def scroll_to_end(self) -> None:
        QTimer.singleShot(50, lambda: self.horizontalScrollBar().setValue(self.horizontalScrollBar().maximum()))


class CheatDialog(QDialog):
    """常用作弊码弹窗：按类别分组展示，每行右侧带一键复制按钮。"""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("cheat_dialog_title"))
        self.resize(560, 620)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(8)

        title = QLabel(tr("cheat_dialog_heading"))
        title.setObjectName("CheatDialogTitle")
        layout.addWidget(title)

        tip = QLabel(tr("cheat_usage_tip"))
        tip.setObjectName("CheatTip")
        tip.setWordWrap(True)
        layout.addWidget(tip)

        scroll = QScrollArea()
        scroll.setObjectName("CheatScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        content = QWidget()
        content.setObjectName("CheatContent")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(2, 4, 2, 4)
        content_layout.setSpacing(4)

        for category, entries in CHEAT_CATEGORIES:
            # 类别标签只在该类左上角展示一次
            header = QLabel(category)
            header.setObjectName("CheatCategory")
            content_layout.addSpacing(8)
            content_layout.addWidget(header)
            for entry in entries:
                content_layout.addWidget(self._build_row(entry))
        content_layout.addStretch(1)
        scroll.setWidget(content)
        layout.addWidget(scroll, 1)

        close_button = QPushButton(tr("cheat_close"))
        close_button.setObjectName("Primary")
        close_button.clicked.connect(self.accept)
        layout.addWidget(close_button, 0, Qt.AlignmentFlag.AlignRight)

    def _build_row(self, entry: dict[str, str]) -> QFrame:
        row = QFrame()
        row.setObjectName("CheatRow")
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(10, 6, 8, 6)
        row_layout.setSpacing(10)

        effect = QLabel(entry["effect"])
        effect.setWordWrap(True)
        row_layout.addWidget(effect, 1)

        code = QLabel(entry["code"])
        code.setObjectName("CheatCode")
        code.setToolTip(tr("cheat_modes_tooltip", modes=entry["modes"]))
        row_layout.addWidget(code)

        copy_button = QPushButton(tr("cheat_copy"))
        copy_button.setObjectName("CheatCopyButton")
        copy_button.setCursor(Qt.CursorShape.PointingHandCursor)
        copy_button.setToolTip(tr("cheat_copy_tooltip"))

        def copy_code(checked: bool = False, button: QPushButton = copy_button, text: str = entry["code"]) -> None:
            QApplication.clipboard().setText(text)
            button.setText(tr("cheat_copied"))
            QTimer.singleShot(1500, lambda: button.setText(tr("cheat_copy")))

        copy_button.clicked.connect(copy_code)
        row_layout.addWidget(copy_button)
        return row


class EditorWindow(QMainWindow):
    def __init__(self, repository: FlowRepository | None = None, enable_hotkey: bool = True) -> None:
        super().__init__()
        QLocale.setDefault(QLocale("C"))
        self.repository = repository or FlowRepository()
        self.settings = self.repository.load_settings()
        # 语言在窗口构建最早期确定：菜单/标签全部按当前语言创建（重启生效方案的加载侧）
        configure_language(self.settings)
        # 置顶流程 id 列表（按置顶时间倒序：最近置顶的在最前），随设置持久化
        if not isinstance(self.settings.get("pinned_flow_ids"), list):
            self.settings["pinned_flow_ids"] = []
        self.flows = self.repository.list_flows()
        self.current_flow: BuildFlow | None = None
        self.dirty = False
        self._loading = False
        self.overlay: FlowOverlay | None = None
        self._hotkeys_enabled = enable_hotkey
        # 自动保存：任何修改 0.8 秒后落盘
        self._autosave_timer = QTimer(self)
        self._autosave_timer.setSingleShot(True)
        self._autosave_timer.setInterval(800)
        self._autosave_timer.timeout.connect(self._autosave)
        self.hotkeys: dict[str, GlobalHotkey] = {
            "toggle": GlobalHotkey(),
            "main": GlobalHotkey(),
            "advance": GlobalHotkey(),
            "undo": GlobalHotkey(),
        }
        self.hotkeys["toggle"].triggered.connect(self.toggle_overlay)
        self.hotkeys["main"].triggered.connect(self.toggle_main_window)
        self.hotkeys["advance"].triggered.connect(self.advance_overlay)
        self.hotkeys["undo"].triggered.connect(self.undo_overlay_advance)
        for hotkey in self.hotkeys.values():
            hotkey.registration_failed.connect(self._hotkey_failed)
        self.tray: QSystemTrayIcon | None = None
        self._force_quit = False

        self.setWindowTitle(tr("editor_window_title"))
        self.setWindowIcon(app_icon())
        self.setMinimumSize(1100, 780)
        self.resize(1440, 930)
        self.setStyleSheet(APP_QSS)
        self._build_menus()
        self._build_ui()
        self._build_tray()
        application = QApplication.instance()
        if application:
            application.installEventFilter(self)

        if not self.flows:
            self.flows = [BuildFlow.byzantine_sample(), BuildFlow.zero_stone_sample()]
            for flow in self.flows:
                self.repository.save_flow(flow)
        initial_id = self.settings.get("last_flow_id")
        initial = next((flow for flow in self.flows if flow.id == initial_id), self.flows[0])
        self._load_flow(initial)
        self._register_global_hotkeys()

    def _register_global_hotkeys(self) -> None:
        mapping = {
            "toggle": str(self.settings.get("hotkey") or ""),
            "main": str(self.settings.get("main_window_shortcut") or ""),
            "advance": str(self.settings.get("hotkey_advance") or ""),
            "undo": str(self.settings.get("hotkey_undo") or ""),
        }
        for name, hotkey in self.hotkeys.items():
            sequence = mapping[name]
            if self._hotkeys_enabled and sequence:
                hotkey.register(sequence)
            else:
                hotkey.unregister()

    def _build_menus(self) -> None:
        file_menu = self.menuBar().addMenu(tr("menu_file"))
        new_action = QAction(tr("menu_new_flow"), self)
        new_action.setShortcut("Ctrl+N")
        new_action.triggered.connect(self.new_flow)
        file_menu.addAction(new_action)
        import_action = QAction(tr("menu_import"), self)
        import_action.triggered.connect(self.import_flow)
        file_menu.addAction(import_action)
        export_action = QAction(tr("menu_export"), self)
        export_action.triggered.connect(self.export_flow)
        file_menu.addAction(export_action)
        file_menu.addSeparator()
        batch_export_action = QAction(tr("menu_batch_export"), self)
        batch_export_action.triggered.connect(self.batch_export_flows)
        file_menu.addAction(batch_export_action)
        file_menu.addSeparator()
        quit_action = QAction(tr("menu_quit"), self)
        quit_action.triggered.connect(self._quit_app)
        file_menu.addAction(quit_action)

        mode_menu = self.menuBar().addMenu(tr("menu_window"))
        overlay_action = QAction(tr("action_toggle_overlay"), self)
        overlay_action.triggered.connect(self.toggle_overlay)
        mode_menu.addAction(overlay_action)
        main_window_action = QAction(tr("action_toggle_main"), self)
        main_window_action.triggered.connect(self.toggle_main_window)
        mode_menu.addAction(main_window_action)
        help_menu = self.menuBar().addMenu(tr("menu_help"))
        # v2.1：帮助菜单新增「设置」入口，打开设置页面（语言/关闭行为/快捷键/悬浮窗）
        help_settings_action = QAction(tr("menu_settings"), self)
        help_settings_action.triggered.connect(self.open_settings)
        help_menu.addAction(help_settings_action)
        help_menu.addSeparator()
        about_action = QAction(tr("action_about"), self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def _switch_language(self, lang: str) -> None:
        if lang == current_language():
            return
        # 弹窗文案按切换前的语言展示：重启前界面其余部分仍是旧语言，保持一致
        title = tr("menu_language")
        notice = tr("lang_switch_notice")
        restart_text = tr("lang_restart_now")
        later_text = tr("lang_restart_later")
        set_language(lang)
        self.settings["language"] = lang
        box = QMessageBox(self)
        box.setWindowTitle(title)
        box.setIcon(QMessageBox.Icon.Information)
        box.setText(notice)
        restart_button = box.addButton(restart_text, QMessageBox.ButtonRole.AcceptRole)
        box.addButton(later_text, QMessageBox.ButtonRole.RejectRole)
        box.exec()
        if box.clickedButton() is not restart_button:
            return
        if self.dirty:
            self.save_current(silent=True)
        self.repository.save_settings(self.settings)
        # 单文件打包重启的关键修复：清掉 PyInstaller 引导器的目录复用变量，
        # 否则新实例会复用本实例的临时目录，本实例退出清理目录时会把新实例
        # 正在使用的资源（图标等）删掉（PyInstaller 6：_PYI_APPLICATION_HOME_DIR）
        for var in ("_PYI_APPLICATION_HOME_DIR", "_PYI_PARENT_PROCESS_LEVEL", "_MEIPASS2"):
            os.environ.pop(var, None)
        # 语言切换重启必须强制退出旧进程：若 close_to_tray=True，普通 close() 只会隐藏到托盘，
        # 新进程启动后就会出现两个托盘图标。先隐藏托盘，再以强制退出方式关闭旧窗口。
        self._force_quit = True
        if self.tray is not None:
            self.tray.hide()
        if getattr(sys, "frozen", False):
            QProcess.startDetached(sys.executable, [])
        else:
            QProcess.startDetached(sys.executable, [sys.argv[0]])
        self.close()

    def _build_ui(self) -> None:
        central = QWidget()
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        self.setCentralWidget(central)

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(254)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(16, 18, 16, 14)
        side.setSpacing(10)
        title_row = QHBoxLayout()
        title_row.setSpacing(8)
        title = QLabel(tr("app_name"))
        title.setObjectName("AppTitle")
        title_row.addWidget(title)
        # 标题边上的「常用作弊码」小字入口：带下划线，点击弹出作弊码窗口
        cheat_link = QLabel(tr("cheat_link"))
        cheat_link.setObjectName("CheatLink")
        cheat_link.setCursor(Qt.CursorShape.PointingHandCursor)
        cheat_link.setToolTip(tr("cheat_link_tooltip"))
        link_font = cheat_link.font()
        link_font.setUnderline(True)
        cheat_link.setFont(link_font)
        cheat_link.mousePressEvent = lambda _event: CheatDialog(self).exec()
        title_row.addWidget(cheat_link)
        title_row.addStretch(1)
        side.addLayout(title_row)
        from . import __version__

        subtitle = QLabel(tr("app_subtitle", version=__version__))
        subtitle.setObjectName("AppSubtitle")
        subtitle.setWordWrap(True)
        side.addWidget(subtitle)
        side.addSpacing(8)

        new_button = QPushButton(tr("button_new_flow"))
        new_button.setObjectName("Primary")
        new_button.clicked.connect(self.new_flow)
        side.addWidget(new_button)
        file_row = QHBoxLayout()
        import_button = QPushButton(tr("button_import"))
        import_button.setObjectName("DarkButton")
        import_button.clicked.connect(self.import_flow)
        file_row.addWidget(import_button)
        export_button = QPushButton(tr("button_export"))
        export_button.setObjectName("DarkButton")
        export_button.clicked.connect(self.export_flow)
        file_row.addWidget(export_button)
        side.addLayout(file_row)

        search_label = QLabel(tr("library_title"))
        search_label.setObjectName("SectionDark")
        side.addWidget(search_label)
        self.search_edit = QLineEdit()
        self.search_edit.setObjectName("SearchBox")
        self.search_edit.setPlaceholderText(tr("search_placeholder"))
        self.search_edit.textChanged.connect(self._filter_flows)
        side.addWidget(self.search_edit)
        self.flow_list = QListWidget()
        self.flow_list.setObjectName("FlowList")
        self.flow_list.setSpacing(2)
        # 去掉底部左右拖动的横向滚动条，条目超宽时自动省略
        self.flow_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.flow_list.currentItemChanged.connect(self._flow_selected)
        # 右键流程条目弹出置顶/取消置顶菜单
        self.flow_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.flow_list.customContextMenuRequested.connect(self._show_flow_menu)
        side.addWidget(self.flow_list, 1)

        manage_row = QHBoxLayout()
        self.duplicate_flow_button = QPushButton(tr("button_duplicate_flow"))
        self.duplicate_flow_button.setObjectName("DarkButton")
        self.duplicate_flow_button.clicked.connect(self.duplicate_current_flow)
        manage_row.addWidget(self.duplicate_flow_button)
        self.delete_flow_button = QPushButton(tr("button_delete_flow"))
        self.delete_flow_button.setObjectName("DangerButton")
        self.delete_flow_button.clicked.connect(self.delete_current_flow)
        manage_row.addWidget(self.delete_flow_button)
        side.addLayout(manage_row)
        root.addWidget(sidebar)

        main = QWidget()
        main_layout = QVBoxLayout(main)
        main_layout.setContentsMargins(16, 14, 16, 10)
        main_layout.setSpacing(10)
        # 主区域整体可纵向滚动：窗口不够高时（非全屏），也能滚到流程图底部的横向拖动条
        main_scroll = QScrollArea()
        main_scroll.setObjectName("MainScroll")
        main_scroll.setWidgetResizable(True)
        main_scroll.setFrameShape(QFrame.Shape.NoFrame)
        main_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        main_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        main_scroll.setWidget(main)
        root.addWidget(main_scroll, 1)

        header = QFrame()
        header.setObjectName("HeaderCard")
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(16, 11, 14, 12)
        header_layout.setSpacing(7)
        name_row = QHBoxLayout()
        self.name_edit = QLineEdit()
        self.name_edit.setObjectName("FlowName")
        self.name_edit.setMaxLength(80)
        self.name_edit.setPlaceholderText(tr("flow_name_placeholder"))
        name_row.addWidget(self.name_edit, 1)
        self.dirty_label = QLabel()
        self.dirty_label.setObjectName("Dirty")
        name_row.addWidget(self.dirty_label)
        header_layout.addLayout(name_row)

        attributes = QHBoxLayout()
        attributes.setSpacing(8)
        attributes.addWidget(QLabel(tr("label_civ")))
        self.civ_combo = QComboBox()
        self.civ_combo.setEditable(False)
        self.civ_combo.setMinimumWidth(150)
        self.civ_combo.setToolTip(tr("civ_combo_tooltip"))
        self._fill_civ_combo()
        attributes.addWidget(self.civ_combo)
        attributes.addWidget(QLabel(tr("label_type")))
        self.strategy_combo = QComboBox()
        self.strategy_combo.setEditable(True)
        # 显示名随语言切换，userData 保持中文存储值（.aoe4flow 文件兼容）
        for value in STRATEGIES:
            self.strategy_combo.addItem(tr_strategy(value), value)
        self.strategy_combo.setMinimumWidth(120)
        attributes.addWidget(self.strategy_combo)
        attributes.addWidget(QLabel(tr("label_difficulty")))
        self.difficulty_combo = QComboBox()
        for value in DIFFICULTIES:
            self.difficulty_combo.addItem(tr_difficulty(value), value)
        attributes.addWidget(self.difficulty_combo)
        attributes.addWidget(QLabel(tr("label_version_date")))
        self.version_date_button = QPushButton(tr("version_pick"))
        self.version_date_button.setObjectName("DarkButton")
        self.version_date_button.setToolTip(tr("version_pick_tooltip"))
        self.version_date_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.version_date_button.clicked.connect(self._pick_version_date)
        attributes.addWidget(self.version_date_button)
        attributes.addStretch(1)
        header_layout.addLayout(attributes)
        # 流程说明：栏内只展示截断预览（超长以蓝色省略号收尾），点击弹窗查看/编辑全文
        self.description_label = QLabel()
        self.description_label.setObjectName("DescriptionView")
        self.description_label.setTextFormat(Qt.TextFormat.RichText)
        self.description_label.setCursor(Qt.CursorShape.PointingHandCursor)
        self.description_label.setToolTip(tr("description_tooltip"))
        self.description_label.mousePressEvent = lambda _event: self._open_description_dialog()
        header_layout.addWidget(self.description_label)
        main_layout.addWidget(header)

        properties = QFrame()
        properties.setObjectName("PropertyCard")
        prop_layout = QHBoxLayout(properties)
        prop_layout.setContentsMargins(14, 8, 14, 8)
        prop_layout.setSpacing(8)
        prop_layout.addWidget(QLabel(tr("label_starting_vills")))
        self.starting_spin = force_latin_numerals(NoWheelSpinBox())
        self.starting_spin.setRange(0, 99)
        self.starting_spin.setSuffix(tr("suffix_vills"))
        self.starting_spin.setMinimumWidth(86)
        prop_layout.addWidget(self.starting_spin)
        prop_layout.addWidget(QLabel(tr("label_tc_time")))
        self.tc_spin = force_latin_numerals(NoWheelSpinBox())
        self.tc_spin.setRange(1, 120)
        self.tc_spin.setSuffix(tr("suffix_seconds"))
        self.tc_spin.setMinimumWidth(86)
        prop_layout.addWidget(self.tc_spin)
        prop_layout.addSpacing(8)
        marker_hint = QLabel(tr("marker_hint"))
        marker_hint.setObjectName("Muted")
        marker_hint.setToolTip(tr("marker_hint_tooltip"))
        prop_layout.addWidget(marker_hint)
        prop_layout.addStretch(1)
        add_button = QPushButton(tr("button_add_node"))
        add_button.setObjectName("Primary")
        add_button.clicked.connect(self.add_node)
        prop_layout.addWidget(add_button)
        main_layout.addWidget(properties)

        canvas_card = QFrame()
        canvas_card.setObjectName("CanvasCard")
        canvas_layout = QVBoxLayout(canvas_card)
        canvas_layout.setContentsMargins(8, 7, 8, 5)
        canvas_layout.setSpacing(2)
        canvas_header = QHBoxLayout()
        canvas_header.setContentsMargins(8, 0, 8, 0)
        section = QLabel(tr("canvas_title"))
        section.setObjectName("SectionTitle")
        canvas_header.addWidget(section)
        hint = QLabel(tr("canvas_hint"))
        hint.setObjectName("Muted")
        canvas_header.addWidget(hint)
        canvas_header.addStretch(1)
        canvas_layout.addLayout(canvas_header)
        self.canvas = FlowCanvas()
        self.canvas.node_changed.connect(self.mark_dirty)
        self.canvas.add_requested.connect(self.add_node)
        self.canvas.remove_requested.connect(self.remove_node)
        self.canvas.duplicate_requested.connect(self.duplicate_node)
        self.canvas.move_requested.connect(self.move_node)
        self.canvas.validation_failed.connect(self._validation_warning)
        canvas_layout.addWidget(self.canvas, 1)
        main_layout.addWidget(canvas_card, 1)

        self.name_edit.textChanged.connect(self._name_changed)
        self.civ_combo.currentTextChanged.connect(self._civ_changed)
        self.strategy_combo.currentTextChanged.connect(self._strategy_changed)
        self.difficulty_combo.currentTextChanged.connect(self._difficulty_changed)
        self.starting_spin.valueChanged.connect(self._tc_parameters_changed)
        self.tc_spin.valueChanged.connect(self._tc_parameters_changed)
        self.statusBar().showMessage(tr("status_ready"))
        self._build_ui_connections = True

    def _build_tray(self) -> None:
        # 单例保护：语言切换或界面重建时不得重复创建托盘图标。
        if self.tray is not None or not QSystemTrayIcon.isSystemTrayAvailable():
            return
        self.tray = QSystemTrayIcon(app_icon(), self)
        self.tray.setToolTip(tr("app_name"))
        menu = QMenu()
        toggle_action = menu.addAction(tr("action_toggle_overlay"))
        toggle_action.triggered.connect(self.toggle_overlay)
        editor_action = menu.addAction(tr("action_toggle_main"))
        editor_action.triggered.connect(self.toggle_main_window)
        settings_action = menu.addAction(tr("action_tray_settings"))
        settings_action.triggered.connect(self.open_settings)
        menu.addSeparator()
        quit_action = menu.addAction(tr("menu_quit"))
        quit_action.triggered.connect(self._quit_app)
        self.tray.setContextMenu(menu)
        # v2.1：托盘单击/双击统一展示主页面（此前双击切换悬浮窗）
        self.tray.activated.connect(self._tray_activated)
        self.tray.show()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if hasattr(self, "description_label"):
            self._refresh_description_view()
        if hasattr(self, "canvas"):
            for card in self.canvas.findChildren(NodeCard):
                card._sync_note_height()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        QTimer.singleShot(0, self._refresh_ui_metrics)

    def _refresh_ui_metrics(self) -> None:
        """首帧布局完成后重算说明栏截断与备注框高度。"""
        self._refresh_description_view()
        for card in self.canvas.findChildren(NodeCard):
            card._sync_note_height()

    def eventFilter(self, watched, event) -> bool:
        # 应用级过滤器也会收到 QWindow（QWidgetWindow）事件，必须先确认对象是 QWidget，
        # 否则 isAncestorOf 会抛 TypeError 导致崩溃。整体再包一层防御，任何异常都不影响交互。
        try:
            if (
                event.type() == QEvent.Type.MouseButtonPress
                and isinstance(watched, QWidget)
                and not isinstance(watched, QWindow)
            ):
                focused = QApplication.focusWidget()
                if (
                    isinstance(focused, (QLineEdit, QPlainTextEdit, QAbstractSpinBox))
                    and isinstance(focused, QWidget)
                    and not isinstance(focused, QWindow)
                    and self.isAncestorOf(focused)
                    and not (
                        watched is focused
                        or focused.isAncestorOf(watched)
                        or (
                            isinstance(watched, (QAbstractSpinBox, QComboBox))
                            and watched.isAncestorOf(focused)
                        )
                    )
                ):
                    focused.clearFocus()
        except (TypeError, RuntimeError):
            pass
        return super().eventFilter(watched, event)

    def _refresh_sidebar(self, selected_id: str | None = None) -> None:
        selected_id = selected_id or (self.current_flow.id if self.current_flow else None)
        pinned_ids = [str(pid) for pid in self.settings.get("pinned_flow_ids", [])]
        # 展示顺序：置顶流程按置顶顺序在前（最近置顶的顶格），其余按原有顺序在后
        flow_map = {flow.id: flow for flow in self.flows}
        ordered = [flow_map[pid] for pid in pinned_ids if pid in flow_map]
        ordered.extend(flow for flow in self.flows if flow.id not in pinned_ids)
        self.flow_list.blockSignals(True)
        self.flow_list.clear()
        selected_item = None
        for flow in ordered:
            prefix = tr("pinned_prefix") if flow.id in pinned_ids else ""
            item = QListWidgetItem(
                f"{prefix}{flow.name}\n"
                + tr(
                    "flow_list_line",
                    civ=flow.civilization,
                    strategy=tr_strategy(flow.strategy),
                    n=len(flow.nodes),
                )
            )
            item.setData(Qt.ItemDataRole.UserRole, flow.id)
            item.setSizeHint(QSize(210, 60))
            self.flow_list.addItem(item)
            if flow.id == selected_id:
                selected_item = item
        if selected_item:
            self.flow_list.setCurrentItem(selected_item)
        elif self.flow_list.count():
            self.flow_list.setCurrentRow(0)
        self.flow_list.blockSignals(False)
        self._filter_flows()

    def _show_flow_menu(self, pos) -> None:
        item = self.flow_list.itemAt(pos)
        if item is None:
            return
        flow_id = item.data(Qt.ItemDataRole.UserRole)
        pinned_ids = [str(pid) for pid in self.settings.get("pinned_flow_ids", [])]
        menu = QMenu(self)
        if flow_id in pinned_ids:
            action = menu.addAction(tr("flow_unpin"))
            action.triggered.connect(lambda: self._unpin_flow(flow_id))
        else:
            action = menu.addAction(tr("flow_pin"))
            action.triggered.connect(lambda: self._pin_flow(flow_id))
        menu.exec(self.flow_list.viewport().mapToGlobal(pos))

    def _pin_flow(self, flow_id: str) -> None:
        """置顶：插入列表最前（把老的置顶顶下去），刷新侧边栏。"""
        pinned_ids = [str(pid) for pid in self.settings.get("pinned_flow_ids", [])]
        if flow_id in pinned_ids:
            pinned_ids.remove(flow_id)
        pinned_ids.insert(0, flow_id)
        self.settings["pinned_flow_ids"] = pinned_ids
        self.repository.save_settings(self.settings)
        self._refresh_sidebar(flow_id)

    def _unpin_flow(self, flow_id: str) -> None:
        """取消置顶：该流程下沉回普通排序。"""
        pinned_ids = [str(pid) for pid in self.settings.get("pinned_flow_ids", [])]
        if flow_id in pinned_ids:
            pinned_ids.remove(flow_id)
        self.settings["pinned_flow_ids"] = pinned_ids
        self.repository.save_settings(self.settings)
        self._refresh_sidebar(flow_id)

    def _filter_flows(self) -> None:
        keyword = self.search_edit.text().strip().lower()
        flow_map = {flow.id: flow for flow in self.flows}
        for index in range(self.flow_list.count()):
            item = self.flow_list.item(index)
            flow = flow_map.get(item.data(Qt.ItemDataRole.UserRole))
            haystack = f"{flow.name} {flow.civilization} {flow.strategy}".lower() if flow else ""
            item.setHidden(bool(keyword) and keyword not in haystack)

    def _fill_civ_combo(self, civ: str = "") -> None:
        """填充文明下拉：通用 → 基础文明 → 变体文明；旧流程中的自定义名追加保留。"""
        self.civ_combo.blockSignals(True)
        self.civ_combo.clear()
        self.civ_combo.addItem("通用")
        self.civ_combo.insertSeparator(self.civ_combo.count())
        for name in BASE_CIVILIZATIONS:
            self.civ_combo.addItem(name)
        self.civ_combo.insertSeparator(self.civ_combo.count())
        for name in VARIANT_CIVILIZATIONS:
            self.civ_combo.addItem(name)
        if civ and civ not in ("通用",) and self.civ_combo.findText(civ) < 0:
            self.civ_combo.insertSeparator(self.civ_combo.count())
            self.civ_combo.addItem(civ)
        self.civ_combo.setCurrentText(civ or "通用")
        self.civ_combo.blockSignals(False)

    def _load_flow(self, flow: BuildFlow) -> None:
        self._autosave_timer.stop()
        self._loading = True
        self.current_flow = flow
        self.name_edit.setText(flow.name)
        self._fill_civ_combo(flow.civilization)
        # 组合框按 userData（中文存储值）定位当前项；未知名按原值回填
        strategy_index = self.strategy_combo.findData(flow.strategy)
        if strategy_index >= 0:
            self.strategy_combo.setCurrentIndex(strategy_index)
        else:
            self.strategy_combo.setCurrentText(tr_strategy(flow.strategy))
        difficulty_index = self.difficulty_combo.findData(flow.difficulty)
        if difficulty_index >= 0:
            self.difficulty_combo.setCurrentIndex(difficulty_index)
        self.version_date_button.setText(flow.version_date or tr("version_pick"))
        self._refresh_description_view()
        self.starting_spin.setValue(flow.starting_villagers)
        self.tc_spin.setValue(flow.tc_seconds)
        self.canvas.set_flow(flow)
        self._refresh_sidebar(flow.id)
        self._loading = False
        self._set_dirty(False)
        self.settings["last_flow_id"] = flow.id
        self.repository.save_settings(self.settings)
        self.statusBar().showMessage(tr("status_current_file", path=self.repository.flow_path(flow)), 5000)

    def _flow_selected(self, current: QListWidgetItem | None, previous: QListWidgetItem | None) -> None:
        if self._loading or not current:
            return
        flow_id = current.data(Qt.ItemDataRole.UserRole)
        if self.current_flow and flow_id == self.current_flow.id:
            return
        if self.dirty:
            self.save_current()
        flow = next((item for item in self.flows if item.id == flow_id), None)
        if flow:
            self._load_flow(flow)

    def _set_dirty(self, dirty: bool) -> None:
        self.dirty = dirty
        self.dirty_label.setText(tr("label_unsaved") if dirty else "")
        if self.current_flow:
            self.setWindowTitle(f"{'*' if dirty else ''}{tr('app_name')} · {self.current_flow.name}")

    def mark_dirty(self) -> None:
        if not self._loading:
            self._set_dirty(True)
            self._autosave_timer.start()

    def _autosave(self) -> None:
        if not self.dirty or self._loading or not self.current_flow:
            return
        if not self.current_flow.name.strip():
            # 名称还在输入中时先不落盘，避免把输入框重置成“未命名流程”
            return
        self.save_current(silent=True)

    def _name_changed(self, text: str) -> None:
        if self.current_flow and not self._loading:
            self.current_flow.name = text
            self.mark_dirty()

    def _civ_changed(self, text: str) -> None:
        if self.current_flow and not self._loading:
            self.current_flow.civilization = text
            # 特色经济单位与文明绑定，重建卡片刷新可选单位
            self.canvas.set_flow(self.current_flow)
            self.mark_dirty()

    def _strategy_changed(self, text: str) -> None:
        if self.current_flow and not self._loading:
            # 显示名 → 中文存储值；用户自由输入的文本原样保存
            self.current_flow.strategy = strategy_storage(text)
            self.mark_dirty()

    def _difficulty_changed(self, text: str) -> None:
        if self.current_flow and not self._loading:
            self.current_flow.difficulty = difficulty_storage(text)
            self.mark_dirty()

    def _pick_version_date(self) -> None:
        """点击版本更新时间，弹出日历选择具体年月日。"""
        if not self.current_flow:
            return
        dialog = QDialog(self)
        dialog.setWindowTitle(tr("calendar_dialog_title"))
        layout = QVBoxLayout(dialog)
        calendar = QCalendarWidget()
        # 日历界面语言随应用语言：zh 中文月/日名称，en 英文（HeaderTextFormat 等自定义保留）
        if current_language() == "en":
            calendar.setLocale(QLocale(QLocale.Language.English))
        else:
            calendar.setLocale(QLocale(QLocale.Language.Chinese, QLocale.Country.China))
        calendar.setFont(QFont("Microsoft YaHei UI", 10))
        calendar.setFirstDayOfWeek(Qt.DayOfWeek.Monday)
        calendar.setVerticalHeaderFormat(QCalendarWidget.VerticalHeaderFormat.NoVerticalHeader)
        calendar.setGridVisible(False)
        if self.current_flow.version_date:
            parsed = QDate.fromString(self.current_flow.version_date, "yyyy-MM-dd")
            if parsed.isValid():
                calendar.setSelectedDate(parsed)
        layout.addWidget(calendar)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        self.current_flow.version_date = calendar.selectedDate().toString("yyyy-MM-dd")
        self.version_date_button.setText(self.current_flow.version_date)
        self.mark_dirty()

    def _description_changed(self, text: str) -> None:
        if self.current_flow and not self._loading:
            self.current_flow.description = text
            self._refresh_description_view()
            self.mark_dirty()

    def _refresh_description_view(self) -> None:
        """流程说明栏只展示截断预览，超出宽度以蓝色省略号收尾。"""
        text = self.current_flow.description.strip() if self.current_flow else ""
        label = self.description_label
        if not text:
            label.setText(f"<span style='color:#a09684;'>{tr('description_empty')}</span>")
            return
        metrics = QFontMetrics(label.font())
        available = label.width() - 24
        if available <= 0 or metrics.horizontalAdvance(text) <= available:
            label.setText(escape(text))
            return
        ellipsis = "…"
        clipped = text
        while clipped and metrics.horizontalAdvance(clipped + ellipsis) > available:
            clipped = clipped[:-1]
        label.setText(
            f"{escape(clipped)}<span style='color:#4a85c4; font-weight:700;'>{ellipsis}</span>"
        )

    def _open_description_dialog(self) -> None:
        """点击流程说明栏弹出完整备注信息，可编辑保存。"""
        if not self.current_flow:
            return
        dialog = QDialog(self)
        dialog.setWindowTitle(tr("description_dialog_title"))
        dialog.setMinimumSize(520, 280)
        dialog_layout = QVBoxLayout(dialog)
        editor = QPlainTextEdit(self.current_flow.description)
        editor.setObjectName("NodeNote")
        editor.setPlaceholderText(tr("description_editor_placeholder"))
        dialog_layout.addWidget(editor)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Save).setText(tr("button_save"))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("button_cancel"))

        def _save() -> None:
            self._description_changed(editor.toPlainText())
            dialog.accept()

        buttons.accepted.connect(_save)
        buttons.rejected.connect(dialog.reject)
        dialog_layout.addWidget(buttons)
        dialog.exec()

    def _tc_parameters_changed(self) -> None:
        if self.current_flow and not self._loading:
            self.current_flow.starting_villagers = self.starting_spin.value()
            self.current_flow.tc_seconds = self.tc_spin.value()
            for node in self.current_flow.nodes:
                node.villager_count = node.total
                self.current_flow.sync_node(node, "villagers")
            self.canvas.set_flow(self.current_flow)
            self.mark_dirty()

    def save_current(self, silent: bool = False) -> bool:
        if not self.current_flow:
            return False
        if not self.current_flow.name.strip():
            self.current_flow.name = tr("unnamed_flow")
            self.name_edit.setText(self.current_flow.name)
        try:
            path = self.repository.save_flow(self.current_flow)
            self._set_dirty(False)
            self._refresh_sidebar(self.current_flow.id)
            if silent:
                self.statusBar().showMessage(tr("status_autosaved", time=time.strftime("%H:%M:%S")), 3000)
            else:
                self.statusBar().showMessage(tr("status_saved", path=path), 5000)
            if self.overlay and self.overlay.flow and self.overlay.flow.id == self.current_flow.id:
                self.overlay.set_flow(self.current_flow, keep_position=True)
            return True
        except OSError as error:
            QMessageBox.critical(self, tr("msg_save_failed_title"), tr("msg_save_failed_text", error=error))
            return False

    def new_flow(self) -> None:
        if self.dirty and not self.save_current():
            return
        flow = BuildFlow.blank()
        self.repository.save_flow(flow)
        self.flows.insert(0, flow)
        self._load_flow(flow)
        self.name_edit.setFocus()
        self.name_edit.selectAll()

    def duplicate_current_flow(self) -> None:
        if not self.current_flow:
            return
        if self.dirty and not self.save_current():
            return
        duplicate = self.repository.duplicate_flow(self.current_flow)
        self.flows.insert(0, duplicate)
        self._load_flow(duplicate)

    def delete_current_flow(self) -> None:
        if not self.current_flow:
            return
        answer = QMessageBox.question(
            self,
            tr("msg_delete_flow_title"),
            tr("msg_delete_flow_text", name=self.current_flow.name),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        flow_id = self.current_flow.id
        self.repository.delete_flow(self.current_flow)
        self.flows = [flow for flow in self.flows if flow.id != flow_id]
        if not self.flows:
            flow = BuildFlow.blank()
            self.repository.save_flow(flow)
            self.flows.append(flow)
        self._load_flow(self.flows[0])

    def import_flow(self) -> None:
        sources, _ = QFileDialog.getOpenFileNames(
            self, tr("dlg_import_title"), "", tr("dlg_filter_flow_json")
        )
        if not sources:
            return
        if not self.save_current():
            return
        if len(sources) == 1:
            try:
                flow = self.repository.import_flow(Path(sources[0]))
            except (OSError, ValueError, TypeError) as error:
                QMessageBox.warning(self, tr("msg_import_failed_title"), tr("msg_import_failed_text", error=error))
                return
            self.flows.insert(0, flow)
            self._load_flow(flow)
            return
        # 多选：批量导入，按选择顺序放在列表顶部
        imported, errors = self._batch_import_paths([Path(item) for item in sources])
        if imported:
            self.flows[0:0] = imported
            self._load_flow(imported[0])
        if errors:
            QMessageBox.warning(
                self, tr("msg_batch_import_failed_title"), tr("msg_batch_import_failed_text", items="\n".join(errors))
            )
        elif imported:
            self.statusBar().showMessage(tr("status_batch_imported", n=len(imported)), 6000)

    def export_flow(self) -> None:
        if not self.current_flow:
            return
        if not self.save_current():
            return
        safe_name = "".join(char for char in self.current_flow.name if char not in '<>:"/\\|?*').strip()
        target, _ = QFileDialog.getSaveFileName(
            self,
            tr("dlg_export_title"),
            f"{safe_name or tr('default_flow_base')}.aoe4flow",
            tr("dlg_filter_flow"),
        )
        if not target:
            return
        try:
            self.repository.export_flow(self.current_flow, Path(target))
            self._refresh_sidebar(self.current_flow.id)
            self.statusBar().showMessage(tr("status_exported", target=target), 6000)
        except OSError as error:
            QMessageBox.warning(self, tr("msg_export_failed_title"), str(error))

    # ---- 批量导入 / 批量导出 ----

    def _batch_import_paths(self, sources: list[Path]) -> tuple[list[BuildFlow], list[str]]:
        """按顺序导入多个流程文件，返回（成功列表, 失败原因列表）。"""
        imported: list[BuildFlow] = []
        errors: list[str] = []
        for source in sources:
            try:
                imported.append(self.repository.import_flow(source))
            except (OSError, ValueError, TypeError) as error:
                errors.append(f"{source.name}：{error}")
        return imported, errors

    def batch_export_flows(self) -> None:
        if not self.flows:
            QMessageBox.information(self, tr("msg_batch_export_title"), tr("msg_batch_empty_text"))
            return
        if not self.save_current():
            return
        # 勾选要导出的流程
        dialog = QDialog(self)
        dialog.setWindowTitle(tr("dlg_batch_export_title"))
        dialog.resize(380, 460)
        layout = QVBoxLayout(dialog)
        layout.setSpacing(8)
        tip = QLabel(tr("batch_export_tip"))
        layout.addWidget(tip)
        listing = QListWidget()
        listing.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        for flow in self.flows:
            item = QListWidgetItem(tr("batch_export_item", name=flow.name, civ=flow.civilization))
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Unchecked)
            item.setData(Qt.ItemDataRole.UserRole, flow.id)
            listing.addItem(item)
        layout.addWidget(listing, 1)
        toggle_button = QPushButton(tr("batch_toggle_all"))
        toggle_button.clicked.connect(lambda: self._toggle_batch_list(listing))
        layout.addWidget(toggle_button)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText(tr("button_export"))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("button_cancel"))
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        selected_ids = {
            listing.item(row).data(Qt.ItemDataRole.UserRole)
            for row in range(listing.count())
            if listing.item(row).checkState() == Qt.CheckState.Checked
        }
        targets = [flow for flow in self.flows if flow.id in selected_ids]
        if not targets:
            QMessageBox.information(self, tr("msg_batch_export_title"), tr("msg_batch_none_text"))
            return
        target, _ = QFileDialog.getSaveFileName(
            self, tr("dlg_batch_export_title"), tr("default_zip_name"), tr("dlg_filter_zip")
        )
        if not target:
            return
        try:
            self._batch_export_zip(targets, Path(target))
            self.statusBar().showMessage(
                tr("status_batch_exported", n=len(targets), target=target), 6000
            )
        except OSError as error:
            QMessageBox.warning(self, tr("msg_batch_export_failed_title"), str(error))

    @staticmethod
    def _toggle_batch_list(listing: QListWidget) -> None:
        all_checked = all(
            listing.item(row).checkState() == Qt.CheckState.Checked
            for row in range(listing.count())
        )
        state = Qt.CheckState.Unchecked if all_checked else Qt.CheckState.Checked
        for row in range(listing.count()):
            listing.item(row).setCheckState(state)

    @staticmethod
    def _batch_export_zip(flows: list[BuildFlow], target: Path) -> None:
        """把多个流程打包成一个 ZIP（文件内为 .aoe4flow JSON）。"""
        used_names: set[str] = set()
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
            for flow in flows:
                safe_name = "".join(
                    char for char in flow.name if char not in '<>:"/\\|?*'
                ).strip() or tr("default_flow_base")
                file_name = f"{safe_name}.aoe4flow"
                index = 2
                while file_name in used_names:  # 同名流程自动编号
                    file_name = f"{safe_name} ({index}).aoe4flow"
                    index += 1
                used_names.add(file_name)
                archive.writestr(
                    file_name, json.dumps(flow.to_dict(), ensure_ascii=False, indent=2)
                )

    def add_node(self) -> None:
        if not self.current_flow:
            return
        if self.current_flow.nodes:
            previous = self.current_flow.nodes[-1]
            node = copy.deepcopy(previous)
            node.id = new_id()
            node.title = tr("next_node_title")
            node.note = ""
            resource = node.new_villager_resource if node.new_villager_resource in RESOURCE_KEYS else "food"
            setattr(node, resource, getattr(node, resource) + 1)
            node.villager_count = node.total
            self.current_flow.sync_node(node, "villagers")
        else:
            node = BuildNode()
        self.current_flow.nodes.append(node)
        self.canvas.set_flow(self.current_flow)
        self.canvas.scroll_to_end()
        self._refresh_sidebar(self.current_flow.id)
        self.mark_dirty()

    def remove_node(self, node_id: str) -> None:
        if not self.current_flow:
            return
        self.current_flow.nodes = [node for node in self.current_flow.nodes if node.id != node_id]
        self.canvas.set_flow(self.current_flow)
        self._refresh_sidebar(self.current_flow.id)
        self.mark_dirty()

    def duplicate_node(self, node_id: str) -> None:
        if not self.current_flow:
            return
        for index, node in enumerate(self.current_flow.nodes):
            if node.id == node_id:
                duplicate = copy.deepcopy(node)
                duplicate.id = new_id()
                duplicate.title = tr("copy_suffix", title=node.title)
                self.current_flow.nodes.insert(index + 1, duplicate)
                break
        self.canvas.set_flow(self.current_flow)
        self._refresh_sidebar(self.current_flow.id)
        self.mark_dirty()

    def move_node(self, node_id: str, direction: int) -> None:
        if not self.current_flow:
            return
        for index, node in enumerate(self.current_flow.nodes):
            if node.id == node_id:
                target = index + direction
                if 0 <= target < len(self.current_flow.nodes):
                    self.current_flow.nodes[index], self.current_flow.nodes[target] = (
                        self.current_flow.nodes[target], self.current_flow.nodes[index]
                    )
                break
        self.canvas.set_flow(self.current_flow)
        self.mark_dirty()

    def _validation_warning(self, message: str) -> None:
        self.statusBar().showMessage(message, 5000)

    def open_settings(self) -> None:
        # 打开设置窗口时暂停全局快捷键，避免在输入框里按键时触发显隐/省略，导致窗口突然消失。
        for hotkey in self.hotkeys.values():
            hotkey.unregister()
        accepted = False
        try:
            dialog = SettingsDialog(self.settings, self)
            accepted = bool(dialog.exec())
            if accepted:
                self.settings = dialog.settings_result
        finally:
            self._register_global_hotkeys()
        if not accepted:
            return
        self.repository.save_settings(self.settings)
        if self.overlay:
            self.overlay.apply_settings(self.settings)
        # v2.1：设置页切换了语言时，复用原「语言切换」的提示与重启流程
        new_language = str(self.settings.get("language", "zh"))
        if new_language != current_language():
            self._switch_language(new_language)
        main_shortcut = self.settings.get("main_window_shortcut") or tr("hotkey_not_set")
        self.statusBar().showMessage(
            tr(
                "status_settings_saved",
                overlay=str(self.settings["hotkey"]).upper(),
                main=str(main_shortcut).upper(),
                advance=str(self.settings.get("hotkey_advance", "")).upper() or tr("hotkey_not_set"),
                undo=str(self.settings.get("hotkey_undo", "")).upper() or tr("hotkey_not_set"),
            ),
            6000,
        )

    def _hotkey_failed(self, message: str) -> None:
        self.statusBar().showMessage(tr("status_hotkey_failed", message=message), 8000)

    def show_overlay(self) -> None:
        """只负责显示悬浮窗，不会隐藏主页面。"""
        if not self.current_flow:
            return
        if not self.current_flow.nodes:
            QMessageBox.information(self, tr("msg_no_nodes_title"), tr("msg_no_nodes_text"))
            return
        if not self.save_current():
            return
        if not self.overlay:
            self.overlay = FlowOverlay(self.settings)
            self.overlay.edit_requested.connect(self.show_editor)
            self.overlay.hide_requested.connect(self.hide_overlay)
            self.overlay.position_changed.connect(self._overlay_moved)
            self.overlay.flow_switch_requested.connect(self._overlay_switch_flow)
        self.overlay.apply_settings(self.settings)
        # 下拉流程列表保持与流程库同步
        self.overlay.set_flows(self.flows, self.current_flow.id)
        # 显隐切换不重置已省略的节点；只有切到别的流程（或首次展示）才从头开始
        shown_flow = self.overlay.flow if self.overlay else None
        same_flow = shown_flow is not None and shown_flow.id == self.current_flow.id
        self.overlay.set_flow(self.current_flow, reset_skip=not same_flow)
        self.overlay.show_overlay()
        self.repository.save_settings(self.settings)

    def _overlay_switch_flow(self, flow_id: str) -> None:
        """悬浮窗下拉切换流程：悬浮窗与编辑页同步切换，但不弹出主页面。"""
        flow = next((item for item in self.flows if item.id == flow_id), None)
        if flow is None:
            return
        editor_on_flow = self.current_flow is not None and self.current_flow.id == flow_id
        if not editor_on_flow:
            if not self.save_current():
                if self.overlay and self.overlay.flow:
                    self.overlay.set_flow(self.overlay.flow, keep_position=True)
                return
            self._load_flow(flow)
        if self.overlay and (self.overlay.flow is None or self.overlay.flow.id != flow_id):
            self.overlay.set_flow(flow, reset_skip=True)

    def toggle_overlay(self) -> None:
        """只切换悬浮窗显隐，主页面保持原状态。"""
        if self.overlay and self.overlay.isVisible():
            self.hide_overlay()
        else:
            self.show_overlay()

    def hide_overlay(self) -> None:
        if self.overlay:
            self.overlay.hide()
        self.repository.save_settings(self.settings)

    def toggle_main_window(self) -> None:
        """只切换主页面显隐，悬浮窗保持原状态。"""
        if self.isVisible() and not self.isMinimized():
            self.hide()
            return
        self.repository.save_settings(self.settings)
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def show_main_window(self) -> None:
        """v2.1：托盘点击恢复主页面（只显示，不切换）。"""
        self.repository.save_settings(self.settings)
        if self.isMinimized():
            self.showNormal()
        else:
            self.show()
        self.raise_()
        self.activateWindow()

    def _tray_activated(self, reason) -> None:
        """v2.1：托盘统一只有一个图标，单击/双击都展示主页面。"""
        if reason in (
            QSystemTrayIcon.ActivationReason.Trigger,
            QSystemTrayIcon.ActivationReason.DoubleClick,
        ):
            self.show_main_window()

    def _quit_app(self) -> None:
        """v2.1：菜单/托盘「退出」强制退出，绕过「最小化到托盘」。"""
        self._force_quit = True
        self.close()

    def advance_overlay(self) -> None:
        if self.overlay and self.overlay.isVisible():
            self.overlay.advance()

    def undo_overlay_advance(self) -> None:
        if self.overlay and self.overlay.isVisible():
            self.overlay.undo_advance()

    def show_editor(self) -> None:
        self.repository.save_settings(self.settings)
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _overlay_moved(self, x: int, y: int) -> None:
        self.settings["overlay_x"] = x
        self.settings["overlay_y"] = y

    def show_about(self) -> None:
        from . import __version__

        name = tr("app_name")
        QMessageBox.about(
            self,
            name,
            f"{name} {__version__}\n\n"
            + tr("about_line_1")
            + "\n"
            + tr("about_line_2")
            + "\n"
            + tr("about_line_3")
            + "\n"
            + tr("about_line_4")
            + "\n"
            + tr("about_line_5")
            + "\n"
            + tr(
                "about_line_6",
                overlay=self.settings["hotkey"].upper(),
                main=str(self.settings.get("main_window_shortcut", "")).upper() or tr("hotkey_not_set"),
                advance=str(self.settings.get("hotkey_advance", "")).upper() or tr("hotkey_not_set"),
                undo=str(self.settings.get("hotkey_undo", "")).upper() or tr("hotkey_not_set"),
            )
            + "\n\n"
            + tr("about_footer"),
        )

    def closeEvent(self, event: QCloseEvent) -> None:
        # v2.1：设置了「最小化到托盘」时，点主窗口 × 只隐藏主窗口（悬浮窗与托盘保持运行）；
        # 菜单/托盘的「退出」会置 _force_quit 绕过此分支直接退出。
        if not getattr(self, "_force_quit", False) and bool(self.settings.get("close_to_tray")):
            event.ignore()
            if self.dirty:
                self.save_current(silent=True)
            # 静默最小化到托盘：不弹托盘气泡、系统通知或任何 Python 提示。
            self.hide()
            return
        if self.dirty:
            answer = QMessageBox.warning(
                self,
                tr("msg_unsaved_title"),
                tr("msg_unsaved_text"),
                QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.Save,
            )
            if answer == QMessageBox.StandardButton.Cancel:
                event.ignore()
                return
            if answer == QMessageBox.StandardButton.Save and not self.save_current():
                event.ignore()
                return
        self.repository.save_settings(self.settings)
        for hotkey in self.hotkeys.values():
            hotkey.shutdown()
        if self.tray:
            self.tray.hide()
        if self.overlay:
            self.overlay.close()
        event.accept()
        QTimer.singleShot(0, self._quit_application)

    @staticmethod
    def _quit_application() -> None:
        from PySide6.QtWidgets import QApplication

        QApplication.quit()
