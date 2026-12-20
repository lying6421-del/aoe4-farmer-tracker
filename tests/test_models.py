from aoe4_helper.models import (
    BuildFlow,
    BuildNode,
    count_delta,
    format_time,
    parse_allocation,
    parse_time,
)
from aoe4_helper.hotkey import qt_sequence_to_keyboard


def test_hotkey_sequence_conversion():
    assert qt_sequence_to_keyboard("Ctrl+F10") == "ctrl+f10"
    assert qt_sequence_to_keyboard("Ctrl+Shift+F9") == "ctrl+shift+f9"


def test_time_formats_and_validation():
    assert parse_time("03:20") == 200
    assert parse_time("1:02:03") == 3723
    assert parse_time("90") == 90
    assert format_time(200) == "03:20"
    assert format_time(3723) == "1:02:03"


def test_allocation_code():
    assert parse_allocation("3012") == (3, 0, 1, 2)
    assert parse_allocation("10/2/3/4") == (10, 2, 3, 4)
    node = BuildNode(food=3, wood=0, gold=1, stone=2)
    assert node.code == "3012"
    assert node.total == 6
    node.set_allocation("8/0/2/2")
    assert node.code == "8022"
    # v1.12：建造>0 时占编码第五位，且与资源一样计入农民总数
    node = BuildNode(food=3, wood=0, gold=1, stone=2, build=4)
    assert node.code == "30124"
    assert node.total == 10
    node.build = 10
    assert node.code == "3/0/1/2/10"
    # 建造归 0：编码恢复四位
    node.build = 0
    assert node.code == "3012"


def test_build_field_roundtrip():
    node = BuildNode(food=3, wood=0, gold=1, stone=2, build=4)
    data = node.to_dict()
    assert data["build"] == 4
    assert BuildNode.from_dict(data).build == 4
    # 旧文件（无 build 字段）默认为 0
    assert BuildNode.from_dict({"food": 3, "wood": 0, "gold": 1, "stone": 2}).build == 0
    # 越界值被钳制
    assert BuildNode.from_dict({"build": 999}).build == 99


def test_villager_count_normalizes_to_resource_sum():
    node = BuildNode.from_dict({"food": 5, "wood": 3, "gold": 1, "stone": 0, "villager_count": 99})
    assert node.villager_count == 9


def test_tc_sync_uses_default_continuous_production():
    flow = BuildFlow(starting_villagers=6, tc_seconds=20)
    node = BuildNode(time_seconds=100, villager_count=6)
    flow.sync_node(node, "time")
    assert node.villager_count == 11
    node.villager_count = 18
    flow.sync_node(node, "villagers")
    assert node.time_seconds == 240


def test_flow_round_trip():
    flow = BuildFlow.byzantine_sample()
    restored = BuildFlow.from_dict(flow.to_dict())
    assert restored.name == flow.name
    assert len(restored.nodes) == 4
    assert restored.nodes[0].code == "3012"
    assert restored.nodes[2].note == flow.nodes[2].note


def test_buildings_round_trip():
    node = BuildNode(buildings={"stable": 2, "archery_range": 1})
    assert node.has_buildings
    assert node.building_counts == {"barracks": 0, "archery_range": 1, "stable": 2, "siege_workshop": 0}
    data = node.to_dict()
    assert data["buildings"] == {"stable": 2, "archery_range": 1}
    restored = BuildNode.from_dict(data)
    assert restored.buildings == {"stable": 2, "archery_range": 1}
    assert restored.has_buildings
    legacy = BuildNode.from_dict({"title": "旧版节点"})
    assert legacy.buildings == {}
    assert not legacy.has_buildings


def test_node_new_villager_marker():
    node = BuildNode(new_villager_resource="wood")
    assert node.has_new_villager_marker
    assert node.new_villager_resource_name() == "木材"
    restored = BuildNode.from_dict(node.to_dict())
    assert restored.new_villager_resource == "wood"
    # 旧节点没有该字段时视为未标记
    legacy = BuildNode.from_dict({"title": "旧版节点"})
    assert legacy.new_villager_resource == ""
    assert not legacy.has_new_villager_marker
    # 非法值被清空
    assert BuildNode.from_dict({"new_villager_resource": "stone2"}).new_villager_resource == ""


def test_legacy_flow_resource_migrates_to_nodes():
    legacy_data = {
        "schema_version": 3,
        "name": "旧版流程",
        "new_villager_resource": "wood",
        "starting_villagers": 6,
        "tc_seconds": 20,
        "nodes": [
            {"time_seconds": 0, "villager_count": 6},
            {"time_seconds": 100, "villager_count": 11},
            {"time_seconds": 160, "villager_count": 11},
        ],
    }
    flow = BuildFlow.from_dict(legacy_data)
    assert flow.nodes[0].new_villager_resource == ""
    assert flow.nodes[1].new_villager_resource == "wood"
    assert flow.nodes[2].new_villager_resource == ""
    # 新版本保存后不再写入流程级字段
    assert "new_villager_resource" not in flow.to_dict()


