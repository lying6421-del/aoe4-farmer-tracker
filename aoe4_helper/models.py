from __future__ import annotations

import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

RESOURCE_KEYS = ("food", "wood", "gold", "stone")
RESOURCE_NAMES = {
    "food": "食物",
    "wood": "木材",
    "gold": "黄金",
    "stone": "石头",
    "build": "建造",
}
BUILDING_KEYS = ("barracks", "archery_range", "stable", "siege_workshop")
BUILDING_NAMES = {
    "barracks": "兵营",
    "archery_range": "靶场",
    "stable": "马厩",
    "siege_workshop": "攻城武器厂",
}
BUILDING_ICON_FILES = {
    "barracks": "barracks.png",
    "archery_range": "archery-range.png",
    "stable": "stable.png",
    "siege_workshop": "siege-workshop.png",
}
UNIT_KEYS = ("spearman", "man_at_arms", "archer", "horseman", "knight", "crossbowman", "battering_ram")
UNIT_NAMES = {
    "spearman": "长矛兵",
    "man_at_arms": "重甲步兵",
    "archer": "步弓手",
    "horseman": "骑手",
    "knight": "骑士",
    "crossbowman": "弩手",
    "battering_ram": "冲车",
}
UNIT_ICON_FILES = {
    "spearman": "spearman.png",
    "man_at_arms": "man-at-arms.png",
    "archer": "archer.png",
    "horseman": "horseman.png",
    "knight": "knight.png",
    "crossbowman": "crossbowman.png",
    "battering_ram": "battering-ram.png",
}

# 特色经济单位（图标与游戏一致，来自 data.aoe4world.com）
# 注：富拉尼牛官方无独立单位图标，使用游戏内「大牧场」图标（牛图）
ECO_UNIT_KEYS = (
    "imperial_official", "imperial_official_elite", "prelate", "scholar",
    "fulani_cattle", "highland_cattle", "mounted_villager", "emissary",
    "gilded_villager", "jeanne_peasant", "venetian_trader", "worker_elephant",
)
ECO_UNIT_NAMES = {
    "imperial_official": "朝廷命官",
    "imperial_official_elite": "强化朝廷命官",
    "prelate": "高级教士",
    "scholar": "学者",
    "fulani_cattle": "富拉尼牛",
    "highland_cattle": "高地牛",
    "mounted_villager": "骑马村民",
    "emissary": "使者",
    "gilded_villager": "镀金村民",
    "jeanne_peasant": "圣女贞德",
    "venetian_trader": "威尼斯商人",
    "worker_elephant": "工作大象",
}
ECO_UNIT_ICON_FILES = {key: f"{key.replace('_', '-')}.png" for key in ECO_UNIT_KEYS}

# 时代标签（方案 A｜原作风格）：暗土棕 → 暗禾草绿 → 冷岩灰 → 古铜金
AGE_KEYS = ("dark", "feudal", "castle", "imperial")
AGE_NAMES = {
    "dark": "黑暗时代",
    "feudal": "封建时代",
    "castle": "城堡时代",
    "imperial": "帝王时代",
}
AGE_COLORS = {
    "dark": "#503828",
    "feudal": "#476B37",
    "castle": "#546068",
    "imperial": "#967838",
}

# 文明及变体文明（parent 为所属基础文明名），eco 列出该文明可用的特色经济单位
CIVILIZATION_DATA: tuple[tuple[str, str | None, tuple[str, ...]], ...] = (
    ("中国", None, ("imperial_official",)),
    ("神圣罗马帝国", None, ("prelate",)),
    ("德里苏丹国", None, ("scholar",)),
    ("罗斯", None, ()),
    ("英格兰", None, ()),
    ("法兰西", None, ()),
    ("黑衣大食", None, ()),
    ("蒙古", None, ()),
    ("马里", None, ("fulani_cattle",)),
    ("奥斯曼", None, ()),
    ("拜占庭", None, ()),
    ("日本", None, ()),
    ("苏格兰", None, ("highland_cattle",)),
    ("维京", None, ()),
    ("金朝", None, ("mounted_villager", "emissary")),
    ("朱子遗训", "中国", ("imperial_official_elite",)),
    ("龙之骑士团", "神圣罗马帝国", ("gilded_villager",)),
    ("圣女贞德", "法兰西", ("jeanne_peasant",)),
    ("圣殿骑士团", "法兰西", ("venetian_trader",)),
    ("阿尤布王朝", "黑衣大食", ()),
    ("兰开斯特家族", "英格兰", ()),
    ("图格鲁克王朝", "德里苏丹国", ("worker_elephant",)),
    ("金帐汗国", "蒙古", ()),
    ("战国大名", "日本", ()),
    ("马其顿王朝", "拜占庭", ()),
)
BASE_CIVILIZATIONS = tuple(name for name, parent, _ in CIVILIZATION_DATA if parent is None)
VARIANT_CIVILIZATIONS = tuple(name for name, parent, _ in CIVILIZATION_DATA if parent is not None)
ALL_CIVILIZATIONS = tuple(name for name, _, _ in CIVILIZATION_DATA)


