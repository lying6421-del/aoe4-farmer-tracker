"""应用文案的中英文表与语言切换（重启生效方案）。

语言持久化复用 settings.json（FlowRepository.load_settings/save_settings），
key 为 "language"，缺省 "zh"。本模块不缓存仓库实例：set_language 时现开一个
FlowRepository 写回，保证 AOE4_FLOW_HOME 环境变量隔离仍然生效。
"""
from __future__ import annotations

from .models import (
    AGE_NAMES,
    BUILDING_NAMES,
    ECO_UNIT_NAMES,
    RESOURCE_NAMES,
    UNIT_NAMES,
)

SUPPORTED_LANGUAGES = ("zh", "en")

STRINGS: dict[str, dict[str, str]] = {
    # ---- 应用名 / 窗口标题 ----
    "app_name": {"zh": "AoE4 流程助手", "en": "AoE4 Flow Helper"},
    "editor_window_title": {"zh": "AoE4 流程助手 · 编辑模式", "en": "AoE4 Flow Helper · Editor"},
    "overlay_window_title": {"zh": "AoE4 流程悬浮窗", "en": "AoE4 Flow Overlay"},
    "app_subtitle": {"zh": "v{version} · 记录调配节奏，专注游戏操作", "en": "v{version} · Track build timings, focus on playing"},
    # ---- 菜单 ----
    "menu_file": {"zh": "文件", "en": "File"},
    "menu_new_flow": {"zh": "新建流程", "en": "New Build"},
    "menu_import": {"zh": "导入流程…", "en": "Import Build…"},
    "menu_export": {"zh": "导出当前流程…", "en": "Export Current Build…"},
    "menu_batch_export": {"zh": "批量导出…", "en": "Batch Export…"},
    "menu_quit": {"zh": "退出", "en": "Exit"},
    "menu_window": {"zh": "窗口", "en": "Window"},
    "action_toggle_overlay": {"zh": "显示 / 隐藏悬浮窗", "en": "Show / Hide Overlay"},
    "action_toggle_main": {"zh": "显示 / 隐藏主页面", "en": "Show / Hide Main Window"},
    "action_settings": {"zh": "悬浮窗与快捷键设置", "en": "Overlay & Hotkey Settings"},
    "action_tray_settings": {"zh": "设置", "en": "Settings"},
    "menu_settings": {"zh": "设置", "en": "Settings"},
    "settings_title": {"zh": "设置", "en": "Settings"},
    "settings_group_language": {"zh": "界面语言", "en": "Interface Language"},
    "settings_language_hint": {"zh": "切换后需重启应用生效", "en": "Takes effect after restart"},
    "settings_group_close": {"zh": "关闭行为", "en": "Close Behavior"},
    "settings_close_exit": {"zh": "点击主窗口右上角 ×：直接退出程序", "en": "Clicking × in the main window quits the app"},
    "settings_close_tray": {"zh": "点击主窗口右上角 ×：最小化到托盘", "en": "Clicking × in the main window minimizes to tray"},
    "menu_help": {"zh": "帮助", "en": "Help"},
    "action_about": {"zh": "关于与使用说明", "en": "About & Guide"},
    "menu_language": {"zh": "语言", "en": "Language"},
    "lang_switch_notice": {"zh": "语言已切换，重启应用后生效", "en": "Language switched. Restart the app to apply."},
    "lang_restart_now": {"zh": "立即重启", "en": "Restart Now"},
    "lang_restart_later": {"zh": "稍后", "en": "Later"},
    # ---- 侧栏 ----
    "cheat_link": {"zh": "常用作弊码", "en": "Cheat Codes"},
    "cheat_link_tooltip": {"zh": "点击查看常用作弊码清单", "en": "Click to open the cheat code list"},
    "button_new_flow": {"zh": "＋ 新建流程", "en": "＋ New Build"},
    "button_import": {"zh": "导入", "en": "Import"},
    "button_export": {"zh": "导出", "en": "Export"},
    "library_title": {"zh": "流程库", "en": "Build Library"},
    "search_placeholder": {"zh": "搜索名称、文明或类型…", "en": "Search name, civilization or type…"},
    "button_duplicate_flow": {"zh": "复制流程", "en": "Duplicate"},
    "button_delete_flow": {"zh": "删除", "en": "Delete"},
    "pinned_prefix": {"zh": "[置顶] ", "en": "[Pinned] "},
    "flow_list_line": {"zh": "{civ} · {strategy} · {n}个节点", "en": "{civ} · {strategy} · {n} nodes"},
    "flow_pin": {"zh": "置顶", "en": "Pin"},
    "flow_unpin": {"zh": "取消置顶", "en": "Unpin"},
    # ---- 流程信息区 ----
    "flow_name_placeholder": {"zh": "输入流程名称", "en": "Enter build name"},
    "label_unsaved": {"zh": "未保存", "en": "Unsaved"},
    "label_civ": {"zh": "文明", "en": "Civilization"},
    "civ_combo_tooltip": {
        "zh": "选择文明（含变体文明）；节点的「特色经济单位」随文明切换",
        "en": "Pick a civilization (variants included); a node's unique economic units follow this choice",
    },
    "label_type": {"zh": "类型", "en": "Type"},
    "label_difficulty": {"zh": "难度", "en": "Difficulty"},
    "label_version_date": {"zh": "版本更新时间", "en": "Version Updated"},
    "version_pick": {"zh": "点击选择", "en": "Click to pick"},
    "version_pick_tooltip": {
        "zh": "点击打开日历，选择该流程的版本更新日期",
        "en": "Open the calendar to pick this build's version update date",
    },
    "description_tooltip": {"zh": "点击查看 / 编辑完整流程说明", "en": "Click to view / edit the full description"},
    "description_empty": {
        "zh": "流程说明（选填）：点击填写适用对局、核心思路、注意事项…",
        "en": "Description (optional): add matchup notes, core ideas, cautions…",
    },
    "description_dialog_title": {"zh": "流程说明 · 完整备注", "en": "Build Description · Full Notes"},
    "description_editor_placeholder": {"zh": "适用对局、核心思路、注意事项…", "en": "Matchups, core ideas, cautions…"},
    # ---- 参数区 ----
    "label_starting_vills": {"zh": "开局农民", "en": "Starting Vills"},
    "label_tc_time": {"zh": "TC产农耗时", "en": "TC Production Time"},
    "marker_hint": {"zh": "资源图标可点击标记新补农民去向", "en": "Click a resource icon to mark new villagers' target"},
    "marker_hint_tooltip": {
        "zh": "在每个节点里点击肉/木/金/石图标，即可标记该节点 TC 新补农民默认去采的资源",
        "en": "Click the food/wood/gold/stone icon inside a node to mark the default resource for its newly produced villagers",
    },
    "button_add_node": {"zh": "＋ 添加节点", "en": "＋ Add Node"},
    "suffix_vills": {"zh": " 农", "en": " vills"},
    "suffix_seconds": {"zh": " 秒", "en": " s"},
    # ---- 画布 ----
    "canvas_title": {"zh": "流程图", "en": "Flow Chart"},
    "canvas_hint": {
        "zh": "编码顺序：食物 → 木材 → 黄金 → 石头；点击资源图标可标记「新补农民去采」",
        "en": "Code order: Food → Wood → Gold → Stone; click a resource icon to mark \"new villagers gather this\"",
    },
    "canvas_empty": {"zh": "还没有流程节点，点击添加第一个节点", "en": "No nodes yet — click to add the first node"},
    # ---- 节点卡片 ----
    "node_number": {"zh": "节点 {n}", "en": "Node {n}"},
    "node_title_placeholder": {"zh": "阶段名称", "en": "Phase name"},
    "label_time": {"zh": "时间", "en": "Time"},
    "time_tooltip": {
        "zh": "格式为 mm:ss，例如 03:20；修改下方资源后会按产农耗时自动重算",
        "en": "Format mm:ss, e.g. 03:20; editing the resources below recalculates time via TC production",
    },
    "label_villagers": {"zh": "农民数", "en": "Vills"},
    "villagers_tooltip": {"zh": "农民数自动统计，时间自动换算", "en": "Villager count is automatic; time converts automatically"},
    "villager_value": {"zh": "{n} 农", "en": "{n} vills"},
    "villager_value_tooltip": {
        "zh": "自动统计下方四项资源的农民之和，不可编辑；修改资源后时间按产农耗时自动换算",
        "en": "Sum of the four resources below, read-only; time recalculates via TC production after edits",
    },
    "label_age": {"zh": "时代", "en": "Age"},
    "age_combo_tooltip": {"zh": "选择节点所处时代，右上角旗帜标签随时代变色", "en": "Pick the node's age; the corner banner recolors accordingly"},
    "label_code": {"zh": "编码", "en": "Code"},
    "code_tooltip": {
        "zh": "肉、木、金、石、建造五位编码：前四位为采集分配，第五位为建造农民数，自动汇总，不可编辑",
        "en": "Five-digit food/wood/gold/stone/build code; the fifth digit counts builders, summed automatically, read-only",
    },
    "build_row_tooltip": {
        "zh": "建造：投入施工（敲地标、建建筑）的农民数，与资源一样计入农民总数和产农耗时，占编码第五位（为 0 时不显示该位）",
        "en": "Builders on construction; counted in the villager total and time like resources; fifth code digit (hidden when 0)",
    },
    "tooltip_builders": {
        "zh": "建造：{n} 农投入施工",
        "en": "Build: {n} villagers on construction",
    },
    "marker_tooltip_on": {
        "zh": "{name}：已标记为 TC 新补农民的默认采集资源，点击取消标记",
        "en": "{name}: marked as the default for new TC villagers, click to unmark",
    },
    "marker_tooltip_off": {
        "zh": "{name}：点击图标标记「TC 新补农民默认去采{name}」",
        "en": "{name}: click to mark \"new TC villagers gather {name} by default\"",
    },
    "section_buildings": {"zh": "军事建筑", "en": "Military Buildings"},
    "section_buildings_tooltip": {
        "zh": "本阶段需要建造的军事建筑数量（相对上一节点自动累计）",
        "en": "Military buildings to build in this phase (cumulative from the previous node)",
    },
    "section_units": {"zh": "军事单位", "en": "Military Units"},
    "section_units_tooltip": {
        "zh": "本阶段需要训练/补出的军事单位数量（相对上一节点自动累计）",
        "en": "Military units to train in this phase (cumulative from the previous node)",
    },
    "section_eco": {"zh": "特色经济单位", "en": "Unique Eco Units"},
    "section_eco_tooltip": {
        "zh": "当前文明专属的特色经济单位（随最上方的文明下拉菜单切换），只有对应文明才有",
        "en": "Civilization-unique economic units (follow the civilization dropdown), shown only where available",
    },
    "eco_empty": {"zh": "当前文明没有特色经济单位", "en": "This civilization has no unique economic units"},
    "count_tooltip": {"zh": "{name}数量，0表示不需要", "en": "{name} count, 0 = not needed"},
    "suffix_buildings": {"zh": "座", "en": ""},
    "suffix_count": {"zh": "个", "en": ""},
    "badge_total": {"zh": "共 {n}", "en": "Total {n}"},
    "note_placeholder": {
        "zh": "备注：如4农敲地标、后续补7农伐木…",
        "en": "Note: e.g. 4 vills on landmark, then 7 on wood…",
    },
    "tooltip_move_left": {"zh": "左移节点", "en": "Move node left"},
    "tooltip_move_right": {"zh": "右移节点", "en": "Move node right"},
    "node_copy": {"zh": "复制", "en": "Copy"},
    "node_delete": {"zh": "删除", "en": "Delete"},
    "section_toggle_tooltip": {"zh": "点击展开 / 收起", "en": "Click to expand / collapse"},
    "time_invalid": {"zh": "时间格式应为 mm:ss，例如 03:20", "en": "Time must be mm:ss, e.g. 03:20"},
    "arrow_villager_delta": {"zh": "{sign}{n}农", "en": "{sign}{n} vills"},
    "arrow_added": {"zh": "补{n}{name}", "en": "+{n} {name}"},
    "arrow_extras_tooltip": {"zh": "本阶段补充：\n{items}", "en": "Added this phase:\n{items}"},
    # ---- 作弊码弹窗 ----
    "cheat_dialog_title": {"zh": "常用作弊码", "en": "Cheat Codes"},
    "cheat_dialog_heading": {"zh": "帝国时代4 · 常用作弊码", "en": "Age of Empires IV · Cheat Codes"},
    "cheat_usage_tip": {
        "zh": "在游戏中按 Enter 打开聊天框，输入作弊码（保留空格、大小写不敏感），再按 Enter 生效；"
        "自定义 / 遭遇战需在开局设置勾选「允许作弊」。使用后该局成就与精通进度不再累计。",
        "en": "In game, press Enter to open the chat box, type a cheat code (spaces kept, case-insensitive), "
        "then press Enter to apply. Custom / Skirmish games need \"Allow Cheats\" enabled in match settings. "
        "Achievements and Mastery progress no longer accumulate for that match after use.",
    },
    "cheat_modes_tooltip": {"zh": "可用模式：{modes}", "en": "Available in: {modes}"},
    "cheat_copy": {"zh": "复制", "en": "Copy"},
    "cheat_copied": {"zh": "已复制", "en": "Copied"},
    "cheat_copy_tooltip": {"zh": "点击复制作弊码", "en": "Click to copy the code"},
    "cheat_close": {"zh": "关闭", "en": "Close"},
    # ---- 状态栏 ----
    "status_ready": {"zh": "就绪", "en": "Ready"},
    "status_current_file": {"zh": "当前文件：{path}", "en": "Current file: {path}"},
    "status_autosaved": {"zh": "已自动保存 · {time}", "en": "Autosaved · {time}"},
    "status_saved": {"zh": "已保存：{path}", "en": "Saved: {path}"},
    "status_batch_imported": {"zh": "批量导入完成：共导入 {n} 个流程", "en": "Batch import done: {n} builds imported"},
    "status_exported": {"zh": "已导出：{target}（流程仍保留在列表中）", "en": "Exported: {target} (build stays in the library)"},
    "status_batch_exported": {"zh": "已批量导出 {n} 个流程：{target}", "en": "Batch exported {n} builds: {target}"},
    "status_settings_saved": {
        "zh": "设置已保存。悬浮窗：{overlay} · 主页面：{main} · 省略：{advance} · 撤销：{undo}",
        "en": "Settings saved. Overlay: {overlay} · Main: {main} · Skip: {advance} · Undo: {undo}",
    },
    "hotkey_not_set": {"zh": "未设置", "en": "not set"},
    "status_hotkey_failed": {"zh": "全局快捷键注册失败：{message}", "en": "Global hotkey registration failed: {message}"},
    "unnamed_flow": {"zh": "未命名流程", "en": "Unnamed Build"},
    "next_node_title": {"zh": "下一阶段", "en": "Next Phase"},
    "copy_suffix": {"zh": "{title} · 副本", "en": "{title} (copy)"},
    # ---- 弹窗 ----
    "msg_save_failed_title": {"zh": "保存失败", "en": "Save Failed"},
    "msg_save_failed_text": {"zh": "无法保存流程文件：\n{error}", "en": "Could not save the build file:\n{error}"},
    "msg_delete_flow_title": {"zh": "删除流程", "en": "Delete Build"},
    "msg_delete_flow_text": {
        "zh": "确定删除“{name}”吗？\n对应的独立流程文件也会被删除。",
        "en": "Delete \"{name}\"?\nThe standalone build file will also be deleted.",
    },
    "msg_import_failed_title": {"zh": "导入失败", "en": "Import Failed"},
    "msg_import_failed_text": {"zh": "无法读取流程文件：\n{error}", "en": "Could not read the build file:\n{error}"},
    "msg_batch_import_failed_title": {"zh": "批量导入部分失败", "en": "Batch Import Partially Failed"},
    "msg_batch_import_failed_text": {"zh": "以下文件未能导入：\n{items}", "en": "These files could not be imported:\n{items}"},
    "msg_export_failed_title": {"zh": "导出失败", "en": "Export Failed"},
    "msg_no_nodes_title": {"zh": "暂无节点", "en": "No Nodes Yet"},
    "msg_no_nodes_text": {"zh": "请先添加至少一个流程节点。", "en": "Add at least one build node first."},
    "msg_unsaved_title": {"zh": "尚未保存", "en": "Unsaved Changes"},
    "msg_unsaved_text": {"zh": "当前流程有未保存的修改。", "en": "The current build has unsaved changes."},
    "msg_batch_export_title": {"zh": "批量导出", "en": "Batch Export"},
    "msg_batch_empty_text": {"zh": "流程库是空的，没有可导出的流程。", "en": "The library is empty; there is nothing to export."},
    "msg_batch_none_text": {"zh": "未勾选任何流程。", "en": "No builds selected."},
    "msg_batch_export_failed_title": {"zh": "批量导出失败", "en": "Batch Export Failed"},
    "calendar_dialog_title": {"zh": "选择版本更新时间", "en": "Pick Version Update Date"},
    # ---- 文件对话框 ----
    "dlg_import_title": {"zh": "导入流程", "en": "Import Build"},
    "dlg_filter_flow_json": {"zh": "AoE4 流程 (*.aoe4flow *.json)", "en": "AoE4 Build (*.aoe4flow *.json)"},
    "dlg_export_title": {"zh": "导出流程", "en": "Export Build"},
    "dlg_filter_flow": {"zh": "AoE4 流程 (*.aoe4flow)", "en": "AoE4 Build (*.aoe4flow)"},
    "dlg_batch_export_title": {"zh": "批量导出流程", "en": "Batch Export Builds"},
    "dlg_filter_zip": {"zh": "ZIP 压缩包 (*.zip)", "en": "ZIP Archive (*.zip)"},
    "default_zip_name": {"zh": "AoE4流程打包.zip", "en": "AoE4-builds.zip"},
    "default_flow_base": {"zh": "AoE4流程", "en": "AoE4-build"},
    "batch_export_tip": {"zh": "勾选要导出的流程（可多选）：", "en": "Check the builds to export (multi-select):"},
    "batch_toggle_all": {"zh": "全选 / 全不选", "en": "Select all / none"},
    "batch_export_item": {"zh": "{name}（{civ}）", "en": "{name} ({civ})"},
    "button_cancel": {"zh": "取消", "en": "Cancel"},
    "button_save": {"zh": "保存", "en": "Save"},
    # ---- 设置弹窗 ----
    "settings_group_hotkeys": {"zh": "全局快捷键（游戏内生效）", "en": "Global Hotkeys (work in game)"},
    "hotkey_overlay_tooltip": {"zh": "只控制悬浮窗的显示与隐藏，不会影响主页面", "en": "Toggles only the overlay, not the main window"},
    "hotkey_main_tooltip": {
        "zh": "只控制主页面（编辑器）的显示与隐藏，不会影响悬浮窗",
        "en": "Toggles only the main window (editor), not the overlay",
    },
    "hotkey_advance_tooltip": {
        "zh": "流程走完一个阶段后，省略展示悬浮窗中的第一个节点",
        "en": "Skips the overlay's first node once that phase is done",
    },
    "hotkey_undo_tooltip": {"zh": "撤销上一步省略展示操作", "en": "Undoes the last skip"},
    "settings_row_advance": {"zh": "省略首个节点", "en": "Skip First Node"},
    "settings_row_undo": {"zh": "撤销省略", "en": "Undo Skip"},
    "settings_hotkey_hint": {
        "zh": "建议使用 F5、F6 等单键或 Ctrl+F9~F12。快捷键在游戏窗口中同样生效；"
        "主页面与悬浮窗互不影响，可单独显隐。若游戏以管理员身份运行，本程序也需使用相同权限。",
        "en": "Single keys like F5/F6 or Ctrl+F9–F12 are recommended. Hotkeys also work in game; "
        "the main window and the overlay toggle independently. If the game runs as administrator, "
        "run this app with the same privilege.",
    },
    "settings_group_overlay": {"zh": "悬浮窗外观与位置", "en": "Overlay Appearance & Position"},
    "settings_opacity": {"zh": "不透明度", "en": "Opacity"},
    "settings_scale": {"zh": "界面缩放", "en": "UI Scale"},
    "settings_locked": {"zh": "锁定位置，防止游戏中误拖动", "en": "Lock position to avoid accidental drags in game"},
    "settings_click_through": {
        "zh": "鼠标穿透（启用后可通过快捷键或系统托盘控制）",
        "en": "Click-through (after enabling, control via hotkeys or the tray icon)",
    },
    "settings_reset_position": {"zh": "下次显示时回到屏幕顶部中央", "en": "Back to top-center of the screen on next show"},
    "settings_save": {"zh": "保存设置", "en": "Save Settings"},
    "settings_defaults": {"zh": "恢复默认", "en": "Restore Defaults"},
    # ---- 悬浮窗 ----
    "overlay_edit": {"zh": "编辑", "en": "Edit"},
    "overlay_edit_tooltip": {"zh": "返回流程编辑器", "en": "Back to the build editor"},
    "overlay_hide": {"zh": "隐藏", "en": "Hide"},
    "overlay_hide_tooltip": {"zh": "隐藏悬浮窗，可按全局快捷键重新显示", "en": "Hide the overlay; press the global hotkey to show it again"},
    "overlay_switch_tooltip": {"zh": "选择流程库中的其他流程", "en": "Pick another build from the library"},
    "overlay_drag_tooltip": {"zh": "拖动移动悬浮窗位置", "en": "Drag to move the overlay"},
    "popup_search_placeholder": {"zh": "搜索流程（支持拼音）…", "en": "Search builds (pinyin supported)…"},
    "overlay_skipped_suffix": {"zh": "  ·  已省略前{n}步", "en": "  ·  {n} skipped"},
    "tooltip_age": {"zh": "时代：{age}", "en": "Age: {age}"},
    "tooltip_new_villager": {"zh": "TC 新补农民 → {res}", "en": "New TC vills → {res}"},
    "tooltip_buildings": {"zh": "建筑", "en": "Buildings"},
    "tooltip_units": {"zh": "单位", "en": "Units"},
    "tooltip_section_line": {"zh": "{label}：{items}", "en": "{label}: {items}"},
    "tooltip_count_name": {"zh": "{n}{name}", "en": "{n} {name}"},
    "list_separator": {"zh": "、", "en": ", "},
    "tooltip_phase_add": {"zh": "（本阶段补{n}）", "en": " (+{n})"},
    "tooltip_vills_added": {"zh": "本阶段新补 {n} 农", "en": "{n} new vills this phase"},
    "tooltip_vills_added_to": {"zh": "本阶段新补 {n} 农 → {res}", "en": "{n} new vills this phase → {res}"},
    "compact_time": {"zh": "{time}  ·  {n}农", "en": "{time}  ·  {n} vills"},
    "compact_none": {"zh": "无", "en": "None"},
    "icon_marked_tooltip": {"zh": "TC 新补农民默认去采{name}", "en": "New TC vills gather {name} by default"},
    # ---- 关于 / 崩溃 ----
    "about_line_1": {
        "zh": "1. 新建流程后添加节点，填写肉、木、金、石农民数；所有修改自动保存，无需手动点保存。\n"
        "   农民数=四项资源之和（不可编辑），时间按产农耗时自动换算，也可手动修改。",
        "en": "1. Create a build, add nodes, and fill in food/wood/gold/stone villager counts. "
        "Changes autosave — no manual save needed.\n"
        "   The villager count is the sum of the four resources (read-only); time converts via TC production, or edit it manually.",
    },
    "about_line_2": {
        "zh": "2. 点击节点内的肉/木/金/石图标可标记「TC新补农民默认去采该资源」，悬浮窗会显示金色标记。",
        "en": "2. Click a node's food/wood/gold/stone icon to mark the default resource for new TC villagers; the overlay shows a golden marker.",
    },
    "about_line_3": {
        "zh": "3. 每个节点可配置军事建筑与军事单位数量，后续节点自动累计补充；悬浮窗按 资源→建筑→单位→备注 的顺序展示。",
        "en": "3. Each node can configure military buildings and units; later nodes accumulate automatically. The overlay shows resources → buildings → units → notes.",
    },
    "about_line_4": {
        "zh": "4. 每个流程独立保存为.aoe4flow文件，可导入、导出和复制，导出后仍在列表保留。",
        "en": "4. Each build is saved as its own .aoe4flow file; import, export and duplicate freely — exports stay in the library.",
    },
    "about_line_5": {
        "zh": "5. 主页面与悬浮窗的显隐互不影响：一个快捷键只显隐主页面，另一个只显隐悬浮窗。",
        "en": "5. The main window and the overlay toggle independently: one hotkey each.",
    },
    "about_line_6": {
        "zh": "6. 游戏中按 {overlay} 显隐悬浮窗；按 {main} 显隐主页面；按 {advance} 省略首个节点，按 {undo} 撤销省略。",
        "en": "6. In game: {overlay} toggles the overlay; {main} toggles the main window; {advance} skips the first node; {undo} undoes the skip.",
    },
    "about_footer": {
        "zh": "本程序只展示玩家自行记录的流程，不读取或修改游戏数据。",
        "en": "This app only displays player-recorded builds; it never reads or modifies game data.",
    },
    "msg_crash_title": {"zh": "程序错误 - AoE4 流程助手 v{version}", "en": "Application Error - AoE4 Flow Helper v{version}"},
    "msg_crash_text": {
        "zh": "程序遇到未处理的错误：\n{error}\n\n详细信息已写入 crash.log。",
        "en": "The app hit an unhandled error:\n{error}\n\nDetails were written to crash.log.",
    },
}

