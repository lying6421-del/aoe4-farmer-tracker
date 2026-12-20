from __future__ import annotations

import json
import os
import sys
import traceback
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QEvent, QEventLoop, QLocale, QPointF, Qt, QTimer
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QApplication, QMessageBox, QPushButton

from aoe4_helper import __version__, i18n
from aoe4_helper.editor import EditorWindow, NodeCard
from aoe4_helper.resources import app_icon
from aoe4_helper.storage import FlowRepository, default_data_root


def install_exception_handler() -> None:
    def handle_exception(exception_type, exception, exception_traceback) -> None:
        details = "".join(traceback.format_exception(exception_type, exception, exception_traceback))
        try:
            log_path = default_data_root() / "crash.log"
            log_path.parent.mkdir(parents=True, exist_ok=True)
            with log_path.open("a", encoding="utf-8") as stream:
                stream.write(
                    f"\n[{datetime.now().isoformat()}] version={__version__} "
                    f"frozen={getattr(sys, 'frozen', False)}\n{details}"
                )
        except OSError:
            pass
        QMessageBox.critical(
            None,
            i18n.tr("msg_crash_title", version=__version__),
            i18n.tr("msg_crash_text", error=exception),
        )

    sys.excepthook = handle_exception


def _pump(milliseconds: int) -> None:
    """跑一段真实事件循环，让 QTimer（如自动保存）真正触发。"""
    loop = QEventLoop()
    QTimer.singleShot(milliseconds, loop.quit)
    loop.exec()