def test_units_round_trip():
    node = BuildNode(units={"knight": 4, "spearman": 6})
    assert node.has_units
    assert node.unit_counts["knight"] == 4
    assert node.unit_counts["archer"] == 0
    data = node.to_dict()
    assert data["units"] == {"knight": 4, "spearman": 6}
    restored = BuildNode.from_dict(data)
    assert restored.units == {"knight": 4, "spearman": 6}
    legacy = BuildNode.from_dict({"title": "旧版节点"})
    assert legacy.units == {}
    assert not legacy.has_units


def test_time_is_derived_from_villager_count_and_production_time():
    flow = BuildFlow(starting_villagers=6, tc_seconds=20)
    node = BuildNode(villager_count=16)
    flow.sync_node(node, "villagers")
    assert node.time_seconds == 200
    assert format_time(node.time_seconds) == "03:20"


def test_count_delta_for_buildings_and_units():
    previous = {"stable": 1, "barracks": 1}
    current = {"stable": 3}
    assert count_delta(previous, current, ("stable", "barracks")) == {"stable": 2, "barracks": -1}
    assert count_delta(previous, previous, ("stable", "barracks")) == {}


def test_legacy_overlay_mode_shortcut_migrates_to_main_window(tmp_path):
    import json

    from aoe4_helper.storage import FlowRepository

    repository = FlowRepository(tmp_path)
    repository.settings_path.write_text(
        json.dumps({"overlay_mode_shortcut": "F6", "hotkey": "f5"}),
        encoding="utf-8",
    )
    settings = repository.load_settings()
    assert settings["main_window_shortcut"] == "f6"
    assert "overlay_mode_shortcut" not in settings


def test_eco_units_roundtrip_and_civ_binding():
    from aoe4_helper.models import (
        ALL_CIVILIZATIONS,
        BASE_CIVILIZATIONS,
        ECO_UNIT_KEYS,
        UNIT_KEYS,
        VARIANT_CIVILIZATIONS,
        eco_units_for_civ,
    )

    # 重甲步兵已加入军事单位
    assert "man_at_arms" in UNIT_KEYS

    # 25 个文明：15 基础 + 10 变体
    assert len(BASE_CIVILIZATIONS) == 15
    assert len(VARIANT_CIVILIZATIONS) == 10
    assert len(ALL_CIVILIZATIONS) == 25

    # 文明与特色经济单位绑定（与表格一致）
    assert eco_units_for_civ("中国") == ("imperial_official",)
    assert eco_units_for_civ("神圣罗马帝国") == ("prelate",)
    assert eco_units_for_civ("德里苏丹国") == ("scholar",)
    assert eco_units_for_civ("马里") == ("fulani_cattle",)
    assert eco_units_for_civ("苏格兰") == ("highland_cattle",)
    assert eco_units_for_civ("金朝") == ("mounted_villager", "emissary")
    assert eco_units_for_civ("朱子遗训") == ("imperial_official_elite",)
    assert eco_units_for_civ("龙之骑士团") == ("gilded_villager",)
    assert eco_units_for_civ("圣女贞德") == ("jeanne_peasant",)
    assert eco_units_for_civ("圣殿骑士团") == ("venetian_trader",)
    assert eco_units_for_civ("图格鲁克王朝") == ("worker_elephant",)
    # 没有特色经济单位的文明
    for civ in ("罗斯", "英格兰", "法兰西", "黑衣大食", "蒙古", "奥斯曼", "拜占庭", "日本", "维京",
                "阿尤布王朝", "兰开斯特家族", "金帐汗国", "战国大名", "马其顿王朝", "通用", "不存在的文明"):
        assert eco_units_for_civ(civ) == ()

    # eco_units 序列化往返 + 旧文件兼容
    node = BuildNode(title="测试", eco_units={"imperial_official": 2, "scholar": 0})
    data = node.to_dict()
    assert data["eco_units"] == {"imperial_official": 2}
    restored = BuildNode.from_dict(data)
    assert restored.eco_units == {"imperial_official": 2}
    legacy = BuildNode.from_dict({"title": "旧节点"})
    assert legacy.eco_units == {}
    assert BuildNode.from_dict({"eco_units": {"unknown_unit": 5}}).eco_units == {}

    flow = BuildFlow(name="测试流程", civilization="中国", nodes=[node])
    payload = flow.to_dict()
    assert payload["schema_version"] == 6
    restored_flow = BuildFlow.from_dict(payload)
    assert restored_flow.nodes[0].eco_units == {"imperial_official": 2}
    assert restored_flow.civilization == "中国"
    # schema 4 的旧文件也能打开
    old = flow.to_dict()
    old["schema_version"] = 4
    for item in old["nodes"]:
        item.pop("eco_units", None)
    assert BuildFlow.from_dict(old).nodes[0].eco_units == {}
