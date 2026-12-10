from .resources import asset_path

APP_QSS = """
* {
    font-family: "Microsoft YaHei UI", "Microsoft YaHei", sans-serif;
    font-size: 13px;
    color: #29343f;
}
QMainWindow, QDialog { background: #f4f2ed; }
QMenuBar { background: #ffffff; border-bottom: 1px solid #e4e0d8; padding: 3px; }
QMenuBar::item { padding: 6px 12px; border-radius: 5px; }
QMenuBar::item:selected { background: #eee9df; }
QMenu { background: #ffffff; border: 1px solid #ded9d0; padding: 5px; }
QMenu::item { padding: 7px 26px 7px 12px; border-radius: 4px; }
QMenu::item:selected { background: #eee9df; }
QFrame#Sidebar { background: #202c37; border: none; }
QLabel#AppTitle { color: #f1e3c5; font-size: 22px; font-weight: 700; }
QLabel#AppSubtitle { color: #a8b5bf; font-size: 12px; }
QLabel#SectionDark { color: #c4cfda; font-size: 12px; font-weight: 600; }
QLineEdit#SearchBox {
    background: #2b3946; color: #edf2f6; border: 1px solid #3c4b58;
    border-radius: 8px; padding: 8px 10px; selection-background-color: #8e744c;
}
QLineEdit#SearchBox::placeholder { color: #82919e; }
QListWidget#FlowList { background: transparent; border: none; outline: none; }
QListWidget#FlowList::item {
    color: #dce4ea; background: #273641; border: 1px solid #334550;
    border-radius: 8px; padding: 9px 10px; margin: 3px 2px;
}
QListWidget#FlowList::item:hover { background: #30424f; }
QListWidget#FlowList::item:selected {
    color: #fff4dd; background: #3a4244; border: 1px solid #a98a57;
}
QPushButton {
    background: #ffffff; border: 1px solid #d9d5cc; border-radius: 7px;
    padding: 7px 12px; min-height: 20px;
}
QPushButton:hover { background: #f7f4ee; border-color: #bba77f; }
QPushButton:pressed { background: #ece6da; }
QPushButton:disabled { color: #a9adb1; background: #eeeeeb; border-color: #e2e2de; }
QPushButton#Primary, QPushButton#GoldButton {
    background: #b08b51; color: #ffffff; border: 1px solid #b08b51; font-weight: 600;
}
QPushButton#Primary:hover, QPushButton#GoldButton:hover { background: #9e793f; border-color: #9e793f; }
QPushButton#DarkButton { background: #334652; color: #eef3f6; border-color: #465c69; }
QPushButton#DarkButton:hover { background: #405866; }
QPushButton#DangerButton { color: #d5938d; background: transparent; border-color: #46535c; }
QPushButton#DangerButton:hover { color: #ffd4ce; background: #493b3d; border-color: #815955; }
QPushButton#SmallButton { padding: 4px 8px; min-height: 16px; font-size: 12px; }
QFrame#HeaderCard, QFrame#PropertyCard, QFrame#CanvasCard {
    background: #ffffff; border: 1px solid #e2ded6; border-radius: 11px;
}
QLineEdit, QComboBox, QSpinBox, QPlainTextEdit, QKeySequenceEdit {
    background: #fbfaf8; border: 1px solid #dcd8cf; border-radius: 6px;
    padding: 5px 7px; selection-background-color: #c6ad7c;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QPlainTextEdit:focus, QKeySequenceEdit:focus {
    border: 1px solid #ad8950; background: #ffffff;
}
QToolButton#SectionToggle {
    background: transparent; border: none; padding: 0;
}
QLineEdit#ReadonlyValue {
    background: #f3f0e9; border: 1px solid #e3ded3; color: #6d5c40;
    font-weight: 600; padding: 3px 6px; font-size: 13px;
}
QLineEdit#FlowName { background: transparent; border: none; font-size: 23px; font-weight: 700; padding: 4px 0; }
QLineEdit#FlowName:focus { background: #faf7f0; border: 1px solid #d8c8a7; }
QComboBox { padding-right: 24px; min-height: 20px; }
QComboBox::drop-down { border: none; width: 22px; }
QComboBox::down-arrow { image: url({COMBO_ARROW}); width: 18px; height: 12px; }
QComboBox QAbstractItemView { background: white; border: 1px solid #d8d3c9; selection-background-color: #eee6d7; }
QSpinBox { min-height: 20px; padding: 3px 5px; font-family: "Segoe UI", "Microsoft YaHei UI"; font-size: 13px; }
QToolButton#ResourceMarker {
    background: transparent; border: 1px solid transparent; border-radius: 7px; padding: 1px;
}
QToolButton#ResourceMarker:hover { background: #f4eddf; border-color: #d9c8a5; }
QToolButton#ResourceMarker:checked { background: #37301f; border: 2px solid #f2b74a; }
QLabel#Muted { color: #7b858e; font-size: 12px; }
QLabel#Dirty { color: #a56f27; font-size: 12px; }
QLabel#DescriptionView {
    background: #fbfaf8; border: 1px solid #dcd8cf; border-radius: 6px;
    padding: 6px 9px; color: #5b4f3d;
}
QLabel#DescriptionView:hover { border: 1px solid #ad8950; background: #ffffff; }
QLabel#SectionTitle { font-size: 16px; font-weight: 700; }
QScrollArea { border: none; background: transparent; }
QScrollArea > QWidget > QWidget { background: transparent; }
QScrollBar:horizontal {
    height: 13px; background: #e4dfd3; margin: 2px 6px; border-radius: 6px;
}
QScrollBar::handle:horizontal { background: #a8977a; min-width: 40px; border-radius: 5px; }
QScrollBar::handle:horizontal:hover { background: #8a7757; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
QScrollBar:vertical {
    width: 13px; background: #e4dfd3; margin: 6px 2px; border-radius: 6px;
}
QScrollBar::handle:vertical { background: #a8977a; min-height: 40px; border-radius: 5px; }
QScrollBar::handle:vertical:hover { background: #8a7757; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QStatusBar { background: #eae7e0; border-top: 1px solid #ddd8ce; color: #6e777e; }
QToolTip { background: #26333e; color: #ffffff; border: 1px solid #26333e; padding: 5px; }
QFrame#NodeCard { background: #ffffff; border: 1px solid #ded9cf; border-radius: 10px; }
QLabel#NodeNumber { color: #9a773f; font-size: 12px; font-weight: 700; }
QLabel#NodeCode { color: #2f3d48; font-family: "Cascadia Mono", "Consolas", monospace; font-size: 20px; font-weight: 700; }
QLabel#NodeTotal { color: #8a6b3d; font-size: 12px; font-weight: 600; }
QLineEdit#NodeTitle { background: transparent; border: none; font-weight: 600; padding: 3px; }
QLineEdit#NodeTitle:focus { background: #f8f4ec; border: 1px solid #d7c6a3; }
QLineEdit#CodeEdit { font-family: "Cascadia Mono", "Consolas", monospace; font-weight: 600; color: #72572f; }
QLineEdit#CodeEdit:read-only { background: #f3f0e9; border: 1px solid #e3ded3; }
QPlainTextEdit#NodeNote { font-size: 12px; padding: 5px; }
QCheckBox { spacing: 7px; }
QSlider::groove:horizontal { height: 5px; background: #ddd8cf; border-radius: 2px; }
QSlider::handle:horizontal { width: 16px; margin: -6px 0; border-radius: 8px; background: #ad8950; }
QGroupBox { border: 1px solid #ded9cf; border-radius: 8px; margin-top: 12px; padding-top: 12px; font-weight: 600; }
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }
QLabel#CheatLink { color: #c9a86a; font-size: 11px; }
QLabel#CheatLink:hover { color: #edc879; }
QLabel#CheatDialogTitle { font-size: 17px; font-weight: 700; color: #6d4f24; }
QLabel#CheatTip {
    background: #fbf5e6; border: 1px solid #ead9b0; border-radius: 7px;
    padding: 7px 9px; color: #8a6b3d; font-size: 12px;
}
QLabel#CheatCategory { color: #9a773f; font-size: 13px; font-weight: 700; padding: 1px 0 1px 2px; }
QFrame#CheatRow { background: #ffffff; border: 1px solid #e2ded6; border-radius: 8px; }
QFrame#CheatRow:hover { border: 1px solid #c6ad7c; }
QLabel#CheatCode {
    font-family: "Cascadia Mono", "Consolas", monospace; font-weight: 600; color: #72572f;
    background: #f3eddd; border: 1px solid #ddcfa6; border-radius: 6px; padding: 3px 8px;
}
QPushButton#CheatCopyButton {
    background: #334652; color: #eef3f6; border: 1px solid #465c69;
    border-radius: 6px; padding: 4px 10px; min-height: 18px; font-size: 12px;
}
QPushButton#CheatCopyButton:hover { background: #405866; border-color: #aa8d5b; }
QCalendarWidget QWidget#qt_calendar_navigationbar { background: #f0e9da; border: 1px solid #ddd2b8; border-radius: 6px; }
QCalendarWidget QToolButton#qt_calendar_prevbtn, QCalendarWidget QToolButton#qt_calendar_nextbtn,
QCalendarWidget QToolButton#qt_calendar_monthbtn, QCalendarWidget QToolButton#qt_calendar_yearbtn {
    background: transparent; color: #5b4f3d; border: none; border-radius: 4px;
    padding: 3px 7px; font-weight: 600;
}
QCalendarWidget QToolButton#qt_calendar_prevbtn:hover, QCalendarWidget QToolButton#qt_calendar_nextbtn:hover,
QCalendarWidget QToolButton#qt_calendar_monthbtn:hover, QCalendarWidget QToolButton#qt_calendar_yearbtn:hover {
    background: #e4d9c0;
}
QCalendarWidget QSpinBox#qt_calendar_yearedit {
    background: #ffffff; border: 1px solid #d8c8a7; border-radius: 4px; padding: 2px 4px;
    selection-background-color: #c6ad7c;
}
QCalendarWidget QAbstractItemView {
    background: #ffffff; alternate-background-color: #faf7ef;
    selection-background-color: #b08b51; selection-color: #ffffff;
    outline: none;
}
QCalendarWidget QAbstractItemView:enabled { color: #29343f; }
QCalendarWidget QAbstractItemView:disabled { color: #b3ac9e; }
"""