# 旧版本流程里出现过的文明写法，映射到新名称（只影响特色经济单位匹配，不改用户数据）
CIVILIZATION_ALIASES = {
    "阿拔斯王朝": "黑衣大食",
    "朱熹遗产": "朱子遗训",
    "阿尤布": "阿尤布王朝",
}


def eco_units_for_civ(civilization: str) -> tuple[str, ...]:
    """返回该文明可用的特色经济单位键；未知文明返回空。"""
    name = CIVILIZATION_ALIASES.get(civilization, civilization)
    for civ_name, _parent, eco_units in CIVILIZATION_DATA:
        if civ_name == name:
            return eco_units
    return ()



def count_delta(previous: dict[str, int], current: dict[str, int], keys: tuple[str, ...]) -> dict[str, int]:
    """返回 current 相对 previous 的数量增量（只保留非零项）。"""
    delta: dict[str, int] = {}
    for key in keys:
        change = int(current.get(key, 0)) - int(previous.get(key, 0))
        if change:
            delta[key] = change
    return delta


def new_id() -> str:
    return uuid.uuid4().hex[:16]


def now_text() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def clamp_int(value: Any, minimum: int, maximum: int, default: int = 0) -> int:
    try:
        return max(minimum, min(maximum, int(value)))
    except (TypeError, ValueError):
        return default


def parse_time(text: str) -> int:
    value = text.strip()
    if not value:
        raise ValueError("时间不能为空")
    if not re.fullmatch(r"\d+(?::\d{1,2}){0,2}", value):
        raise ValueError("请使用 mm:ss，例如 03:20")
    parts = [int(part) for part in value.split(":")]
    if any(part > 59 for part in parts[1:]):
        raise ValueError("秒数必须小于 60")
    if len(parts) == 1:
        return parts[0]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    return parts[0] * 3600 + parts[1] * 60 + parts[2]


def format_time(seconds: int) -> str:
    seconds = max(0, int(seconds))
    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def parse_allocation(text: str) -> tuple[int, int, int, int]:
    value = text.strip()
    if re.fullmatch(r"\d{4}", value):
        return tuple(int(char) for char in value)  # type: ignore[return-value]
    parts = [part for part in re.split(r"[,，/、\-\s]+", value) if part]
    if len(parts) != 4 or any(not part.isdigit() for part in parts):
        raise ValueError("请输入四位编码（如 3012）或 3/0/1/2")
    values = tuple(int(part) for part in parts)
    if any(value > 99 for value in values):
        raise ValueError("单项农民数不能超过 99")
    return values  # type: ignore[return-value]


