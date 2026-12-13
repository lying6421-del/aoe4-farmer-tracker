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
from .i18n import tr
from .storage import DEFAULT_SETTINGS


class SettingsDialog(QDialog):
    def __init__(self, settings: dict, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("action_settings"))
        self.setMinimumWidth(520)
        self.settings_result = dict(settings)

        layout = QVBoxLayout(self)
        hotkey_group = QGroupBox(tr("settings_group_hotkeys"))
        hotkey_layout = QFormLayout(hotkey_group)
        self.hotkey_edit = QKeySequenceEdit(QKeySequence(settings.get("hotkey", "ctrl+f10")))
        self.hotkey_edit.setToolTip(tr("hotkey_overlay_tooltip"))
        hotkey_layout.addRow(tr("action_toggle_overlay"), self.hotkey_edit)
        self.main_window_edit = QKeySequenceEdit(QKeySequence(settings.get("main_window_shortcut", "ctrl+f9")))
        self.main_window_edit.setToolTip(tr("hotkey_main_tooltip"))
        hotkey_layout.addRow(tr("action_toggle_main"), self.main_window_edit)
        self.advance_edit = QKeySequenceEdit(QKeySequence(settings.get("hotkey_advance", "ctrl+f11")))
        self.advance_edit.setToolTip(tr("hotkey_advance_tooltip"))
        hotkey_layout.addRow(tr("settings_row_advance"), self.advance_edit)
        self.undo_edit = QKeySequenceEdit(QKeySequence(settings.get("hotkey_undo", "ctrl+f12")))
        self.undo_edit.setToolTip(tr("hotkey_undo_tooltip"))
        hotkey_layout.addRow(tr("settings_row_undo"), self.undo_edit)
        hint = QLabel(tr("settings_hotkey_hint"))
        hint.setWordWrap(True)
        hint.setObjectName("Muted")
        hotkey_layout.addRow("", hint)
        layout.addWidget(hotkey_group)

        overlay_group = QGroupBox(tr("settings_group_overlay"))
        overlay_layout = QFormLayout(overlay_group)
        opacity_row = QHBoxLayout()
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(40, 100)
        self.opacity_slider.setValue(round(float(settings.get("overlay_opacity", 0.94)) * 100))
        self.opacity_value = QLabel(f"{self.opacity_slider.value()}%")
        self.opacity_slider.valueChanged.connect(lambda value: self.opacity_value.setText(f"{value}%"))
        opacity_row.addWidget(self.opacity_slider, 1)
        opacity_row.addWidget(self.opacity_value)
        overlay_layout.addRow(tr("settings_opacity"), opacity_row)

        self.scale_spin = QSpinBox()
        self.scale_spin.setLocale(QLocale("C"))
        self.scale_spin.setRange(75, 150)
        self.scale_spin.setSuffix(" %")
        self.scale_spin.setValue(round(float(settings.get("overlay_scale", 1.0)) * 100))
        overlay_layout.addRow(tr("settings_scale"), self.scale_spin)

        self.locked_check = QCheckBox(tr("settings_locked"))
        self.locked_check.setChecked(bool(settings.get("overlay_locked", False)))
        overlay_layout.addRow("", self.locked_check)

        self.click_through_check = QCheckBox(tr("settings_click_through"))
        self.click_through_check.setChecked(bool(settings.get("overlay_click_through", False)))
        overlay_layout.addRow("", self.click_through_check)
        layout.addWidget(overlay_group)

        reset_position = QPushButton(tr("settings_reset_position"))
        reset_position.clicked.connect(self._reset_position)
        layout.addWidget(reset_position)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Save).setText(tr("settings_save"))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("button_cancel"))
        defaults = QPushButton(tr("settings_defaults"))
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