# 枚举的英文显示名（存储值保持中文/键名不变，仅显示层映射）
AGE_DISPLAY = {
    "dark": "Dark Age",
    "feudal": "Feudal Age",
    "castle": "Castle Age",
    "imperial": "Imperial Age",
}
RESOURCE_DISPLAY = {
    "food": "Food",
    "wood": "Wood",
    "gold": "Gold",
    "stone": "Stone",
    "build": "Build",
}
BUILDING_DISPLAY = {
    "barracks": "Barracks",
    "archery_range": "Archery Range",
    "stable": "Stable",
    "siege_workshop": "Siege Workshop",
}
UNIT_DISPLAY = {
    "spearman": "Spearman",
    "man_at_arms": "Man-at-Arms",
    "archer": "Archer",
    "horseman": "Horseman",
    "knight": "Knight",
    "crossbowman": "Crossbowman",
    "battering_ram": "Battering Ram",
}
ECO_UNIT_DISPLAY = {
    "imperial_official": "Imperial Official",
    "imperial_official_elite": "Elite Imperial Official",
    "prelate": "Prelate",
    "scholar": "Scholar",
    "fulani_cattle": "Fulani Cattle",
    "highland_cattle": "Highland Cattle",
    "mounted_villager": "Mounted Villager",
    "emissary": "Emissary",
    "gilded_villager": "Gilded Villager",
    "jeanne_peasant": "Jeanne's Peasant",
    "venetian_trader": "Venetian Trader",
    "worker_elephant": "Worker Elephant",
}
# 策略 / 难度按中文存储值映射英文显示名；未知值原样返回（用户自定义）
STRATEGY_DISPLAY = {
    "标准上本": "Standard Age-up",
    "经济优先": "Economy First",
    "快攻压制": "Early Aggression",
    "稳健防守": "Solid Defense",
    "针对性调配": "Targeted Adjustments",
    "自定义": "Custom",
    "灵活应对": "Flexible Response",
}
DIFFICULTY_DISPLAY = {
    "入门": "Beginner",
    "进阶": "Intermediate",
    "熟练": "Advanced",
    "高手": "Expert",
}