@dataclass
class BuildNode:
    title: str = "开局调配"
    time_seconds: int = 0
    villager_count: int = 6
    food: int = 6
    wood: int = 0
    gold: int = 0
    stone: int = 0
    note: str = ""
    new_villager_resource: str = ""
    age: str = "dark"
    buildings: dict[str, int] = field(default_factory=dict)
    units: dict[str, int] = field(default_factory=dict)
    eco_units: dict[str, int] = field(default_factory=dict)
    # v1.9：建造农民数（敲地标/施工的农民，从采集分配中抽调），编码第五位
    build: int = 0
    id: str = field(default_factory=new_id)

    @property
    def total(self) -> int:
        # v1.12：建造农民与资源一样计入总数（同步产农耗时与农民数展示）
        return self.food + self.wood + self.gold + self.stone + self.build

    @property
    def building_counts(self) -> dict[str, int]:
        return {key: self.buildings.get(key, 0) for key in BUILDING_KEYS}

    @property
    def has_buildings(self) -> bool:
        return any(self.buildings.get(key, 0) > 0 for key in BUILDING_KEYS)

    @property
    def unit_counts(self) -> dict[str, int]:
        return {key: self.units.get(key, 0) for key in UNIT_KEYS}

    @property
    def has_units(self) -> bool:
        return any(self.units.get(key, 0) > 0 for key in UNIT_KEYS)

    @property
    def eco_unit_counts(self) -> dict[str, int]:
        return {key: self.eco_units.get(key, 0) for key in ECO_UNIT_KEYS}

    @property
    def has_eco_units(self) -> bool:
        return any(self.eco_units.get(key, 0) > 0 for key in ECO_UNIT_KEYS)

    @property
    def has_new_villager_marker(self) -> bool:
        return self.new_villager_resource in RESOURCE_KEYS

    def new_villager_resource_name(self) -> str:
        return RESOURCE_NAMES.get(self.new_villager_resource, "")

    @property
    def code(self) -> str:
        # v1.12：建造为 0 时编码恢复四位（不显示第五位）
        values = (*self.allocation, self.build) if self.build > 0 else self.allocation
        if all(value <= 9 for value in values):
            return "".join(str(value) for value in values)
        return "/".join(str(value) for value in values)

    @property
    def allocation(self) -> tuple[int, int, int, int]:
        return self.food, self.wood, self.gold, self.stone

    def set_allocation(self, text: str) -> None:
        self.food, self.wood, self.gold, self.stone = parse_allocation(text)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "time_seconds": self.time_seconds,
            "villager_count": self.villager_count,
            "food": self.food,
            "wood": self.wood,
            "gold": self.gold,
            "stone": self.stone,
            "note": self.note,
            "new_villager_resource": self.new_villager_resource,
            "age": self.age,
            "buildings": {key: value for key, value in self.building_counts.items() if value > 0},
            "units": {key: value for key, value in self.unit_counts.items() if value > 0},
            "eco_units": {key: value for key, value in self.eco_unit_counts.items() if value > 0},
            "build": self.build,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "BuildNode":
        buildings_raw = data.get("buildings", {})
        buildings: dict[str, int] = {}
        if isinstance(buildings_raw, dict):
            for key in BUILDING_KEYS:
                value = clamp_int(buildings_raw.get(key), 0, 99, 0)
                if value > 0:
                    buildings[key] = value
        units_raw = data.get("units", {})
        units: dict[str, int] = {}
        if isinstance(units_raw, dict):
            for key in UNIT_KEYS:
                value = clamp_int(units_raw.get(key), 0, 999, 0)
                if value > 0:
                    units[key] = value
        eco_raw = data.get("eco_units", {})
        eco_units: dict[str, int] = {}
        if isinstance(eco_raw, dict):
            for key in ECO_UNIT_KEYS:
                value = clamp_int(eco_raw.get(key), 0, 999, 0)
                if value > 0:
                    eco_units[key] = value
        new_villager_resource = str(data.get("new_villager_resource") or "")
        if new_villager_resource not in RESOURCE_KEYS:
            new_villager_resource = ""
        age = str(data.get("age") or "")
        if age not in AGE_KEYS:
            age = "dark"
        node = cls(
            id=str(data.get("id") or new_id()),
            title=str(data.get("title") or "未命名节点")[:80],
            time_seconds=clamp_int(data.get("time_seconds"), 0, 359999, 0),
            villager_count=clamp_int(data.get("villager_count"), 0, 999, 6),
            food=clamp_int(data.get("food"), 0, 99, 0),
            wood=clamp_int(data.get("wood"), 0, 99, 0),
            gold=clamp_int(data.get("gold"), 0, 99, 0),
            stone=clamp_int(data.get("stone"), 0, 99, 0),
            note=str(data.get("note") or "")[:1000],
            new_villager_resource=new_villager_resource,
            age=age,
            buildings=buildings,
            units=units,
            eco_units=eco_units,
            build=clamp_int(data.get("build"), 0, 99, 0),
        )
        # v1.4：农民数是四项资源之和的派生值，加载时归一化
        node.villager_count = node.total
        return node