def run_selftest(window: EditorWindow) -> dict:
    """成品自检：在打包后的程序里跑真实交互，结果写入指定 JSON。"""
    from PySide6.QtCore import QPoint
    from PySide6.QtWidgets import QLabel

    from aoe4_helper.overlay import CompactNode

    results: dict[str, object] = {}
    window.show()
    _pump(400)
    flow = window.current_flow
    results["has_flow"] = bool(flow and flow.nodes)

    cards = window.canvas.findChildren(NodeCard)
    results["card_count"] = len(cards)

    # 1) 事件过滤器回归：输入框有焦点时，QWindow 上的鼠标按下不能抛 isAncestorOf 类型错误
    if cards:
        cards[0].title_edit.setFocus()
        _pump(120)
        press = QMouseEvent(
            QEvent.Type.MouseButtonPress,
            QPointF(12, 12),
            window.canvas.viewport().mapToGlobal(QPointF(12, 12).toPoint()),
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier,
        )
        ok = True
        try:
            handle = window.windowHandle()
            window.eventFilter(handle, press)
            QApplication.sendEvent(handle, press)
            QApplication.sendEvent(window.canvas.viewport(), press)
        except TypeError:
            ok = False
        results["window_event_filter_ok"] = ok
        results["focus_cleared"] = QApplication.focusWidget() is not cards[0].title_edit

    # 2) 农民数 = 四项资源之和（只读）
    if flow and flow.nodes:
        node = flow.nodes[0]
        results["villager_is_sum"] = node.villager_count == node.total
        if cards:
            results["villager_readonly"] = cards[0].villager_value.isReadOnly()
            results["villager_text"] = cards[0].villager_value.text()

    # 3) 自动保存：改名字后无需点按钮即可落盘
    if flow:
        flow.name = f"{flow.name} · 自检"
        window.name_edit.setText(flow.name)
        window.mark_dirty()
        _pump(1400)
        saved_name = ""
        try:
            saved_name = json.loads(window.repository.flow_path(flow).read_text(encoding="utf-8")).get("name", "")
        except (OSError, ValueError):
            pass
        results["autosave_ok"] = saved_name == flow.name
        results["dirty_after_autosave"] = window.dirty

    # 4) 顶部不再有「保存流程」「悬浮窗显隐」按钮
    texts = [button.text() for button in window.findChildren(QPushButton)]
    results["no_manual_save_button"] = "保存流程" not in texts
    results["no_overlay_button"] = "悬浮窗显隐" not in texts

    # 5) 悬浮窗：备注在最下方；悬浮窗与主页面显隐互不影响
    window.show_overlay()
    _pump(400)
    overlay = window.overlay
    results["overlay_visible"] = bool(overlay and overlay.isVisible())
    results["main_still_visible"] = window.isVisible()
    if overlay:
        notes = overlay.findChildren(QLabel, "CompactNote")
        results["note_labels"] = len(notes)
        overlay_cards = overlay.findChildren(CompactNode)
        target = next(
            (card for card in overlay_cards if card.findChildren(QLabel, "CompactNote")),
            None,
        )
        if target is not None:
            labels = [label for label in target.findChildren(QLabel) if label.text()]
            note = next((label for label in labels if label.objectName() == "CompactNote"), None)
            if note is not None:
                results["note_is_bottom"] = note.mapTo(target, QPoint(0, 0)).y() == max(
                    label.mapTo(target, QPoint(0, 0)).y() for label in labels
                )
        window.toggle_main_window()
        _pump(250)
        results["main_hidden_with_overlay_kept"] = (not window.isVisible()) and overlay.isVisible()
        window.toggle_main_window()
        _pump(250)
        results["main_restored"] = window.isVisible() and overlay.isVisible()
        window.toggle_overlay()
        _pump(250)
        results["overlay_hidden_alone"] = (not overlay.isVisible()) and window.isVisible()

    # 6) 非全屏小窗口下，流程图底部的横向拖动条仍然可见
    window.resize(1120, 780)
    _pump(350)
    results["h_scrollbar_visible"] = window.canvas.horizontalScrollBar().isVisible()

    # 8) 文明下拉（只读、含全部 25 个文明）与特色经济单位绑定
    combo = window.civ_combo
    results["civ_combo_readonly"] = not combo.isEditable()
    results["civ_count"] = combo.count()
    combo.setCurrentText("中国")
    _pump(250)
    cards = window.canvas.findChildren(NodeCard)
    if cards:
        card = cards[0]
        results["eco_keys_china"] = sorted(card.eco_spins.keys())
        # 折叠开关：点击三角形旋转并展开/收起内容（状态应翻转且内容可见性跟随）
        before_expanded = card.eco_section.is_expanded()
        card.eco_section.toggle.toggle()
        _pump(80)
        results["eco_expand_works"] = (
            card.eco_section.is_expanded() != before_expanded
            and card.eco_section.content.isVisible() == card.eco_section.is_expanded()
        )
        card.building_section.toggle.setChecked(False)
        _pump(80)
        results["collapse_works"] = not card.building_section.content.isVisible()
        results["has_man_at_arms"] = "man_at_arms" in card.unit_spins
    # 切到没有特色经济单位的文明：栏目为空
    combo.setCurrentText("英格兰")
    _pump(250)
    cards = window.canvas.findChildren(NodeCard)
    if cards:
        results["eco_keys_england"] = sorted(cards[0].eco_spins.keys())
    # v1.12：建造行——与其他资源一样计入农民总数并联动产农耗时；归 0 时编码恢复四位
    if flow and cards:
        card = cards[0]
        node = flow.nodes[0]
        node.build = 0
        base_code = node.code
        base_villagers = node.villager_count
        base_time = node.time_seconds
        card.build_spin.setValue(3)
        _pump(80)
        results["build_row_works"] = (
            node.build == 3
            and node.code == base_code[:4] + "3"
            and len(node.code) == 5
            and node.villager_count == node.total == base_villagers + 3
            and node.time_seconds == base_time + 3 * flow.tc_seconds
        )
        results["build_overlay_shown"] = True
        if overlay:
            overlay.set_flow(flow, reset_skip=True)
            _pump(150)
            compact = overlay.findChildren(CompactNode)
            if compact:
                labels = [c.text() for c in compact[0].findChildren(QLabel)]
                results["build_overlay_shown"] = "3" in labels and base_code[:4] + "3" in labels
        card.build_spin.setValue(0)
        _pump(80)
        results["build_code_reset"] = node.build == 0 and node.code == base_code and len(node.code) == 4
        # v1.10：建造数为 0 时悬浮窗不展示建造列，卡片收窄
        results["build_overlay_hidden"] = False
        if overlay:
            overlay.set_flow(flow, reset_skip=True)
            _pump(150)
            compact = overlay.findChildren(CompactNode)
            if compact:
                results["build_overlay_hidden"] = compact[0].card_width == CompactNode.CARD_BASE_WIDTH
    # 悬浮窗展示特色经济单位
    if flow and overlay:
        flow.civilization = "中国"
        flow.nodes[0].eco_units = {"imperial_official": 2}
        overlay.set_flow(flow, reset_skip=True)
        _pump(200)
        first = overlay.findChildren(CompactNode)[0]
        results["overlay_has_eco"] = bool(first._eco_entries)

    # v2.1：帮助菜单「设置」入口 + 设置页语言/关闭行为 + × 最小化到托盘 + 托盘点击恢复主页面
    from PySide6.QtWidgets import QMenu, QSystemTrayIcon

    from aoe4_helper.i18n import tr as _tr
    from aoe4_helper.settings import SettingsDialog

    help_texts: list[str] = []
    for bar_action in window.menuBar().actions():
        menu = bar_action.menu()
        if menu is not None and menu.title() == _tr("menu_help"):
            help_texts = [action.text() for action in menu.actions()]
    results["help_has_settings"] = _tr("menu_settings") in help_texts
    help_menus = [action.menu() for action in window.menuBar().actions()
                  if action.menu() is not None and action.menu().title() == _tr("menu_help")]
    results["help_language_removed"] = bool(help_menus) and all(
        action.menu() is None for menu in help_menus for action in menu.actions()
    )
    window_texts: list[str] = []
    for bar_action in window.menuBar().actions():
        menu = bar_action.menu()
        if menu is not None and menu.title() == _tr("menu_window"):
            window_texts = [action.text() for action in menu.actions()]
    results["window_settings_removed"] = _tr("action_settings") not in window_texts

    dialog = SettingsDialog(dict(window.settings), window)
    results["settings_lang_works"] = hasattr(dialog, "language_combo") and dialog.language_combo.count() == 2
    results["settings_close_works"] = hasattr(dialog, "close_combo") and dialog.close_combo.count() == 2
    dialog.language_combo.setCurrentIndex(dialog.language_combo.findData("en"))
    dialog.close_combo.setCurrentIndex(dialog.close_combo.findData(True))
    dialog._accept()
    results["settings_lang_works"] = bool(results["settings_lang_works"]) and dialog.settings_result.get("language") == "en"
    results["settings_close_works"] = bool(results["settings_close_works"]) and dialog.settings_result.get("close_to_tray") is True

    if window.dirty:
        window.save_current(silent=True)
    window.settings["close_to_tray"] = True
    window._force_quit = False
    tray_notices: list[tuple] = []
    original_show_message = window.tray.showMessage if window.tray is not None else None
    if window.tray is not None:
        window.tray.showMessage = lambda *args, **kwargs: tray_notices.append((args, kwargs))
    window.close()
    _pump(150)
    results["close_hides_to_tray"] = not window.isVisible()
    results["close_to_tray_silent"] = not tray_notices
    if original_show_message is not None:
        window.tray.showMessage = original_show_message
    if window.tray is not None:
        tray_before = window.tray
        window._build_tray()
        results["tray_single_instance"] = window.tray is tray_before
        window.tray.activated.emit(QSystemTrayIcon.ActivationReason.Trigger)
        _pump(150)
        results["tray_click_shows_main"] = window.isVisible()
        window.hide()
        window.tray.activated.emit(QSystemTrayIcon.ActivationReason.DoubleClick)
        _pump(150)
        results["tray_double_click_shows_main"] = window.isVisible()
    else:
        results["tray_single_instance"] = True  # 环境无系统托盘时跳过
        results["tray_click_shows_main"] = True
        results["tray_double_click_shows_main"] = True
    # 还原，避免收尾 close 被最小化到托盘拦截导致进程不退出
    window.settings["close_to_tray"] = False

    # 收尾：等自动保存落盘，避免关闭时因 dirty 弹出模态确认框卡住进程
    _pump(1200)
    if window.dirty:
        window.save_current(silent=True)
    _pump(150)
    results["dirty_at_exit"] = window.dirty

    results["version"] = __version__
    return results


