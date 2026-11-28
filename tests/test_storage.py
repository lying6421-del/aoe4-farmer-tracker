import json

from aoe4_helper.models import BuildFlow
from aoe4_helper.storage import FlowRepository


def test_each_flow_is_saved_as_independent_file(tmp_path):
    repository = FlowRepository(tmp_path)
    first = BuildFlow.byzantine_sample()
    second = BuildFlow.zero_stone_sample()
    first_path = repository.save_flow(first)
    second_path = repository.save_flow(second)
    assert first_path.name == f"{first.id}.aoe4flow"
    assert second_path.name == f"{second.id}.aoe4flow"
    assert first_path != second_path
    assert len(repository.list_flows()) == 2
    data = json.loads(first_path.read_text(encoding="utf-8"))
    assert data["kind"] == "aoe4-build-order"
    assert data["nodes"][0]["food"] == 3


def test_duplicate_import_export_and_delete(tmp_path):
    repository = FlowRepository(tmp_path)
    flow = BuildFlow.byzantine_sample()
    repository.save_flow(flow)
    duplicate = repository.duplicate_flow(flow)
    assert duplicate.id != flow.id
    assert len(repository.list_flows()) == 2

    target = tmp_path / "shared.aoe4flow"
    repository.export_flow(flow, target)
    imported = repository.import_flow(target)
    assert imported.id != flow.id
    assert imported.name.endswith("导入")
    assert len(repository.list_flows()) == 3

    repository.delete_flow(flow)
    assert not repository.flow_path(flow).exists()
    assert len(repository.list_flows()) == 2


def test_settings_round_trip(tmp_path):
    repository = FlowRepository(tmp_path)
    settings = repository.load_settings()
    settings["hotkey"] = "ctrl+shift+f9"
    settings["overlay_x"] = 321
    repository.save_settings(settings)
    restored = repository.load_settings()
    assert restored["hotkey"] == "ctrl+shift+f9"
    assert restored["overlay_x"] == 321
