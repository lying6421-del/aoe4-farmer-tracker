from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

from .models import BuildFlow, new_id, now_text

DEFAULT_SETTINGS: dict[str, Any] = {
    "language": "zh",
    "close_to_tray": False,
    "hotkey": "ctrl+f10",
    "hotkey_advance": "ctrl+f11",
    "hotkey_undo": "ctrl+f12",
    "main_window_shortcut": "ctrl+f9",
    "overlay_opacity": 0.94,
    "overlay_scale": 1.0,
    "overlay_x": None,
    "overlay_y": 24,
    "overlay_locked": False,
    "overlay_click_through": False,
    "last_flow_id": None,
}


def normalize_hotkey(sequence: str) -> str:
    """统一快捷键写法，便于 keyboard 库识别（如 F6 → f6、Ctrl+F9 → ctrl+f9）。"""
    value = str(sequence or "").strip().lower().replace(" ", "")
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


def default_data_root() -> Path:
    override = os.environ.get("AOE4_FLOW_HOME")
    if override:
        return Path(override)
    base = os.environ.get("LOCALAPPDATA")
    if base:
        return Path(base) / "AoE4FlowHelper"
    return Path.home() / ".aoe4flowhelper"


def _atomic_json_write(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temp_name = tempfile.mkstemp(prefix=path.stem + "-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            json.dump(data, stream, ensure_ascii=False, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, path)
    except Exception:
        try:
            os.unlink(temp_name)
        except OSError:
            pass
        raise


class FlowRepository:
    def __init__(self, root: Path | None = None) -> None:
        self.root = Path(root) if root else default_data_root()
        self.flows_dir = self.root / "flows"
        self.settings_path = self.root / "settings.json"
        self.flows_dir.mkdir(parents=True, exist_ok=True)

    def flow_path(self, flow: BuildFlow) -> Path:
        return self.flows_dir / f"{flow.id}.aoe4flow"

    def list_flows(self) -> list[BuildFlow]:
        flows: list[BuildFlow] = []
        seen_ids: set[str] = set()
        for path in self.flows_dir.glob("*.aoe4flow"):
            try:
                with path.open("r", encoding="utf-8") as stream:
                    flow = BuildFlow.from_dict(json.load(stream))
            except (OSError, ValueError, TypeError, json.JSONDecodeError):
                continue
            if flow.id in seen_ids:
                continue
            seen_ids.add(flow.id)
            flows.append(flow)
        return sorted(flows, key=lambda flow: flow.updated_at, reverse=True)

    def save_flow(self, flow: BuildFlow) -> Path:
        flow.updated_at = now_text()
        path = self.flow_path(flow)
        _atomic_json_write(path, flow.to_dict())
        return path

    def delete_flow(self, flow: BuildFlow) -> None:
        path = self.flow_path(flow)
        if path.exists():
            path.unlink()

    def duplicate_flow(self, flow: BuildFlow) -> BuildFlow:
        data = flow.to_dict()
        data["id"] = new_id()
        data["name"] = f"{flow.name} · 副本"
        data["created_at"] = now_text()
        data["updated_at"] = data["created_at"]
        duplicate = BuildFlow.from_dict(data)
        self.save_flow(duplicate)
        return duplicate

    def import_flow(self, source: Path) -> BuildFlow:
        with Path(source).open("r", encoding="utf-8") as stream:
            data = json.load(stream)
        if not isinstance(data, dict):
            raise ValueError("流程文件格式不正确")
        flow = BuildFlow.from_dict(data)
        if (self.flows_dir / f"{flow.id}.aoe4flow").exists():
            flow.id = new_id()
        flow.name = f"{flow.name} · 导入"
        self.save_flow(flow)
        return flow

    def export_flow(self, flow: BuildFlow, target: Path) -> None:
        _atomic_json_write(Path(target), flow.to_dict())

    def load_settings(self) -> dict[str, Any]:
        settings = dict(DEFAULT_SETTINGS)
        loaded: dict[str, Any] = {}
        try:
            with self.settings_path.open("r", encoding="utf-8") as stream:
                data = json.load(stream)
            if isinstance(data, dict):
                loaded = data
                settings.update(loaded)
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            pass
        # v1.3：原来的「进入弹窗模式」快捷键改为「显示 / 隐藏主页面」，沿用用户已设置的按键。
        if "main_window_shortcut" not in loaded and loaded.get("overlay_mode_shortcut"):
            settings["main_window_shortcut"] = normalize_hotkey(str(loaded["overlay_mode_shortcut"]))
        settings.pop("overlay_mode_shortcut", None)
        settings["overlay_opacity"] = max(0.4, min(1.0, float(settings["overlay_opacity"])))
        settings["overlay_scale"] = max(0.75, min(1.5, float(settings["overlay_scale"])))
        settings["overlay_y"] = max(0, int(settings.get("overlay_y") or 0))
        settings["main_window_shortcut"] = normalize_hotkey(settings.get("main_window_shortcut", ""))
        return settings

    def save_settings(self, settings: dict[str, Any]) -> None:
        _atomic_json_write(self.settings_path, settings)
