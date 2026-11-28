from __future__ import annotations

import keyboard
from PySide6.QtCore import QObject, Signal


def qt_sequence_to_keyboard(sequence: str) -> str:
    value = sequence.strip().lower().replace(" ", "")
    replacements = {
        "control": "ctrl",
        "return": "enter",
        "esc": "escape",
        "win": "windows",
        "meta": "windows",
    }
    for old, new in replacements.items():
        value = value.replace(old, new)
    return value


class GlobalHotkey(QObject):
    triggered = Signal()
    registration_failed = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.sequence = ""
        self._handle = None

    def register(self, sequence: str) -> bool:
        self.unregister()
        try:
            self._handle = keyboard.add_hotkey(sequence, self.triggered.emit, suppress=False)
            self.sequence = sequence
            return True
        except Exception as error:
            self.registration_failed.emit(str(error))
            return False

    def unregister(self) -> None:
        if self._handle is not None:
            try:
                keyboard.remove_hotkey(self._handle)
            except (KeyError, ValueError):
                pass
            self._handle = None
        self.sequence = ""

    def shutdown(self) -> None:
        self.unregister()