_current_language = "zh"


def configure(settings: dict) -> None:
    """App/EditorWindow 启动最早期调用：从仓库读出的 settings 里恢复当前语言。"""
    global _current_language
    language = str(settings.get("language") or "zh")
    _current_language = language if language in SUPPORTED_LANGUAGES else "zh"


def current_language() -> str:
    return _current_language


def set_language(lang: str) -> None:
    """切换语言：改内存 + 现开一个 FlowRepository 写回 settings.json（不缓存实例）。"""
    global _current_language
    normalized = lang if lang in SUPPORTED_LANGUAGES else "zh"
    _current_language = normalized
    from .storage import FlowRepository

    repository = FlowRepository()
    settings = repository.load_settings()
    settings["language"] = normalized
    repository.save_settings(settings)


def tr(key: str, **fmt) -> str:
    """返回当前语言的文案；未命中的 key 直接返回 key 本身，方便发现遗漏。"""
    entry = STRINGS.get(key)
    if entry is None:
        return key
    text = entry.get(_current_language)
    if text is None:
        text = entry.get("zh", key)
    if fmt:
        try:
            return text.format(**fmt)
        except (KeyError, IndexError, ValueError):
            return text
    return text


def _keyed_display(name_map: dict[str, str], display_map: dict[str, str], key: str) -> str:
    if _current_language == "en":
        text = display_map.get(key)
        if text is not None:
            return text
    return name_map.get(key, key)