OVERLAY_QSS = """
* { font-family: "Microsoft YaHei UI", "Microsoft YaHei", sans-serif; }
QFrame#OverlayRoot {
    background: #17232d; border: 1px solid #8e764e; border-radius: 12px;
}
QFrame#OverlayBar { background: #202f3a; border: none; border-top-left-radius: 11px; border-top-right-radius: 11px; }
QLabel { color: #e9edf0; background: transparent; }
QLabel#OverlayTitle { color: #f1dfb8; font-weight: 700; }
QLabel#OverlayHint { color: #9eacb7; }
QPushButton {
    color: #d8e0e5; background: #2c3d48; border: 1px solid #465a67;
    border-radius: 5px; padding: 3px 8px;
}
QPushButton:hover { color: #ffffff; background: #3b4f5c; border-color: #aa8d5b; }
QScrollArea, QScrollArea > QWidget > QWidget { background: transparent; border: none; }
QFrame#CompactCard { background: #24333d; border: 1px solid #46535a; border-radius: 8px; }
QLabel#CompactTime { color: #d5bb88; font-weight: 600; }
QLabel#CompactTitle { color: #aebcc5; }
QLabel#CompactCode { color: #ffffff; font-family: "Cascadia Mono", "Consolas", monospace; font-weight: 700; }
QLabel#CompactCount { color: #f2f3f4; font-weight: 700; }
QLabel#CompactHint { color: #6d7f8b; }
QLabel#OverlayArrow { color: #c2a56f; font-weight: 700; }
QScrollBar:horizontal { height: 7px; background: #1d2932; margin: 0 8px; border-radius: 3px; }
QScrollBar::handle:horizontal { background: #756446; min-width: 30px; border-radius: 3px; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
QToolTip { background: #f5f0e6; color: #26333e; border: 1px solid #b89c6b; padding: 5px; }
QFrame#FlowPopup {
    background: #1d2932; border: 1px solid #8e764e; border-radius: 8px;
}
QLineEdit {
    background: #24333d; color: #e9edf0; border: 1px solid #465a67;
    border-radius: 5px; padding: 4px 8px;
}
QLineEdit:focus { border-color: #aa8d5b; }
QListWidget { background: transparent; color: #e9edf0; border: none; outline: none; }
QListWidget::item { padding: 5px 8px; border-radius: 4px; }
QListWidget::item:hover { background: #3b4f5c; }
QListWidget::item:selected { background: #3b4f5c; color: #ffffff; }
QScrollBar:vertical { width: 8px; background: #1d2932; margin: 2px; border-radius: 4px; }
QScrollBar::handle:vertical { background: #756446; min-height: 30px; border-radius: 4px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
"""

APP_QSS = APP_QSS.replace("{COMBO_ARROW}", str(asset_path("ui/combo-arrow.png")).replace("\\", "/"))