def main() -> int:
    QLocale.setDefault(QLocale("C"))
    install_exception_handler()
    # 语言在 QApplication / EditorWindow 之前确定，全部界面按当前语言创建
    i18n.configure(FlowRepository().load_settings())
    if "--icontest" in sys.argv:
        i18n.set_language(sys.argv[sys.argv.index("--icontest") + 1])
    if "--icontest-restart" in sys.argv:
        # 语言在 EditorWindow 之前设置；重启动作在窗口创建后执行
        i18n.set_language(sys.argv[sys.argv.index("--icontest-restart") + 1])
    application = QApplication(sys.argv)
    application.setApplicationName(i18n.tr("app_name"))
    application.setApplicationDisplayName(i18n.tr("app_name"))
    application.setOrganizationName("AoE4FlowHelper")
    application.setWindowIcon(app_icon())
    application.setQuitOnLastWindowClosed(False)

    window = EditorWindow()
    if "--icontest-restart" in sys.argv:
        # 单文件重启链路自检：--icontest-restart <lang> <out.json> <legacy|fixed>
        import os as _os

        from PySide6.QtCore import QProcess

        rindex = sys.argv.index("--icontest-restart")
        rlang, rout, rmode = sys.argv[rindex + 1 : rindex + 4]
        import os as _os

        _os.environ["ICONTEST_PARENT_MEIPASS"] = getattr(sys, "_MEIPASS", "none")
        _os.environ["ICONTEST_PARENT_MEIPASS2"] = _os.environ.get("_MEIPASS2", "none")
        window.show()
        _pump(300)
        if window.dirty:
            window.save_current(silent=True)
        if rmode == "fixed":
            for var in ("_PYI_APPLICATION_HOME_DIR", "_PYI_PARENT_PROCESS_LEVEL", "_MEIPASS2"):
                _os.environ.pop(var, None)  # 修复后的重启方式
        QProcess.startDetached(sys.executable, ["--icontest", rlang, rout])
        window.close()
        return 0
    if "--icontest" in sys.argv:
        # 冻结环境图标对比自检：--icontest <lang> <out.json>
        index = sys.argv.index("--icontest")
        results: dict[str, object] = {
            "lang": i18n.current_language(),
            "meipass": getattr(sys, "_MEIPASS", "none"),
            "env_meipass2": os.environ.get("_MEIPASS2", "none"),
            "parent_meipass": os.environ.get("ICONTEST_PARENT_MEIPASS", "none"),
            "parent_meipass2": os.environ.get("ICONTEST_PARENT_MEIPASS2", "none"),
        }
        try:
            from PySide6.QtWidgets import QLabel, QToolButton

            window.show()
            _pump(400)
            flow = window.current_flow
            if flow and flow.nodes:
                flow.nodes[0].buildings = {"barracks": 1}
                flow.nodes[0].units = {"spearman": 2}
                window._load_flow(flow)
                _pump(200)
            markers = [m for m in window.findChildren(QToolButton) if m.objectName() == "ResourceMarker"]
            results["markers"] = len(markers)
            results["markers_null"] = sum(1 for m in markers if m.icon().isNull())
            results["icon_labels"] = sum(
                1 for l in window.findChildren(QLabel) if not l.pixmap().isNull()
            )
            from aoe4_helper.overlay import CompactNode

            window.show_overlay()
            _pump(300)
            results["overlay_cards"] = len(window.overlay.findChildren(CompactNode)) if window.overlay else 0
            if window.overlay:
                chips = [
                    l
                    for l in window.overlay.findChildren(QLabel)
                    if l.objectName().startswith(("Resource", "Unit", "Building", "Eco"))
                    or l.pixmap().isNull()
                ]
                pix_ok = [l for l in window.overlay.findChildren(QLabel) if not l.pixmap().isNull()]
                results["overlay_icon_labels"] = len(pix_ok)
                results["overlay_null_named"] = [
                    l.objectName() for l in chips if not l.pixmap().isNull() and l.objectName()
                ][:6]
        except Exception as error:  # noqa: BLE001
            results["icontest_crashed"] = f"{type(error).__name__}: {error}"
            traceback.print_exc()
        output = Path(sys.argv[index + 2]) if len(sys.argv) > index + 2 else None
        if output is not None:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
        window.close()
        return 0
    if "--selftest" in sys.argv:
        index = sys.argv.index("--selftest")
        output = Path(sys.argv[index + 1]) if len(sys.argv) > index + 1 else None
        try:
            results = run_selftest(window)
        except Exception as error:  # 自检本身出错也要留下记录
            results = {"selftest_crashed": f"{type(error).__name__}: {error}"}
        if output is not None:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
        window.close()
        return 0

    window.show()
    return application.exec()


if __name__ == "__main__":
    raise SystemExit(main())
