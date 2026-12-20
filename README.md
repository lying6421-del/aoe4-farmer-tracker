# AoE4 流程助手

**记录调配节奏，专注游戏操作。**

一个用于《帝国时代 IV》的 Windows 桌面流程记录工具。把农民资源分配、建筑与单位目标写成节点，在游戏中通过悬浮窗查看，练习自己的 Build Order。

[最新版 Windows x64 下载](https://github.com/lying6421-del/aoe4-farmer-tracker/releases/latest) · [使用说明](docs/USER_GUIDE.md) · [常见问题](docs/FAQ.md) · [反馈问题](https://github.com/lying6421-del/aoe4-farmer-tracker/issues/new/choose)

[查看 v2.3 更新日志](CHANGELOG.md) · 在「帮助 → 设置 → 界面语言」选择中文或 English，重启后生效。

在「帮助 → 设置」中可将关闭行为改为「最小化到托盘」。点击 × 后悬浮窗和快捷键继续工作，单击或双击托盘图标即可恢复主窗口。默认关闭时退出程序。

![流程编辑器](docs/images/editor.png)

## 能做什么

| 模块 | 功能 |
| --- | --- |
| 流程库 | 新建、复制、搜索、置顶和删除流程 |
| 流程信息 | 名称、文明、类型、难度、版本更新时间与完整说明 |
| 节点编辑 | 添加、复制和调整顺序；记录时间、时代、资源分配与行动备注 |
| 数值记录 | 农民总数含采集和建造人数，建造人数大于 0 时编码增加第五项 |
| 阶段目标 | 记录军事建筑、军事单位和随文明变化的特色经济单位 |
| 游戏悬浮窗 | 集中展示节点内容，可拖动、隐藏，支持不透明度、缩放、锁定位置和鼠标穿透 |
| 全局快捷键 | 分别控制悬浮窗、主页面、首节点省略和省略撤销 |
| 文件分享 | 自动保存到本地；导入、导出独立的 `.aoe4flow` 流程文件 |

目前内置 25 个文明与变体文明配置。列表反映本程序 v2.3 的内容，游戏更新后请按实际情况调整自己的流程。

## 下载与运行

1. 下载 [Windows x64 单文件程序 (.exe)](https://github.com/lying6421-del/aoe4-farmer-tracker/releases/download/v2.3/AoE4-Flow-Helper-v2.3-Windows-x64.exe)。
2. 下载完成后直接运行，无需解压或另外安装 Python。
3. 程序会请求管理员权限，请核对下载来源后启动。
4. 先选择内置示例或新建流程，再到「窗口 → 悬浮窗与快捷键设置」设置顺手的按键。

当前提供 Windows x64 程序；本次本地验证环境为 Windows 11 x64。尚未提供 macOS、Linux 或 ARM64 安装包。

## 三步上手

### 1. 新建流程

点击左侧「＋ 新建流程」，填写名称，选择文明、类型和难度。需要时补充流程说明、版本日期、开局农民和 TC 产农耗时。

### 2. 填写节点

每个节点写一个阶段。填写四项资源人数和建造人数，展开军事建筑、军事单位和特色经济单位，补充目标与备注。点击资源或木槌图标标记新补农民的去向。

例如 `4200` 表示 4 农采食物、2 农伐木、0 农采金、0 农采石。单项超过 9 时使用 `13/3/2/0` 这样的形式显示。修改资源人数会重新计算农民总数和参考时间；手动填写时间不会重新分配农民。

### 3. 游戏中查看

打开当前流程的悬浮窗，拖到合适的位置。完成一个阶段后，可以用快捷键省略首个节点；需要回看时再撤销。节点省略只改变展示，不会删除流程内容。

![悬浮窗示例](docs/images/overlay.png)

## 快捷键

以下是**没有既有设置时的程序默认值**，不是每个用户电脑上的固定按键：

| 功能 | 默认快捷键 | 演示视频中的实战设置 |
| --- | --- | --- |
| 显示 / 隐藏悬浮窗 | `Ctrl+F10` | `F5` |
| 显示 / 隐藏主页面 | `Ctrl+F9` | `F6` |
| 省略悬浮窗首个节点 | `Ctrl+F11` | `F7` |
| 撤销省略，回看节点 | `Ctrl+F12` | `F8` |

两个窗口独立显隐。**F6 在上面的实战设置中控制主页面；收起悬浮窗仍然按 F5。**

点击设置中的快捷键输入框，直接按下新组合，再点「保存设置」。请以自己设置窗口里显示的按键为准，并避开游戏常用按键。

## 演示视频（v1.6）

约 6 分 48 秒，包含界面概览、创建流程、节点编辑、快捷键、悬浮窗实战，以及导入和导出操作，附中文女声配音和字幕。

[![点击下载演示视频](docs/images/demo-cover.jpg)](https://github.com/lying6421-del/aoe4-farmer-tracker/releases/download/v1.6/AoE4-Flow-Helper-v1.6-Demo.mp4)

[视频 MP4](https://github.com/lying6421-del/aoe4-farmer-tracker/releases/download/v1.6/AoE4-Flow-Helper-v1.6-Demo.mp4) · [字幕 SRT](https://github.com/lying6421-del/aoe4-farmer-tracker/releases/download/v1.6/AoE4-Flow-Helper-v1.6-Subtitles.srt) · [文字脚本](https://github.com/lying6421-del/aoe4-farmer-tracker/releases/download/v1.6/AoE4-Flow-Helper-v1.6-Script.txt)

## 流程文件与数据

- 一个流程对应一个 `.aoe4flow` 文件，内容为 JSON。
- 导入支持 `.aoe4flow` 和符合本程序格式的 `.json`，导入后会增加「· 导入」后缀。
- 导出用于分享和备份，导出后的流程仍保留在流程库。
- 默认数据目录为 `%LOCALAPPDATA%\AoE4FlowHelper`；如果设置了 `AOE4_FLOW_HOME` 环境变量，则使用该目录。
- 仓库的 [examples](examples/) 提供结构示例，可以通过「导入」打开。示例用于熟悉界面，具体打法请按对局调整。

更多细节见 [使用说明](docs/USER_GUIDE.md)、[流程格式](docs/FLOW_FORMAT.md) 和 [本地数据说明](docs/PRIVACY.md)。

## 从源码运行

需要 Python 3.10 或更高版本的兼容 Windows x64 环境；本次本地验证使用 Python 3.10.2。以下命令在项目根目录执行：

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

单元测试与打包：

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_models.py tests/test_storage.py -q
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm aoe4_helper.spec
```

打包结果为 `dist/AoE4流程助手_v2.3.exe`。详细开发说明见 [DEVELOPMENT.md](docs/DEVELOPMENT.md)。

## 使用范围与反馈

本程序展示玩家手动填写的流程，应用代码没有读取或修改游戏内存、自动控制游戏单位的功能。资源人数、建筑和兵力目标都由玩家自行维护。实际比赛、平台和赛事的使用要求请以各自规则为准。

内置「常用作弊码」是独立的文本参考页，使用条件见该窗口提示。

发现问题请到 [Issues](https://github.com/lying6421-del/aoe4-farmer-tracker/issues/new/choose) 提供程序版本、系统版本、复现步骤和截图。截图或流程文件如包含个人内容，请先处理后再上传。

## 授权与致谢

源码公开，**项目自身的许可证尚未确定**；当前未声明采用 MIT、GPL 或其他项目许可证，详见 [LICENSE_STATUS.md](LICENSE_STATUS.md)。第三方组件继续适用各自许可证，详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

部分游戏图标的来源注释指向 [AoE4 World Data](https://data.aoe4world.com/)，感谢其整理工作。游戏素材和商标的权利归各自权利人所有，不随项目代码授权转移。

《Age of Empires IV》© Microsoft Corporation。本项目使用该游戏的相关素材，依据 [Microsoft Game Content Usage Rules](https://www.xbox.com/en-US/developers/rules) 提供非商业玩家工具；本项目未经 Microsoft 认可，与其不存在关联。素材记录见 [ASSETS.md](docs/ASSETS.md)。
