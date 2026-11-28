# 流程文件格式

`.aoe4flow` 是本程序使用的 JSON 文件扩展名，不是压缩文件。v1.6 保存的 `kind` 是 `aoe4-build-order`，`schema_version` 是 `5`。通过界面导出最方便，也便于保持字段一致。

## 流程级字段

| 字段 | 含义 |
| --- | --- |
| id / name | 流程 ID 与名称 |
| civilization / strategy / difficulty | 文明、类型和难度 |
| description / version_date | 完整说明与版本日期 |
| starting_villagers / tc_seconds | 开局农民与产农耗时 |
| nodes | 顺序排列的节点数组 |
| created_at / updated_at | 流程创建和保存时间 |

`timing_mode` 为兼容保留字段。界面中的资源人数改变后，时间会按当前产农参数计算；不要把该字段当成自动读取游戏的开关。

## 节点字段

节点包含 `id`、`title`、`time_seconds`、`food`、`wood`、`gold`、`stone`、`villager_count`、`age`、`note`、`new_villager_resource`、`buildings`、`units`、`eco_units`。

- `villager_count` 是四项资源之和，读取时会归一化。
- `age` 使用 `dark`、`feudal`、`castle`、`imperial`。
- `new_villager_resource` 使用 `food`、`wood`、`gold`、`stone` 或空字符串。
- 建筑数量键包括 `barracks`、`archery_range`、`stable`、`siege_workshop`。
- 单位键及文明特色经济单位键以 `aoe4_helper/models.py` 的定义为准。

`examples/` 中的文件是完整示例，可直接导入。导入 ID 冲突时会生成新 ID，并在名称末尾加「· 导入」。旧版字段会通过模型读取逻辑尽量兼容；无法识别的自定义字段不会因此自动成为界面功能。