def tr_age(key: str) -> str:
    return _keyed_display(AGE_NAMES, AGE_DISPLAY, key)


def tr_resource(key: str) -> str:
    return _keyed_display(RESOURCE_NAMES, RESOURCE_DISPLAY, key)


def tr_building(key: str) -> str:
    return _keyed_display(BUILDING_NAMES, BUILDING_DISPLAY, key)


def tr_unit(key: str) -> str:
    return _keyed_display(UNIT_NAMES, UNIT_DISPLAY, key)


def tr_eco_unit(key: str) -> str:
    return _keyed_display(ECO_UNIT_NAMES, ECO_UNIT_DISPLAY, key)


def tr_strategy(value: str) -> str:
    """策略显示名：存储值本身即中文，en 时查表，未知名原样返回。"""
    if _current_language == "en":
        return STRATEGY_DISPLAY.get(value, value)
    return value


def tr_difficulty(value: str) -> str:
    if _current_language == "en":
        return DIFFICULTY_DISPLAY.get(value, value)
    return value


def strategy_storage(text: str) -> str:
    """把显示名映射回中文存储值；未知文本（用户自定义）原样返回。"""
    if _current_language == "en":
        for value, display in STRATEGY_DISPLAY.items():
            if text == display:
                return value
    return text


def difficulty_storage(text: str) -> str:
    if _current_language == "en":
        for value, display in DIFFICULTY_DISPLAY.items():
            if text == display:
                return value
    return text
