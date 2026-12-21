# 星铁行动轴

崩坏：星穹铁道行动值模拟器，直观看到行动视图。

- 网页：https://yang3234656250-glitch.github.io/hsr-xingdongzhou/
- 协作说明（给所有 AI 看）：[AGENTS.md](AGENTS.md)

## 图标与离线版

网页仍从原地址打开。下载仓库后，保留与 `index.html` 同级的 `assets` 文件夹即可直接使用。

[图标索引](assets/icons/README.md) 按角色和技能名列出编号。每个 SVG 文件内嵌一张原始 PNG 或 JPEG，保留原始像素。可直接替换同名 SVG，也可以在仓库根目录用 Python 3 操作。

- `python3 tools/icons.py export ../icons` 导出可单独编辑的 PNG 和 JPEG。
- `python3 tools/icons.py replace ../icons/trace/0.png trace/0` 仅替换三月七普攻图标。传入其他图片时请保持原比例。
- `python3 tools/icons.py bundle ../offline.html` 生成带全部图标的独立网页。
- `python3 tools/pub.py index.html ../publish/index.html` 生成带图标的 Claude Artifact 内容。

对于多个角色共用的行迹图标，替换同一编号会一起生效。修改图片后若仍看到旧图，请刷新页面。不要清除网站数据，以免误删本机配置。
