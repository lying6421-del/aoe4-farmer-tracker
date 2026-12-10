from __future__ import annotations

from PySide6.QtCore import QPoint, QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QCursor, QGuiApplication, QMouseEvent, QPainter, QPainterPath, QPen, QPolygon
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from .models import (
    AGE_COLORS,
    AGE_KEYS,
    AGE_NAMES,
    BUILDING_KEYS,
    BUILDING_NAMES,
    ECO_UNIT_KEYS,
    ECO_UNIT_NAMES,
    UNIT_KEYS,
    UNIT_NAMES,
    BuildFlow,
    BuildNode,
    RESOURCE_KEYS,
    RESOURCE_NAMES,
    format_time,
)
from .resources import building_pixmap, eco_unit_pixmap, resource_pixmap, unit_pixmap
from .theme import OVERLAY_QSS

try:  # 拼音搜索（可选依赖：未安装时退化为纯文字匹配）
    from pypinyin import Style, lazy_pinyin

    def _pinyin_full(text: str) -> str:
        return "".join(lazy_pinyin(text)).lower()

    def _pinyin_initials(text: str) -> str:
        return "".join(lazy_pinyin(text, style=Style.FIRST_LETTER)).lower()

except ImportError:  # pragma: no cover

    def _pinyin_full(text: str) -> str:
        return ""

    def _pinyin_initials(text: str) -> str:
        return ""


class DragLabel(QLabel):
    dragged = Signal(QPoint)

    def __init__(self, text: str = "") -> None:
        super().__init__(text)
        self._last_position = QPoint()
        self.locked = False
        self.setCursor(Qt.CursorShape.OpenHandCursor)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton and not self.locked:
            self._last_position = event.globalPosition().toPoint()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if not self.locked and event.buttons() & Qt.MouseButton.LeftButton:
            current = event.globalPosition().toPoint()
            delta = current - self._last_position
            self._last_position = current
            self.dragged.emit(delta)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        super().mouseReleaseEvent(event)