@dataclass
class BuildFlow:
    name: str = "新建流程"
    civilization: str = "通用"
    strategy: str = "标准上本"
    difficulty: str = "入门"
    description: str = ""
    version_date: str = ""
    timing_mode: str = "time"
    starting_villagers: int = 6
    tc_seconds: int = 20
    nodes: list[BuildNode] = field(default_factory=list)
    id: str = field(default_factory=new_id)
    created_at: str = field(default_factory=now_text)
    updated_at: str = field(default_factory=now_text)

    def sync_node(self, node: BuildNode, source: str) -> None:
        self.tc_seconds = max(1, self.tc_seconds)
        if source == "time":
            produced = round(node.time_seconds / self.tc_seconds)
            node.villager_count = self.starting_villagers + max(0, produced)
        else:
            produced = max(0, node.villager_count - self.starting_villagers)
            node.time_seconds = produced * self.tc_seconds

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": 6,
            "kind": "aoe4-build-order",
            "id": self.id,
            "name": self.name,
            "civilization": self.civilization,
            "strategy": self.strategy,
            "difficulty": self.difficulty,
            "description": self.description,
            "version_date": self.version_date,
            "timing_mode": self.timing_mode,
            "starting_villagers": self.starting_villagers,
            "tc_seconds": self.tc_seconds,
            "nodes": [node.to_dict() for node in self.nodes],
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "BuildFlow":
        nodes = data.get("nodes", [])
        if not isinstance(nodes, list):
            nodes = []
        parsed = [BuildNode.from_dict(item) for item in nodes if isinstance(item, dict)]
        schema_version = clamp_int(data.get("schema_version"), 0, 99, 1)
        if schema_version < 4:
            # 旧版把“新补农民去向”存在流程级，迁移到产农数增加的节点上；
            # 这里必须用文件里的原始产农数比较（from_dict 已把它归一化为资源之和）
            raw_counts = [
                clamp_int(item.get("villager_count"), 0, 999, 0) if isinstance(item, dict) else 0
                for item in nodes
            ]
            legacy = str(data.get("new_villager_resource") or "")
            if legacy not in RESOURCE_KEYS:
                legacy = "food"
            for index, node in enumerate(parsed):
                if index and raw_counts[index] > raw_counts[index - 1] and not node.new_villager_resource:
                    node.new_villager_resource = legacy
        return cls(
            id=str(data.get("id") or new_id()),
            name=str(data.get("name") or "未命名流程")[:120],
            civilization=str(data.get("civilization") or "通用")[:60],
            strategy=str(data.get("strategy") or "自定义")[:60],
            difficulty=str(data.get("difficulty") or "入门")[:30],
            description=str(data.get("description") or "")[:2000],
            version_date=str(data.get("version_date") or "")[:10],
            timing_mode="villagers" if data.get("timing_mode") == "villagers" else "time",
            starting_villagers=clamp_int(data.get("starting_villagers"), 0, 99, 6),
            tc_seconds=clamp_int(data.get("tc_seconds"), 1, 120, 20),
            nodes=parsed,
            created_at=str(data.get("created_at") or now_text()),
            updated_at=str(data.get("updated_at") or now_text()),
        )

    @classmethod
    def blank(cls) -> "BuildFlow":
        return cls(nodes=[BuildNode()])

    @classmethod
    def byzantine_sample(cls) -> "BuildFlow":
        flow = cls(
            name="拜占庭 · 2农石公式化上本",
            civilization="拜占庭",
            strategy="标准上本",
            difficulty="入门",
            description="参考流程：3012 → 8012 → 8222 → 8622。默认 TC 不断农，采集农民不含敲地标等临时调配。",
            nodes=[
                BuildNode("开局调配", 0, 6, 3, 0, 1, 2, "3农食物、1农黄金、2农石头"),
                BuildNode("持续补农", 100, 11, 8, 0, 1, 2, "新产农民优先补食物", new_villager_resource="food"),
                BuildNode("上本调配", 160, 14, 8, 2, 2, 2, "4农敲地标；上本过程补2农伐木", new_villager_resource="wood"),
                BuildNode("二本后调整", 240, 18, 8, 6, 2, 2, "保证上本时有150木材；补2个马厩1个靶场出兵", new_villager_resource="wood", age="feudal", buildings={"stable": 2, "archery_range": 1}, units={"knight": 4}),
            ],
        )
        return flow

    @classmethod
    def zero_stone_sample(cls) -> "BuildFlow":
        return cls(
            name="拜占庭 · 0农石常规上本",
            civilization="拜占庭",
            strategy="灵活应对",
            difficulty="进阶",
            description="常规节奏上本，后续视情况补采石。适合无塔爆或需要快速出兵的对局。",
            nodes=[
                BuildNode("常规开局", 0, 6, 6, 0, 0, 0, "开局农民集中采集食物"),
                BuildNode("上二本", 120, 12, 6, 4, 2, 0, "保持TC产农，准备400食物与200黄金", new_villager_resource="wood"),
                BuildNode("视情况采石", 240, 18, 8, 7, 2, 1, "根据对手动作决定是否补石头与水池", new_villager_resource="stone", age="feudal"),
            ],
        )
