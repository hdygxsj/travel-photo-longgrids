# 原片与 PhotoCraft 处理

## 清单与 RAW

每张素材推荐记录稳定 key、source、work、edited、真实 date、date_precision、章节、状态、处理参数、合影类别和用户移位/删除备注。照片清单和排版带清单分开；后者记录每带包含的 ID、y 坐标、高度及是否收尾合影。

状态来自用户指令及实际工作：「收集中，禁止导出」「开始制作」「已导出」「局部修订」。不要因方便擅自完成导出。

优先用可用的 RAW 解码工具。Sony ARW 可含大型内嵌 JPEG；用于看图和工作副本时，可检查 JPEG 起止标记候选并用 Pillow 验证，选最大有效候选。完整 RAW 画质处理仍需真实解码，不把内嵌 JPEG 宣称为 RAW 显影。

时间优先读 EXIF。RAW 字节中的日期字符串只能作候选，需要结合元数据、同名 JPEG 等核对。未知时间不伪造。方向可能存于 RAW TIFF 而非内嵌 JPEG；检查方向标签与实际画面。常见 3/6/8 分别对应180°/顺时针90°/逆时针90°。坐标、尺寸以方向校正后的实际输入为准。

## PhotoCraft

工具是否可用、哪些命令和参数受支持，先检查本地 CLI 帮助/命令元数据，不猜测新版本接口。当前会话允许时用结构化 subprocess 参数调用；输入输出分离，保留原片。

通过命令参数或环境变量提供 CLI 路径，例如 `PHOTOCRAFT_CLI`；技能不捆绑或下载第三方编辑器。

```python
cmd = [cli, "run", str(input_path)]
for command, params in steps:
    cmd += ["--cmd", command, "--params", json.dumps(params)]
cmd += ["--out", str(output_path), "--quality", "97"]
subprocess.run(cmd, check=True, capture_output=True, text=True)
```

实用命令：filter.cameraRaw、image.crop、select.rect（ellipse/feather）、filter.blur.surfaceBlur、image.adjustments.curves、image.adjustments.hueSaturation、select.deselect。

局部选区羽化，每个局部处理后取消选择，防止后续全图调色/裁切受到选区限制。不要反复叠加小图磨皮；保留参数，从原尺寸重做。避免泛用强美白。

## 常见有效做法与失败模式

- 有效：同景区共用基调，人像降低去雾/纹理强度；原脸阴影提亮、轻微唇色；保留眼镜与表情；并排竖幅合影；记录处理步骤。
- 无效：把瘦脸幅度当美化强度；生成笑容；脸像但不是本人；只看放大脸不看完整合影；在2400px工作图使用4096px原片坐标。
- 用户最后仍不喜欢某张时，执行删除或改用已认可的个人照，不因为已经投入修图而坚持保留。
