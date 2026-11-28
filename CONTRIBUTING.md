# 参与反馈与改进

欢迎在 [Issues](https://github.com/lying6421-del/aoe4-farmer-tracker/issues/new/choose) 提交问题、使用建议或文明配置补充。

问题反馈尽量包含程序版本、Windows 版本、复现步骤、预期与实际表现；界面问题可附显示缩放和必要截图。

建议提交代码前先说明改动目的，保持修改集中，并运行：

```powershell
python -m pytest tests/test_models.py tests/test_storage.py -q
```

涉及界面时，附上编辑器与悬浮窗截图。涉及示例流程或游戏数据时，请说明来源及适用游戏版本。不要提交个人数据目录、崩溃日志、虚拟环境、打包缓存或原始对局录像。

项目许可证尚未确定，新增代码或素材的授权来源请在提交说明中写清楚。当前没有承诺固定的反馈或修复时限。
