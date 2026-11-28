"""帝国时代4常用作弊码数据（整理自官方支持页 2026-10-29，共 24 条）。"""

# 每一大类：(类别名, [作弊码条目...])，条目含 code（指令）/ effect（效果）/ modes（可用模式）
CHEAT_CATEGORIES: list[tuple[str, list[dict[str, str]]]] = [
    (
        "资源类",
        [
            {"code": "smorgasbord", "effect": "一次性获得食物、木材、黄金、石材各 100000", "modes": "自定义 / 遭遇战 / 战役"},
            {"code": "full meal deal", "effect": "食物资源设为 100000", "modes": "自定义 / 遭遇战 / 战役"},
            {"code": "knock on wood", "effect": "木材资源设为 100000", "modes": "自定义 / 遭遇战 / 战役"},
            {"code": "i have an app idea", "effect": "黄金资源设为 100000", "modes": "自定义 / 遭遇战 / 战役"},
            {"code": "take it for granite", "effect": "石材资源设为 100000", "modes": "自定义 / 遭遇战 / 战役"},
        ],
    ),
    (
        "时代与生产",
        [
            {"code": "age me up scotty", "effect": "立刻免费升级到下一个时代", "modes": "自定义 / 遭遇战"},
            {"code": "inna jiffy", "effect": "建造、研究科技、生产单位全部瞬间完成", "modes": "自定义 / 遭遇战"},
            {"code": "king size beds", "effect": "人口上限提升到最大值", "modes": "自定义 / 遭遇战 / 战役"},
        ],
    ),
    (
        "单位与建筑",
        [
            {"code": "photon man", "effect": "生成一个「光子人」作弊单位（激光枪远程攻击）", "modes": "自定义 / 遭遇战"},
            {"code": "at the core", "effect": "每种核心单位各生成一个", "modes": "自定义 / 遭遇战"},
            {"code": "one of us", "effect": "把当前选中的敌方单位转化为己方单位", "modes": "自定义 / 遭遇战"},
            {"code": "zeleport", "effect": "把选中的单位瞬间传送到鼠标指针位置", "modes": "自定义 / 遭遇战"},
            {"code": "anti-poke", "effect": "己方所有单位和建筑无敌（再次输入可取消）", "modes": "自定义 / 遭遇战"},
            {"code": "make it quick", "effect": "立即消灭选中的单位与建筑（单次约 50 个）", "modes": "自定义 / 遭遇战"},
            {"code": "this is fine", "effect": "让选中的建筑立即起火", "modes": "自定义 / 遭遇战"},
        ],
    ),
    (
        "地图与野生动物",
        [
            {"code": "it is known", "effect": "显示 / 隐藏整张地图（去除迷雾）", "modes": "自定义 / 遭遇战"},
            {"code": "it was known", "effect": "去除战争迷雾，全图单位可见", "modes": "自定义 / 遭遇战"},
            {"code": "you monster", "effect": "杀死地图上所有野生动物（羊、鹿、野猪、狼）", "modes": "自定义 / 遭遇战"},
            {"code": "big bad sheep", "effect": "把所有羊变成狼", "modes": "自定义 / 遭遇战 / 战役"},
        ],
    ),
    (
        "游戏节奏与流程",
        [
            {"code": "another cup", "effect": "战役中开启加速（Turbo）模式", "modes": "战役 / 遭遇战"},
            {"code": "another round", "effect": "战役中放慢游戏速度（慢动作）", "modes": "战役 / 遭遇战"},
            {"code": "i give up", "effect": "立刻认输，结束本局", "modes": "自定义 / 遭遇战"},
            {"code": "out with the new", "effect": "把受攻击提示音换成《帝国时代2》的警报音", "modes": "自定义 / 遭遇战 / 战役"},
        ],
    ),
    (
        "界面",
        [
            {"code": "minimally minimal", "effect": "隐藏 / 显示游戏界面（HUD）", "modes": "全部模式"},
        ],
    ),
]

CHEAT_USAGE_TIP = (
    "在游戏中按 Enter 打开聊天框，输入作弊码（保留空格、大小写不敏感），再按 Enter 生效；"
    "自定义 / 遭遇战需在开局设置勾选「允许作弊」。使用后该局成就与精通进度不再累计。"
)
