---
name: travel-route-mapifier
description: 将混乱的旅游路线 Markdown（游侠客、马蜂窝、携程等抓取格式）整理为结构化 JSON，并渲染成带 Dx 标签的 Leaflet 交互式路线图 HTML。**支持点击图例跳转到对应天数**。Use when the user provides a messy travel-route markdown file and asks to (1) extract route info, (2) build a route map / 路线图 / 行程地图, (3) visualize the journey, (4) convert web-scraped travel content into a clean interactive map, or (5) organize a tour itinerary into a shareable HTML map.
---

# Travel Route Mapifier

把抓取下来的旅游 Markdown 整理成"带 Dx 标签的交互式路线图 HTML"。

## 工作流

按顺序执行 3 步，**不要跳步**：

### 1. 抽取（关键步骤）

读取用户给的混乱 MD，按 `references/extraction-rules.md` 里的规则，提炼出 `days` JSON。

**规则摘要**：
- 行程段 = `## 行程概要`/`## 具体行程` ... 到 `## 费用说明`/`## 退订政策` 之间
- 每天 = `D1` / `第1天` / `Day 1` 标记的一段
- 每天拆 1~N 个景点（`【xxx】` 包裹的景区名 = 独立 point）
- 坐标查表（见 `references/extraction-rules.md` §4），查不到的标 `null`
- 配色按 D1-D10 循环（见 §5）
- 输出符合 §6 的 JSON Schema

**遇到歧义**：
- 沿途经过但不停留的地名 → 不抽
- 同一天多次出现的同一城市（如 D2/D3 都在库车）→ 作为一条 point 复用
- 找不到坐标 → 标 `null`，不要瞎编

### 2. 落盘

把 `days` JSON 写成 `<output_dir>/<tour_name>-days.json`。
`<tour_name>` 从 MD 标题或文件名提取，用拼音/英文 slug（如 `jin-qiu-nan-jiang-10ri`）。

### 3. 渲染

```bash
python scripts/render.py <output_dir>/<tour_name>-days.json <output_dir>/<tour_name>.html \
    --title "<标题>" --subtitle "<副标题>"
```

模板会自动注入 `__DAYS_JSON__` 占位符，输出单文件 HTML（含 Leaflet CDN，无外部依赖）。

## 🆕 交互功能（已内置在 template.html）

渲染出来的 HTML 支持以下交互：

| 操作 | 效果 |
|------|------|
| **单击图例 Dx** | 地图缩放到该天位置 + 折线加粗 + 自动弹出 popup |
| **再次单击同一天** | 取消高亮 + 关闭 popup |
| **单击其他天** | 自动切换高亮 |
| **双击图例区域** | 重置回全图视图 |
| **悬停图例项** | 上浮效果 + 阴影 |
| **激活态** | 红色边框标记当前选中天 |

用户打开 HTML 后无需额外配置即可使用这些功能。

## 产出物

落到 `<output_dir>/` 下：

```
<output_dir>/
├── <tour_name>-days.json      ← 结构化数据（可复用）
└── <tour_name>.html           ← 浏览器双击即可打开（支持点击图例跳转）
```

可选：额外整理一份 `整理版-<tour_name>.md`（行程总览表格 + 每日要点），方便用户离开浏览器也能读。

## 资源

- `scripts/render.py` — JSON → HTML 渲染器（template = `assets/template.html`）
- `assets/template.html` — **禁止作为输出目标修改**；前端样式完全固化在文件内
- `assets/sample-days.json` — 目标 JSON 格式样例
- `references/extraction-rules.md` — 抽取规则 + 坐标表 + 配色表，遇到歧义先查这里

## 验证

渲染完成后做 3 件事：

1. 解析 `<tour_name>-days.json`：JSON 必须 valid，`days` 数组每个元素有 `day`/`color`/`points`
2. 检查 `points.length`：每天至少 1 个 point；总 point 数 ≈ 文档里提到的【xxx】景点数
3. 检查坐标：每个 point 的 `lat` 在 25-55、`lng` 在 70-135（中国范围）；缺失的标 `null` 警告用户
4. **点击图例测试**：HTML 打开后，图例 Dx 标签可点击，地图应响应缩放/高亮

## 反例

❌ 不要自己重写 HTML 模板——直接用 `assets/template.html`（已包含交互逻辑）
❌ 不要把整个杂乱 MD 直接 dump 到 HTML 的 info 字段
❌ 不要为查不到坐标的景点瞎编经纬度
❌ 不要省略 JSON 落盘——保留中间数据便于后续修改重渲染
❌ 不要删除 template.html 中的 `dayMarkers`/`dayPolylines` 存储逻辑（点击跳转依赖）