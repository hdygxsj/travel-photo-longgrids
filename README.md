# Travel Photo Longgrids · 旅拍长图与朋友圈九宫格

一个面向 Codex 的技能：整理旅行选片、保留本人特征做自然修图、统一同景区光色、持续增删素材，并把多张可展开长图的**中心缩略图**拼成连续封面。

A Codex skill for travel-photo curation and long-image layouts, with exact center-cover planning and validation of the exported images.

**公开仓库不含真实人物、照片、聊天截图、私人项目记录或本机路径。** 文档配图是矢量示意，运行示例只生成程序图形，不需要上传私人照片。

![顶部封面与中心封面的区别](docs/center-cover.svg)

## 解决什么问题

- 九张长图不是一张九宫格：展开看行程，缩略图看完整封面。
- 顶部有封面，中心裁切仍可能显示普通照片。增删任何照片后，重新计算封面位置。
- 「两对情侣合影放最后」包括各自的双人合影；不能只移动四人照。按章节收尾，不把不同日期全部搬去最后一天。
- 「美化」不等于换一张脸：控制局部阴影、肤色和气色，保留五官、脸型、眼镜与表情。
- 追加文件会改变目录排序：用稳定 ID 和真实文件名，重复素材核对内容，删除项不从旧版复活。
- 用户还在补照片时只维护清单和单张处理；用户确认开始制作后再导出。

## 安装技能

需要支持本地技能目录的 Codex 环境。克隆后，把技能子目录放入自己的技能目录：

```bash
git clone https://github.com/hdygxsj/travel-photo-longgrids.git
cd travel-photo-longgrids
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
cp -R skills/travel-photo-longgrids "${CODEX_HOME:-$HOME/.codex}/skills/"
```

在 Codex 中调用：

```text
使用 $travel-photo-longgrids 整理这批旅行照片。
按行程做9张长图，同景区统一色调，双人和四人合影在各章末尾，
保留真实面孔，并检查实际导出图的中心裁切能否拼回认可的封面。
```

技能不会自行发布朋友圈。实际图片编辑工具由当前环境和用户要求决定；PhotoCraft 是可选传统编辑器，不随本项目提供。生成式编辑需遵循所用工具的规则，不承诺绝对锁脸。

## 封面计算与校验

Python 3.10+；`plan` 只依赖标准库，示例、验证和测试需要 Pillow：

```bash
python3 -m pip install -r requirements.txt
python3 skills/travel-photo-longgrids/scripts/center_cover.py plan \
  --width 1600 --heights 1000 1200 1000 800 1560 1200 \
  --closing-count 2
```

高度是每个**照片带**在最终输出宽度下的像素高度；并排两张竖照属于一带。`closing-count` 表示末尾合影带的数量。

核心公式：

```text
H = 上段内容高度 + 中央展示区高度 + 下段内容高度
核心封面：W × W，顶部 y = (H - W) / 2
```

放大展示区时保留中心方图原样，不能纵向拉伸艺术字。脚本输出整数像素坐标，并让收尾合影区完整留在封面之后。

运行无需照片的演示：

```bash
python3 examples/synthetic_demo.py --output outputs/demo
python3 skills/travel-photo-longgrids/scripts/center_cover.py verify \
  --manifest outputs/demo/manifest.json \
  --preview outputs/demo/actual-center-grid.jpg
```

演示会生成9张抽象长图、9块封面、验证清单和实际中心裁切预览。它用于说明和测试几何关系，不是自动修图器或完整旅拍成片生成器。

验证自己的成片时，提供包含9项的 JSON 数组，按九宫格行优先排序，每项如下。路径可相对于清单，也可为绝对路径：

```json
{"image": "long-images/01.jpg", "tile": "cover-tiles/01.png"}
```

验证器从**导出的成片文件**取中心方图，比对预期切片并输出实际拼接预览。默认平均RGB绝对误差上限2.5，适用于高质量JPEG；不能为通过错误裁切而盲目提高容差。

这验证的是中心裁切模型，并不等于在特定微信版本或设备上实测。发布前可用目标平台的实际预览复核；发现不同裁切方式时应调整模型。

## 技能与参考资料

- [技能入口](skills/travel-photo-longgrids/SKILL.md)：选片、修图、排序、暂停导出和交付检查。
- [居中封面算法](skills/travel-photo-longgrids/references/center-cover.md)：展示区、保护边距与验证参数。
- [照片处理细节](skills/travel-photo-longgrids/references/photo-pipeline.md)：RAW、局部处理坐标与PhotoCraft调用方式。

原片、工作副本、已处理单张与排版清单应分开保存。人物和拍摄地点识别仍需人工核对；不能仅靠时间或近似缩略图判定重复。

## 测试与隐私

```bash
python3 -m unittest discover -s tests -v
```

测试覆盖中心定位、增删后重算、合影区保护、实际JPEG裁切、错误切片拒绝与半像素中心拒绝。样例和测试只使用程序图形。

默认忽略常见照片、RAW、压缩包、环境文件和本地输出。不要将私人照片、EXIF、访问令牌或含人物的预览提交到公开仓库；提交前检查暂存区及历史。这里的忽略规则只是辅助，不能代替检查。

## License

[MIT](LICENSE)。第三方图像工具及用户照片的授权不包含在本仓库许可证中。
