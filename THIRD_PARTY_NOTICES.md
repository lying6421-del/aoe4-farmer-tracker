# 第三方组件与素材说明

项目自身的许可证待定，以下组件继续适用各自许可证。表中版本来自本地依赖声明和安装元数据；并非对所有传递依赖的完整审计。

| 组件 | 用途 | 本地记录版本 | 上游许可与来源 |
| --- | --- | --- | --- |
| Python | 程序运行时 | 3.10.2 | PSF 及其所列附属许可；https://www.python.org/ |
| PySide6 / Shiboken6 | Qt Python 绑定 | 6.12.0 | 本地元数据列出 LGPL-3.0-only / GPL-2.0-only / GPL-3.0-only 选择；https://doc.qt.io/qtforpython-6/ |
| Qt Core / Gui / Widgets 等实际打包模块 | 桌面界面 | 随本地 Qt for Python 构建 | 对应模块适用的 Qt 与第三方许可；https://doc.qt.io/qt-6/licenses-used-in-qt.html |
| keyboard | 全局快捷键 | 0.13.5 | MIT；https://github.com/boppreh/keyboard |
| Pillow | 图像资源处理依赖 | 12.3.0 | MIT-CMU 及其列明的附属许可；https://python-pillow.github.io/ |
| pypinyin | 流程搜索的中文拼音转换 | 0.55.0 | MIT，https://github.com/mozillazg/python-pinyin |
| PyInstaller | 构建工具与引导程序 | 6.22.3 | GPLv2-or-later，含打包分发例外；https://pyinstaller.org/en/stable/license.html |
| pytest | 开发测试工具 | 9.2.0 | MIT；https://docs.pytest.org/ |

已随 `third_party/licenses/` 附上可取得的主要许可证文本。单文件 exe 的静态目录中未找到独立的许可证文本，因此发布整包额外包含本说明和许可证目录。Qt/PySide6 的对应源代码、模块许可和构建信息应结合实际使用的发行版本保留；本资料不把附上两份通用 GPL/LGPL 文本等同于完成所有分发义务。

Qt for Python 官方许可索引：https://doc.qt.io/qtforpython-6/licenses.html

Qt for Python 源码：https://code.qt.io/cgit/pyside/pyside-setup.git/

Qt 源码与对应模块资料：https://code.qt.io/cgit/qt/

部分游戏图标来源注释指向 AoE4 World Data，相关游戏素材版权归原权利人所有。详细说明见 [docs/ASSETS.md](docs/ASSETS.md)。项目代码的授权状态不覆盖第三方游戏素材。