class MarkedResourceIcon(QLabel):
    """悬浮窗资源图标：被标记为「新补农民去向」时加金色描边和角标。"""

    def __init__(self, key: str, size: QSize, marked: bool) -> None:
        super().__init__()
        self.marked = marked
        self.setPixmap(resource_pixmap(key, size.width(), size.height()))
        self.setFixedSize(size)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name = RESOURCE_NAMES[key]
        self.setToolTip(f"TC 新补农民默认去采{name}" if marked else name)

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        if not self.marked:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(QColor("#f2b74a"), 2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(self.rect().adjusted(1, 1, -1, -1), 4, 4)
        painter.setPen(QPen(QColor("#17232d"), 1))
        painter.setBrush(QColor("#f2b74a"))
        painter.drawEllipse(QPointF(self.width() - 4, 4), 3.6, 3.6)


class CompactNode(QFrame):
    CARD_WIDTH = 158
    BASE_HEIGHT = 150
    FLAG_HEIGHT = 14  # 顶部时代旗带高度（scale=1 时）
    ROW_HEIGHT = 28
    NOTE_ROW_HEIGHT = 18
    NOTE_CHARS_PER_LINE = 11
    NOTE_MAX_ROWS = 3
    COLUMNS = 3

    @staticmethod
    def rows_for(count: int) -> int:
        return (count + CompactNode.COLUMNS - 1) // CompactNode.COLUMNS if count > 0 else 0

    @staticmethod
    def note_rows_for(text: str) -> int:
        """按 142px 卡片宽度估算备注需要的行数（最多 3 行）。"""
        text = text.strip()
        if not text:
            return 0
        rows = 0
        for line in text.splitlines():
            rows += max(1, (len(line) + CompactNode.NOTE_CHARS_PER_LINE - 1) // CompactNode.NOTE_CHARS_PER_LINE)
        return min(CompactNode.NOTE_MAX_ROWS, rows)

    def __init__(
        self,
        node: BuildNode,
        index: int,
        scale: float,
        previous: BuildNode | None = None,
        building_rows: int = 0,
        unit_rows: int = 0,
        eco_rows: int = 0,
        note_rows: int = 0,
    ) -> None:
        super().__init__()
        self.setObjectName("CompactCard")
        self._age = node.age if node.age in AGE_KEYS else "dark"
        self._scale = scale
        building_entries = [
            (key, node.buildings.get(key, 0)) for key in BUILDING_KEYS if node.buildings.get(key, 0) > 0
        ]
        unit_entries = [(key, node.units.get(key, 0)) for key in UNIT_KEYS if node.units.get(key, 0) > 0]
        eco_entries = [(key, node.eco_units.get(key, 0)) for key in ECO_UNIT_KEYS if node.eco_units.get(key, 0) > 0]
        self._building_entries = building_entries
        self._unit_entries = unit_entries
        self._eco_entries = eco_entries
        reserved_buildings = max(building_rows, self.rows_for(len(building_entries)))
        reserved_units = max(unit_rows, self.rows_for(len(unit_entries)))
        reserved_eco = max(eco_rows, self.rows_for(len(eco_entries)))
        self._reserved_buildings = reserved_buildings
        self._reserved_units = reserved_units
        self._reserved_eco = reserved_eco
        height = self.BASE_HEIGHT + self.FLAG_HEIGHT
        height += (reserved_buildings + reserved_units + reserved_eco) * self.ROW_HEIGHT
        height += note_rows * self.NOTE_ROW_HEIGHT
        self.setFixedSize(round(self.CARD_WIDTH * scale), round(height * scale))

        tooltip_lines = [f"时代：{AGE_NAMES[self._age]}", node.note or node.title]
        if node.has_new_villager_marker:
            tooltip_lines.append(f"TC 新补农民 → {RESOURCE_NAMES[node.new_villager_resource]}")
        for entries, names, attribute, label in (
            (building_entries, BUILDING_NAMES, "buildings", "建筑"),
            (unit_entries, UNIT_NAMES, "units", "单位"),
            (eco_entries, ECO_UNIT_NAMES, "eco_units", "特色经济单位"),
        ):
            if not entries:
                continue
            parts: list[str] = []
            for key, value in entries:
                before = getattr(previous, attribute, {}).get(key, 0) if previous else 0
                text = f"{value}{names[key]}"
                if value - before > 0:
                    text += f"（本阶段补{value - before}）"
                parts.append(text)
            tooltip_lines.append(f"{label}：" + "、".join(parts))
        if previous is not None and node.villager_count > previous.villager_count:
            added = node.villager_count - previous.villager_count
            if node.has_new_villager_marker:
                tooltip_lines.append(f"本阶段新补 {added} 农 → {RESOURCE_NAMES[node.new_villager_resource]}")
            else:
                tooltip_lines.append(f"本阶段新补 {added} 农")
        self.setToolTip("\n".join(tooltip_lines))

        layout = QVBoxLayout(self)
        # 顶部为时代旗带预留空间，保证旗帜不遮挡下方数字和文字
        layout.setContentsMargins(9, 7 + round(self.FLAG_HEIGHT * scale), 9, 7)
        layout.setSpacing(2)

        time_label = QLabel(f"{format_time(node.time_seconds)}  ·  {node.villager_count}农")
        time_label.setObjectName("CompactTime")
        time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        time_label.setStyleSheet(f"font-size: {max(9, round(13 * scale))}px; font-weight: 700;")
        layout.addWidget(time_label)

        title = QLabel(f"{index:02d}  {node.title}")
        title.setObjectName("CompactTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"font-size: {max(9, round(13 * scale))}px; font-weight: 700;")
        layout.addWidget(title)

        code = QLabel(node.code)
        code.setObjectName("CompactCode")
        code.setAlignment(Qt.AlignmentFlag.AlignCenter)
        code.setStyleSheet(f"font-size: {max(15, round(24 * scale))}px; font-weight: 700;")
        layout.addWidget(code)

        resources = QGridLayout()
        resources.setContentsMargins(0, 2, 0, 0)
        resources.setHorizontalSpacing(4)
        resources.setVerticalSpacing(0)
        for column, key in enumerate(RESOURCE_KEYS):
            icon = MarkedResourceIcon(
                key,
                QSize(round(32 * scale), round(26 * scale)),
                node.new_villager_resource == key,
            )
            resources.addWidget(icon, 0, column, Qt.AlignmentFlag.AlignCenter)
            count = QLabel(str(getattr(node, key)))
            count.setObjectName("CompactCount")
            count.setAlignment(Qt.AlignmentFlag.AlignCenter)
            count.setStyleSheet(f"font-size: {max(11, round(14 * scale))}px; font-weight: 700;")
            resources.addWidget(count, 1, column)
        layout.addLayout(resources)

        for entries, names, pixmap_fn, rows in (
            (building_entries, BUILDING_NAMES, building_pixmap, reserved_buildings),
            (unit_entries, UNIT_NAMES, unit_pixmap, reserved_units),
            (eco_entries, ECO_UNIT_NAMES, eco_unit_pixmap, reserved_eco),
        ):
            if rows <= 0:
                continue
            if not entries:
                placeholder = QLabel("无")
                placeholder.setObjectName("CompactHint")
                placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
                placeholder.setFixedHeight(round(rows * self.ROW_HEIGHT * scale))
                placeholder.setStyleSheet(f"font-size: {max(9, round(13 * scale))}px;")
                layout.addWidget(placeholder)
                continue
            grid = QGridLayout()
            grid.setContentsMargins(0, 2, 0, 0)
            grid.setHorizontalSpacing(2)
            grid.setVerticalSpacing(0)
            for position, (key, count_value) in enumerate(entries):
                row, column = divmod(position, self.COLUMNS)
                cell = QWidget()
                cell_layout = QHBoxLayout(cell)
                cell_layout.setContentsMargins(0, 0, 0, 0)
                cell_layout.setSpacing(1)
                icon = QLabel()
                icon.setPixmap(pixmap_fn(key, round(22 * scale), round(22 * scale)))
                icon.setFixedSize(round(23 * scale), round(23 * scale))
                icon.setToolTip(names[key])
                cell_layout.addWidget(icon)
                count = QLabel(f"×{count_value}")
                count.setObjectName("CompactCount")
                count.setStyleSheet(f"font-size: {max(9, round(12 * scale))}px; font-weight: 700;")
                cell_layout.addWidget(count)
                cell_layout.addStretch(1)
                grid.addWidget(cell, row, column)
            layout.addLayout(grid)

        # 备注放在最下方（资源→建筑→单位→备注），没有备注的节点留空对齐，整批都没备注则不预留
        if note_rows > 0:
            note_text = node.note.strip()
            if note_text:
                note_label = QLabel(note_text)
                note_label.setObjectName("CompactNote")
                note_label.setWordWrap(True)
                note_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
                note_label.setFixedHeight(round(note_rows * self.NOTE_ROW_HEIGHT * scale))
                note_label.setStyleSheet(
                    f"font-size: {max(9, round(12 * scale))}px; font-weight: 700; color: #e6d5ae;"
                )
                note_label.setToolTip(note_text)
                layout.addWidget(note_label)
            else:
                spacer = QWidget()
                spacer.setFixedHeight(round(note_rows * self.NOTE_ROW_HEIGHT * scale))
                layout.addWidget(spacer)

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        # 时代旗带：从左上角延展到右上角，纯形状无文字，每个时代一种下摆造型
        scale = self._scale
        width = self.width()
        flag_h = round(self.FLAG_HEIGHT * scale)
        base = round(flag_h * 0.55)  # 旗带实体部分高度
        color = QColor(AGE_COLORS[self._age])
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        # 按卡片圆角裁剪，避免旗带盖过圆角边框
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(self.rect()), 8 * scale, 8 * scale)
        painter.setClipPath(clip)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(color)
        painter.drawRect(0, 0, width, base)
        if self._age == "dark":
            # 黑暗时代：锯齿尖牙（蛮荒篝火）
            step = max(6, round(11 * scale))
            x = 0
            while x < width:
                painter.drawPolygon(
                    QPolygon([QPoint(x, base), QPoint(x + step // 2, flag_h), QPoint(x + step, base)])
                )
                x += step
        elif self._age == "feudal":
            # 封建时代：麦浪弧（农耕田野）
            step = max(10, round(16 * scale))
            path = QPainterPath(QPointF(0, base))
            x = 0.0
            while x < width:
                path.quadTo(QPointF(x + step / 4, flag_h), QPointF(x + step / 2, base))
                path.quadTo(QPointF(x + 3 * step / 4, flag_h), QPointF(x + step, base))
                x += step
            painter.drawPath(path)
        elif self._age == "castle":
            # 城堡时代：城垛方齿（堡垒城墙）
            merlon_w = max(5, round(8 * scale))
            gap = max(4, round(7 * scale))
            x = round(3 * scale)
            while x + merlon_w <= width:
                painter.drawRect(x, base, merlon_w, flag_h - base)
                x += merlon_w + gap
        else:
            # 帝王时代：皇冠尖峰（长短交替，王权鼎盛）
            step = max(12, round(20 * scale))
            x = 0
            tall = True
            while x < width:
                depth = flag_h if tall else round(base + (flag_h - base) * 0.55)
                painter.drawPolygon(
                    QPolygon([QPoint(x, base), QPoint(x + step // 2, depth), QPoint(x + step, base)])
                )
                x += step
                tall = not tall


class FlowSwitchButton(QFrame):
    """当前流程 + 右侧下三角的切换按钮（整块可点击）。"""

    clicked = Signal()

    def __init__(self) -> None:
        super().__init__()
        self._name = ""
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 3, 32, 3)
        layout.setSpacing(4)
        self.label = QLabel("")
        self.label.setToolTip("")
        self.label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        layout.addWidget(self.label)
        self.setMinimumWidth(96)
        self.setMaximumWidth(240)

    def set_flow_name(self, name: str) -> None:
        self._name = name or ""
        self.label.setToolTip(self._name)
        self._elide()

    def _elide(self) -> None:
        metrics = self.label.fontMetrics()
        self.label.setText(
            metrics.elidedText(self._name, Qt.TextElideMode.ElideRight, max(12, self.label.width()))
        )

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._elide()

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        hover = self.underMouse()
        rect = self.rect().adjusted(0, 0, -1, -1)
        painter.setPen(QPen(QColor("#aa8d5b") if hover else QColor("#465a67"), 1))
        painter.setBrush(QColor("#3b4f5c") if hover else QColor("#2c3d48"))
        painter.drawRoundedRect(rect, 5, 5)
        # 右侧正三角形（尖朝下），金色醒目
        center_x = self.width() - 16
        center_y = self.height() / 2
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#f5d79a") if hover else QColor("#e8c27a"))
        painter.drawPolygon(
            QPolygon(
                [
                    QPoint(int(center_x - 6), int(center_y - 3)),
                    QPoint(int(center_x + 6), int(center_y - 3)),
                    QPoint(int(center_x), int(center_y + 4)),
                ]
            )
        )


class FlowPopup(QFrame):
    """流程选择弹出菜单：顶部搜索框 + 可滚动流程列表。"""

    flow_selected = Signal(str)

    def __init__(self) -> None:
        super().__init__(
            None,
            Qt.WindowType.Popup
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint,
        )
        self.setObjectName("FlowPopup")
        self.setStyleSheet(OVERLAY_QSS)
        self._flows: list[BuildFlow] = []
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(4)
        self.search = QLineEdit()
        self.search.setPlaceholderText("搜索流程（支持拼音）…")
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self._filter)
        self.search.returnPressed.connect(self._activate_first)
        layout.addWidget(self.search)
        self.list = QListWidget()
        self.list.setUniformItemSizes(True)
        self.list.setMaximumHeight(252)
        self.list.itemClicked.connect(self._item_chosen)
        self.list.itemActivated.connect(self._item_chosen)
        layout.addWidget(self.list)

    def show_at(self, flows: list[BuildFlow], current_id: str | None, anchor: QWidget) -> None:
        self._flows = list(flows)
        self.list.clear()
        for flow in self._flows:
            item = QListWidgetItem(flow.name)
            item.setData(Qt.ItemDataRole.UserRole, flow.id)
            plain = f"{flow.name} {flow.civilization}"
            # 搜索索引：原文 + 全拼 + 拼音首字母（如 兰开斯特 → lankaisite / lkst）
            hay = (
                f"{plain} {_pinyin_full(plain)} {_pinyin_initials(plain)}".lower()
            )
            item.setData(int(Qt.ItemDataRole.UserRole) + 1, hay)
            if current_id and flow.id == current_id:
                item.setSelected(True)
            self.list.addItem(item)
        self.search.clear()
        self._filter("")
        self.adjustSize()
        pos = anchor.mapToGlobal(QPoint(0, anchor.height() + 6))
        origin = anchor.mapToGlobal(QPoint(0, 0))
        screen = QGuiApplication.screenAt(origin)
        if screen is not None:
            avail = screen.availableGeometry()
            if pos.x() + self.width() > avail.right() + 1:
                pos.setX(avail.right() + 1 - self.width())
            if pos.y() + self.height() > avail.bottom() + 1:
                pos.setY(origin.y() - self.height() - 6)
        self.move(pos)
        self.show()
        self.search.setFocus()

    def _filter(self, text: str) -> None:
        needle = text.strip().lower()
        for row in range(self.list.count()):
            item = self.list.item(row)
            hay = str(item.data(int(Qt.ItemDataRole.UserRole) + 1) or "").lower()
            item.setHidden(bool(needle) and needle not in hay)

    def _activate_first(self) -> None:
        for row in range(self.list.count()):
            item = self.list.item(row)
            if not item.isHidden():
                self._item_chosen(item)
                return

    def _item_chosen(self, item: QListWidgetItem) -> None:
        flow_id = str(item.data(Qt.ItemDataRole.UserRole) or "")
        self.close()
        if flow_id:
            self.flow_selected.emit(flow_id)


class FlowOverlay(QWidget):
    edit_requested = Signal()
    hide_requested = Signal()
    flow_switch_requested = Signal(str)
    position_changed = Signal(int, int)

    def __init__(self, settings: dict) -> None:
        super().__init__()
        self.settings = dict(settings)
        self.flow: BuildFlow | None = None
        self.skip_count = 0
        self._flows: list[BuildFlow] = []
        self.setWindowTitle("AoE4 流程悬浮窗")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setStyleSheet(OVERLAY_QSS)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self.root = QFrame()
        self.root.setObjectName("OverlayRoot")
        outer.addWidget(self.root)
        root_layout = QVBoxLayout(self.root)
        root_layout.setContentsMargins(8, 6, 8, 7)
        root_layout.setSpacing(4)

        bar = QFrame()
        bar.setObjectName("OverlayBar")
        bar_layout = QHBoxLayout(bar)
        bar_layout.setContentsMargins(4, 0, 0, 0)
        bar_layout.setSpacing(6)
        self.title_label = DragLabel("AoE4 流程助手")
        self.title_label.setObjectName("OverlayTitle")
        self.title_label.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        self.title_label.dragged.connect(self._drag_window)
        bar_layout.addWidget(self.title_label)
        # 快捷键提示与操作按钮紧贴标题左侧排列，右侧留白（空白区域仍可拖动悬浮窗）
        self.hotkey_label = QLabel()
        self.hotkey_label.setObjectName("OverlayHint")
        bar_layout.addWidget(self.hotkey_label)
        edit_button = QPushButton("编辑")
        edit_button.setToolTip("返回流程编辑器")
        edit_button.clicked.connect(self.edit_requested.emit)
        bar_layout.addWidget(edit_button)
        hide_button = QPushButton("隐藏")
        hide_button.setToolTip("隐藏悬浮窗，可按全局快捷键重新显示")
        hide_button.clicked.connect(self.hide_requested.emit)
        bar_layout.addWidget(hide_button)
        # 流程切换按钮：点击弹出流程选择菜单（顶部搜索 + 可滚动列表）
        self.switch_button = FlowSwitchButton()
        self.switch_button.setToolTip("选择流程库中的其他流程")
        self.switch_button.clicked.connect(self._open_flow_popup)
        bar_layout.addWidget(self.switch_button)
        self.flow_popup: FlowPopup | None = None
        self.drag_spacer = DragLabel("")
        self.drag_spacer.setObjectName("OverlayDragArea")
        self.drag_spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.drag_spacer.setToolTip("拖动移动悬浮窗位置")
        self.drag_spacer.dragged.connect(self._drag_window)
        bar_layout.addWidget(self.drag_spacer, 1)
        root_layout.addWidget(bar)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        root_layout.addWidget(self.scroll, 1)
        self.content = QWidget()
        self.content_layout = QHBoxLayout(self.content)
        self.content_layout.setContentsMargins(4, 1, 4, 2)
        self.content_layout.setSpacing(0)
        self.content_layout.addStretch(1)
        self.scroll.setWidget(self.content)
        self.apply_settings(settings)

    def apply_settings(self, settings: dict) -> None:
        self.settings = dict(settings)
        self.setWindowOpacity(float(settings.get("overlay_opacity", 0.94)))
        self.title_label.locked = bool(settings.get("overlay_locked", False))
        self.drag_spacer.locked = bool(settings.get("overlay_locked", False))
        self.hotkey_label.setText(str(settings.get("hotkey", "ctrl+f10")).upper())
        self.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents,
            bool(settings.get("overlay_click_through", False)),
        )
        if self.flow:
            self.set_flow(self.flow, keep_position=True)

    # ---- 流程切换菜单 ----

    def set_flows(self, flows: list[BuildFlow], current_id: str | None = None) -> None:
        """刷新流程列表（编辑器在展示悬浮窗/流程库变化时调用）。"""
        self._flows = list(flows)
        self._sync_switcher(current_id or (self.flow.id if self.flow else None))

    def _sync_switcher(self, flow_id: str | None) -> None:
        """让切换按钮显示当前流程名。"""
        if not hasattr(self, "switch_button"):
            return
        name = self.flow.name if self.flow else ""
        if not name and flow_id:
            target = next((item for item in self._flows if item.id == flow_id), None)
            name = target.name if target else ""
        self.switch_button.set_flow_name(name)

    def _open_flow_popup(self) -> None:
        if not self._flows:
            return
        if self.flow_popup is None:
            self.flow_popup = FlowPopup()
            self.flow_popup.flow_selected.connect(self._popup_flow_selected)
        self.flow_popup.show_at(self._flows, self.flow.id if self.flow else None, self.switch_button)

    def _popup_flow_selected(self, flow_id: str) -> None:
        if not flow_id:
            return
        if self.flow and flow_id == self.flow.id:
            return
        self.flow_switch_requested.emit(flow_id)

    def hideEvent(self, event) -> None:
        if self.flow_popup is not None:
            self.flow_popup.close()
        super().hideEvent(event)

    def advance(self) -> None:
        """省略展示第一个节点（流程已走完该阶段时按快捷键调用）。"""
        if not self.flow or len(self.flow.nodes) <= 1:
            return
        if self.skip_count < len(self.flow.nodes) - 1:
            self.skip_count += 1
            self.set_flow(self.flow, keep_position=True)

    def undo_advance(self) -> None:
        """撤销上一步省略展示。"""
        if self.skip_count > 0:
            self.skip_count -= 1
            self.set_flow(self.flow, keep_position=True)

    def set_flow(self, flow: BuildFlow, keep_position: bool = False, reset_skip: bool = False) -> None:
        self.flow = flow
        self._sync_switcher(flow.id)
        if reset_skip:
            self.skip_count = 0
        self.skip_count = max(0, min(self.skip_count, max(0, len(flow.nodes) - 1)))
        title = f"{flow.name}  ·  {flow.civilization}"
        if self.skip_count:
            title += f"  ·  已省略前{self.skip_count}步"
        self.title_label.setText(title)
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        scale = float(self.settings.get("overlay_scale", 1.0))
        start = self.skip_count
        visible_nodes = flow.nodes[start:]
        building_rows = max(
            (CompactNode.rows_for(sum(1 for value in node.building_counts.values() if value > 0)) for node in visible_nodes),
            default=0,
        )
        unit_rows = max(
            (CompactNode.rows_for(sum(1 for value in node.unit_counts.values() if value > 0)) for node in visible_nodes),
            default=0,
        )
        eco_rows = max(
            (CompactNode.rows_for(sum(1 for value in node.eco_unit_counts.values() if value > 0)) for node in visible_nodes),
            default=0,
        )
        note_rows = max((CompactNode.note_rows_for(node.note) for node in visible_nodes), default=0)
        for index, node in enumerate(visible_nodes):
            if index:
                arrow = QLabel("→")
                arrow.setObjectName("OverlayArrow")
                arrow.setAlignment(Qt.AlignmentFlag.AlignCenter)
                arrow.setFixedWidth(round(25 * scale))
                arrow.setStyleSheet(f"font-size: {round(20 * scale)}px;")
                self.content_layout.addWidget(arrow)
            previous_index = start + index - 1
            previous = flow.nodes[previous_index] if previous_index >= 0 else None
            self.content_layout.addWidget(
                CompactNode(
                    node,
                    start + index + 1,
                    scale,
                    previous=previous,
                    building_rows=building_rows,
                    unit_rows=unit_rows,
                    eco_rows=eco_rows,
                    note_rows=note_rows,
                )
            )
        self.content_layout.addStretch(1)
        self._resize_for_content()
        if not keep_position:
            self._restore_position()

    def _resize_for_content(self) -> None:
        screen = QGuiApplication.screenAt(QCursor.pos()) or QGuiApplication.primaryScreen()
        available = screen.availableGeometry() if screen else None
        scale = float(self.settings.get("overlay_scale", 1.0))
        visible_nodes = self.flow.nodes[self.skip_count:] if self.flow else []
        count = max(1, len(visible_nodes))
        content_width = count * round(CompactNode.CARD_WIDTH * scale) + max(0, count - 1) * round(25 * scale) + 42
        maximum_width = round(available.width() * 0.94) if available else 1400
        width = min(max(round(520 * scale), content_width), maximum_width)
        building_rows = max(
            (
                CompactNode.rows_for(sum(1 for value in node.building_counts.values() if value > 0))
                for node in visible_nodes
            ),
            default=0,
        )
        unit_rows = max(
            (
                CompactNode.rows_for(sum(1 for value in node.unit_counts.values() if value > 0))
                for node in visible_nodes
            ),
            default=0,
        )
        eco_rows = max(
            (
                CompactNode.rows_for(sum(1 for value in node.eco_unit_counts.values() if value > 0))
                for node in visible_nodes
            ),
            default=0,
        )
        card_height = (
            CompactNode.BASE_HEIGHT
            + CompactNode.FLAG_HEIGHT
            + (building_rows + unit_rows + eco_rows) * CompactNode.ROW_HEIGHT
        )
        note_rows = max((CompactNode.note_rows_for(node.note) for node in visible_nodes), default=0)
        card_height += note_rows * CompactNode.NOTE_ROW_HEIGHT
        height = round((74 + card_height) * scale)
        self.resize(width, height)

    def _restore_position(self) -> None:
        screen = QGuiApplication.screenAt(QCursor.pos()) or QGuiApplication.primaryScreen()
        if not screen:
            return
        area = screen.availableGeometry()
        x = self.settings.get("overlay_x")
        y = int(self.settings.get("overlay_y", 24))
        if x is None:
            x = area.x() + (area.width() - self.width()) // 2
            y = area.y() + y
        else:
            x = int(x)
            if not (area.x() <= x <= area.right() - 80 and area.y() <= y <= area.bottom() - 40):
                x = area.x() + (area.width() - self.width()) // 2
                y = area.y() + 24
        self.move(x, y)

    def show_overlay(self) -> None:
        self._resize_for_content()
        self._restore_position()
        self.show()
        self.raise_()

    def _drag_window(self, delta: QPoint) -> None:
        if self.settings.get("overlay_locked", False):
            return
        target = self.pos() + delta
        screen = QGuiApplication.screenAt(QCursor.pos()) or QGuiApplication.primaryScreen()
        if screen:
            area = screen.availableGeometry()
            target.setX(max(area.x() - self.width() + 100, min(target.x(), area.right() - 100)))
            target.setY(max(area.y(), min(target.y(), area.bottom() - 40)))
        self.move(target)
        self.settings["overlay_x"] = target.x()
        self.settings["overlay_y"] = target.y()
        self.position_changed.emit(target.x(), target.y())
