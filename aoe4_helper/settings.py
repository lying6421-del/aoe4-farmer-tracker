from __future__ import annotations

from PySide6.QtCore import QLocale, Qt
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QKeySequenceEdit,
    QLabel,
    QPushButton,
    QSlider,
    QSpinBox,
    QVBoxLayout,
)

from .hotkey import qt_sequence_to_keyboard
from .storage import DEFAULT_SETTINGS


class SettingsDialog(QDialog):
    def __init__(self, settings: dict, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("悬浮窗与快捷键设置")
        self.setMinimumWidth(520)
        self.settings_result = dict(settings)

        layout = QVBoxLayout(self)
        hotkey_group = QGroupBox("全局快捷键（游戏内生效）")
        hotkey_layout = QFormLayout(hotkey_group)
        self.hotkey_edit = QKeySequenceEdit(QKeySequence(settings.get("hotkey", "ctrl+f10")))
        self.hotkey_edit.setToolTip("只控制悬浮窗的显示与隐藏，不会影响主页面")
        hotkey_layout.addRow("显示 / 隐藏悬浮窗", self.hotkey_edit)
        self.main_window_edit = QKeySequenceEdit(QKeySequence(settings.get("main_window_shortcut", "ctrl+f9")))
        self.main_window_edit.setToolTip("只控制主页面（编辑器）的显示与隐藏，不会影响悬浮窗")
        hotkey_layout.addRow("显示 / 隐藏主页面", self.main_window_edit)
        self.advance_edit = QKeySequenceEdit(QKeySequence(settings.get("hotkey_advance", "ctrl+f11")))
        self.advance_edit.setToolTip("流程走完一个阶段后，省略展示悬浮窗中的第一个节点")
        hotkey_layout.addRow("省略首个节点", self.advance_edit)
        self.undo_edit = QKeySequenceEdit(QKeySequence(settings.get("hotkey_undo", "ctrl+f12")))
        self.undo_edit.setToolTip("撤销上一步省略展示操作")
        hotkey_layout.addRow("撤销省略", self.undo_edit)
        hint = QLabel(
            "建议使用 F5、F6 等单键或 Ctrl+F9~F12。快捷键在游戏窗口中同样生效；"
            "主页面与悬浮窗互不影响，可单独显隐。若游戏以管理员身份运行，本程序也需使用相同权限。"
        )
        hint.setWordWrap(True)
        hint.setObjectName("Muted")
        hotkey_layout.addRow("", hint)
        layout.addWidget(hotkey_group)

        overlay_group = QGroupBox("悬浮窗外观与位置")
        overlay_layout = QFormLayout(overlay_group)
        opacity_row = QHBoxLayout()
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(40, 100)
        self.opacity_slider.setValue(round(float(settings.get("overlay_opacity", 0.94)) * 100))
        self.opacity_value = QLabel(f"{self.opacity_slider.value()}%")
        self.opacity_slider.valueChanged.connect(lambda value: self.opacity_value.setText(f"{value}%"))
        opacity_row.addWidget(self.opacity_slider, 1)
        opacity_row.addWidget(self.opacity_value)
        overlay_layout.addRow("不透明度", opacity_row)

        self.scale_spin = QSpinBox()
        self.scale_spin.setLocale(QLocale("C"))
        self.scale_spin.setRange(75, 150)
        self.scale_spin.setSuffix(" %")
        self.scale_spin.setValue(round(float(settings.get("overlay_scale", 1.0)) * 100))
        overlay_layout.addRow("界面缩放", self.scale_spin)

        self.locked_check = QCheckBox("锁定位置，防止游戏中误拖动")
        self.locked_check.setChecked(bool(settings.get("overlay_locked", False)))
        overlay_layout.addRow("", self.locked_check)

        self.click_through_check = QCheckBox("鼠标穿透（启用后可通过快捷键或系统托盘控制）")
        self.click_through_check.setChecked(bool(settings.get("overlay_click_through", False)))
        overlay_layout.addRow("", self.click_through_check)
        layout.addWidget(overlay_group)

        reset_position = QPushButton("下次显示时回到屏幕顶部中央")
        reset_position.clicked.connect(self._reset_position)
        layout.addWidget(reset_position)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Save).setText("保存设置")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("取消")
        defaults = QPushButton("恢复默认")
        defaults.clicked.connect(self._defaults)
        buttons.addButton(defaults, QDialogButtonBox.ButtonRole.ResetRole)
        buttons.accepted.connect(self._accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _reset_position(self) -> None:
        self.settings_result["overlay_x"] = None
        self.settings_result["overlay_y"] = 24

    def _defaults(self) -> None:
        self.hotkey_edit.setKeySequence(DEFAULT_SETTINGS["hotkey"])
        self.main_window_edit.setKeySequence(DEFAULT_SETTINGS["main_window_shortcut"])
        self.advance_edit.setKeySequence(DEFAULT_SETTINGS["hotkey_advance"])
        self.undo_edit.setKeySequence(DEFAULT_SETTINGS["hotkey_undo"])
        self.opacity_slider.setValue(94)
        self.scale_spin.setValue(100)
        self.locked_check.setChecked(False)
        self.click_through_check.setChecked(False)
        self._reset_position()

    def _accept(self) -> None:
        sequence = qt_sequence_to_keyboard(self.hotkey_edit.keySequence().toString())
        if not sequence:
            sequence = DEFAULT_SETTINGS["hotkey"]
        advance_sequence = qt_sequence_to_keyboard(self.advance_edit.keySequence().toString())
        undo_sequence = qt_sequence_to_keyboard(self.undo_edit.keySequence().toString())
        main_window_sequence = qt_sequence_to_keyboard(self.main_window_edit.keySequence().toString())
        self.settings_result.update(
            {
                "hotkey": sequence,
                "hotkey_advance": advance_sequence,
                "hotkey_undo": undo_sequence,
                "main_window_shortcut": main_window_sequence,
                "overlay_opacity": self.opacity_slider.value() / 100,
                "overlay_scale": self.scale_spin.value() / 100,
                "overlay_locked": self.locked_check.isChecked(),
                "overlay_click_through": self.click_through_check.isChecked(),
            }
        )
        self.settings_result.pop("overlay_mode_shortcut", None)
        self.accept()
