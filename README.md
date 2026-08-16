# 🗺️ Travel Route Mapifier

把混乱的旅游路线 Markdown（游侠客、马蜂窝、携程等网站抓取格式）整理为**结构化 JSON**，并渲染成**带 Dx 标签的 Leaflet 交互式路线图 HTML**。

双击生成的 HTML 即可在浏览器中查看带日期标签、每日配色和景点详情的交互式地图，无需任何外部依赖。

## ✨ 功能特性

- **智能抽取**：按规则从杂乱 MD 中识别行程段、逐天拆分景点，输出结构化 JSON
- **每日配色**：D1-D10 十色循环，一眼区分每天路线
- **坐标查表**：内置南北疆、西北、西南等主要旅游城市坐标表，查不到的标注 `null`，绝不瞎编
- **一键渲染**：Python 脚本注入数据到单文件 HTML 模板（Leaflet CDN，无构建步骤）
- **可复用中间数据**：JSON 与 HTML 分离，改数据即可重新渲染

## 🚀 快速开始

### 1. 抽取

按 `references/extraction-rules.md` 的规则，把用户给的混乱 MD 提炼为 `days` JSON。

### 2. 落盘

```bash
<output_dir>/<tour_name>-days.json
```

`<tour_name>` 从 MD 标题或文件名提取，使用拼音/英文 slug（如 `jin-qiu-nan-jiang-10ri`）。

### 3. 渲染

```bash
python scripts/render.py <output_dir>/<tour_name>-days.json <output_dir>/<tour_name>.html \
    --title "<标题>" --subtitle "<副标题>"
```

也支持从 stdin 读取 JSON：

```bash
cat days.json | python scripts/render.py --stdin tour.html --title "标题"
```

输出单文件 HTML（内含 Leaflet CDN，浏览器双击即可打开）。

## 📦 项目结构

```
travel-route-mapifier/
├── SKILL.md                      # 技能说明：完整工作流
├── scripts/
│   └── render.py                 # JSON → HTML 渲染器（纯标准库）
├── assets/
│   ├── template.html             # HTML 模板（禁止修改，样式固化）
│   ├── sample-days.json          # 目标 JSON 格式样例
│   └── coordinates.json          # 坐标表（与 extraction-rules.md §4 同步）
└── references/
    └── extraction-rules.md       # 抽取规则 + 配色表
```

## 📄 JSON 格式

```json
{
  "title": "金秋南疆10日 · 路线图",
  "subtitle": "秋色+人文 · 库尔勒→喀什",
  "days": [
    {
      "day": 1,
      "color": "#27ae60",
      "name": "D1 集合日",
      "points": [
        { "name": "库尔勒（集合）", "label": "库尔勒", "lat": 41.76, "lng": 86.10, "info": "★集合日：全天抵达库尔勒。" }
      ]
    }
  ]
}
```

完整样例见 [`assets/sample-days.json`](assets/sample-days.json)。

## ⚠️ 注意事项

- `assets/template.html` 是只读模板，**不要**直接修改或作为输出目标
- 查不到坐标的景点标 `null`，**不要**编造经纬度
- 保留 JSON 中间数据，便于后续修改重渲染

## 🛠️ 环境要求

- Python 3.6+
- 无第三方依赖（渲染脚本仅使用标准库）
