# 精确居中的连续封面

## 几何不变量

长图宽 W。照片带按顺序分成上下两段，含标题、间隔和页边的高度分别为 T、B。中央封面展示区高度为 C，中心切片为 W×W。

令保护边距 G 为 W/4 左右，展示区最小高度例如 1.75W（可按审美调整），则：

```text
C >= max(min_cover_height, W + abs(T-B) + 2G)
H = T + C + B
core_y = (H-W)/2
core_y_in_panel = core_y - T
```

保证 H-W 是偶数。上述条件让核心方图上下都留有至少 G 的空间，即使上下照片段高度不等，也无需拉伸照片来强行等高。

选一个接近高度对半的照片带边界分割上下段，不能拆开已经置底的合影区。标题、页脚、图片间距均须计入；只按照片高度估算会偏心。

## 保留认可的艺术字和拼接

先把批准的完整正方形母图等分为 3×3 九片，按行优先命名 01–09。把每片等比缩放到 W×W，直接放在相应长图的 core_y，核心区域不要加新文字、留白、边框。

中央展示区需要更长时，可从母图同一列读取核心切片上下的真实照片上下文。若超出母图边界，用匹配版式的纯色留白、编号或章节标题；不要重新生成风景、镜像复制主体或拉伸艺术字。

插入或删除照片、替换裁切比例、改标题高度后，T/B/H 都可能变化，必须重新计算核心位置。不能保留上版的绝对 y 坐标。

## 工具

脚本需要 Python 3；plan 只用标准库，verify 需要 Pillow。

```bash
python3 scripts/center_cover.py plan \
  --width 1600 --heights 1000 1200 1000 800 1560 1200 \
  --closing-count 2 --header 130 --footer 36 --gap 14
```

heights 是已经缩放到最终宽度的照片带高度，closing-count 是末尾合影带数量，不是人数或原片数量。一带可能含两张竖照。输出全部照片带坐标、分割边界、展示区和核心方图位置。

验证清单是 JSON 数组，按九宫格行优先顺序写九项，每项包含 image 和 tile。路径相对于清单所在目录，或用绝对路径。例如单项：

```json
{"image": "/absolute/output/01.jpg", "tile": "/absolute/tiles/01.png"}
```

```bash
python3 scripts/center_cover.py verify \
  --manifest /absolute/cover-check.json \
  --preview /absolute/actual-center-grid.jpg
```

脚本检查最终 JPEG 中心方图和预期切片的 RGB 平均绝对差（默认上限 2.5，适合高质量 JPEG 示例；输出压缩方案不同时应校准编码误差，不能为掩盖错位而放宽）。预览来自实际成片。脚本不验证人物身份、照片顺序或手机真实 UI，这些仍须单独检查。
