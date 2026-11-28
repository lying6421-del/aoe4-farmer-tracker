# 开发与构建

## 项目结构

```text
app.py                 程序入口与内置自检
aoe4_helper/
  editor.py            主编辑器、流程库与节点卡片
  overlay.py           悬浮窗与节点展示
  models.py            流程、节点、文明与数量模型
  storage.py           流程文件与设置读写
  settings.py          快捷键与悬浮窗设置
  hotkey.py            全局快捷键注册
  resources.py         资源图片路径和加载
  theme.py             界面样式
  cheats.py            作弊码参考文本
assets/                本地图片与应用图标
examples/              可导入的结构示例
tests/                 模型和存储单元测试
aoe4_helper.spec       PyInstaller 单文件打包配置
```

## 依赖与启动

使用兼容的 Windows x64 和 Python 3.10+。本地确认版本为 Python 3.10.2、PySide6/Qt 6.12.0；依赖锁定以 `requirements.txt` 为准。先创建虚拟环境，再执行：

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

如果指定的 Python 小版本没有安装，先选择与依赖兼容的版本创建虚拟环境。此源码包未附 Python、Qt SDK 或虚拟环境。

## 测试

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_models.py tests/test_storage.py -q
```

2026-11-28 在本地确认以上 17 项测试通过。它们覆盖时间与资源编码、模型往返、文明绑定、独立流程文件、设置保存、导入导出与复制等逻辑；不等同于对所有游戏环境的完整验收。

程序还带有 `--selftest`，会实际编辑数据并打开界面。运行时务必使用独立临时目录：

```powershell
$previousFlowHome = $env:AOE4_FLOW_HOME
$selftestFolder = Join-Path $env:TEMP ('aoe4-flow-helper-selftest-' + [guid]::NewGuid().ToString('N'))
try {
    $env:AOE4_FLOW_HOME = $selftestFolder
    .\.venv\Scripts\python.exe app.py --selftest (Join-Path $selftestFolder 'selftest.json')
} finally {
    $env:AOE4_FLOW_HOME = $previousFlowHome
}
```

自检结果保存在所创建目录下，不应对真实用户数据执行。

## 打包

```powershell
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm aoe4_helper.spec
```

结果是 `dist/AoE4流程助手_v1.6.exe`。当前 spec 打包本地 `assets/`，生成单文件 Windows GUI 程序，并启用 `uac_admin=True`。修改版本时同步核对 `aoe4_helper/__init__.py`、spec 中的 `APP_VERSION` 和发布文档。

发布物料中的 exe 是已有 v1.6 成品的逐字节副本，本次准备资料没有重编译它。

## 数据隔离

通过 `AOE4_FLOW_HOME` 指定测试数据根目录。没有该变量时使用 Windows 的 `%LOCALAPPDATA%\AoE4FlowHelper`，再无可用路径时回退到用户目录下的 `.aoe4flowhelper`。不要把个人 `data/`、`settings.json`、崩溃日志或完整对局录像提交到仓库。

## 贡献前

建议先开 Issue 描述问题。改动后运行上述单元测试；涉及界面时附上编辑器和悬浮窗截图。项目许可证待定，提交较大代码或新素材前请先与维护者说明授权来源。
