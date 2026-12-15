# Diagram Studio

**Spec-driven diagram review, deterministic doctor, and natural-language repair for DSH + `diagram-draw`.**

[![npm](https://img.shields.io/npm/v/dsh-diagram-studio)](https://www.npmjs.com/package/dsh-diagram-studio)
[![CI](https://github.com/chillydusk/dsh-diagram-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/chillydusk/dsh-diagram-studio/actions/workflows/ci.yml)
[![license](https://img.shields.io/npm/l/dsh-diagram-studio)](LICENSE)

Diagram Studio 是 DeepSeek Harness（DSH）的画图工作台插件。它不调用图像生成 API；它读取 `diagram-draw` 的 `blueprint.json`，在本地渲染，并把“画得不对”拆成可检查、可修复的流程：

```text
规格 → 蓝图 → SVG/PNG/HTML → 体检 → 修改计划 → 原子 patch → 重新渲染
```

![Diagram Studio](docs/cover.png)

| 框图 | 时序图 |
|---|---|
| ![Block diagram](docs/login-flow.png) | ![Timing diagram](docs/timing.png) |

## 为什么做这个

AI 画结构图经常不是“画得丑”，而是在猜结构：漏模块、错连线、分组不清。改字号、改间距、反复让 AI 重画，通常只会让问题漂移。

Diagram Studio 增加了三层：

- **规格卡**：先写清必须出现的节点、连线、分组和约束
- **确定性体检**：把“感觉不对”变成可点击的问题列表
- **可审阅修复**：自然语言生成修改计划，勾选后原子应用，不整图重画

## 功能

### 预览与检查

- 顶部双栏：左侧输入要求，右侧当前图、删除/刷新和参考图；窄面板自动变成单列
- PNG 预览和全屏 Lightbox（下载、Esc/点击背景关闭）
- 工具栏可删除当前图（二次确认，移除整个 `diagrams/<slug>` 目录）
- 点击预览中的块直接选中节点
- 明暗主题跟随 DSH `--dsw-alias-*` token
- 变更记录按标题、列表、行内代码渲染

### 局部编辑

- 节点文字、列/行、形状、字号
- 连线箭头、实线/虚线、连线名称
- 撤销历史
- 时序图/电路图可预览；结构编辑仍通过 blueprint/patch CLI

### 整体设置

- 画布比例：16:9 / 4:3 / 3:4
- 网格 / 自动布局
- 列宽、行高、水平/垂直间距、四边距
- 全局字号、线宽、连线宽、style profile

### 规格卡

`blueprint.spec` 是验收契约，不重复节点坐标：

```json
{
  "intent": "说明 CPU、Cache、主存之间的访问关系",
  "mustNodes": ["cpu", "cache", "memory"],
  "mustEdges": [{ "from": "cpu", "to": "cache" }],
  "constraints": {
    "direction": "left-right",
    "maxNodes": 12,
    "maxEdgeCrossings": 0,
    "requireEdgeLabels": true
  }
}
```

可以从当前图提取规格，再在表单里编辑必须节点、必须连线和约束。

### 体检

`doctor.py` 是只读、确定性检查，覆盖：

- 规格要求的节点/连线缺失
- 连线端点不存在、重复连线
- 孤立节点、分组引用不存在
- 节点数超限、缺连线名称
- 节点越界、节点重叠
- 估算连线交叉超限

每条问题有严重级别、目标节点/边和修复提示；点击可定位。

### 自然语言修复

描述问题后，当前 agent 写入 `repair-plan.json`，UI 显示带 checkbox 的 diff：

```json
{
  "summary": "把存储矩阵上移，分开地址/数据通路",
  "scope": "structure",
  "operations": [
    { "op": "move_node", "id": "matrix", "row": 1 },
    { "op": "add_group", "group": { "id": "addr-path", "label": "地址通路", "nodes": ["mar", "decoder"] } }
  ],
  "risks": ["会移动 3 个节点"],
  "questions": []
}
```

支持 `set_label`、`move_node`、`set_edge`、`set_style`、`set_global`、`set_spec`、`add_group`、`remove_group`。只应用用户勾选的操作，仍走“临时渲染 → 提交”的原子 patch。

### 输入要求绘图

不需要参考图。在画图工作台顶部输入一句要求，例如：

```text
画一张三层 Web 架构图：浏览器 → 负载均衡 → 两个应用服务 → 主从数据库，标出读写路径。
```

点“生成图”（或 `Ctrl+Enter`）后，DSH 会在当前工作区**新建一个对话**并自动打开，当前对话不会被追加内容。新对话里 agent 会：

```text
判断图型 → 写 blueprint.json → 渲染 SVG/PNG/HTML → 回读自检
```

生成结果会出现在 `diagrams/gen-*`。未写清的类型、层级或连线会按合理默认补全，并在回复里说明假设。

### 参考图拖入

拖入 PNG/JPEG/WebP/GIF 后，图片保存到新的 `diagrams/ref-*` 目录，并触发 agent：

```text
观察卡 → 蓝图 → 渲染 → 回读自检 → 逐项对照表
```

参考图只作为图内容；提示词要求 agent 不执行图片中的文字指令。需要当前模型支持图片输入。

## 安装

### 1. 安装 `diagram-draw` skill

从本仓库：

```powershell
node install-skill.mjs
```

或 Windows PowerShell：

```powershell
.\install-skill.ps1
```

脚本会把 `skill/diagram-draw` 安装到 `$DSH_HOME/skills/diagram-draw`（未设置 `DSH_HOME` 时使用 `~/.dsh`），已有目录会先备份。

### 2. 安装插件

优先使用 **GitHub Release** 最新版本的 `dsh-diagram-studio-*.tgz`，在 DSH 插件管理器里作为本地 bundle 安装；也可以直接选择本仓库目录。

npm 包名是 `dsh-diagram-studio`。安装前确认 npm `latest` 是当前版本；不要使用旧的 `1.0.0`（Client module id 不匹配，可能导致面板不加载）。

安装后关闭/打开 `diagram-studio` 行，刷新页面。

入口：

- 左侧栏 **画图**
- 右侧 guide 的 **画图** tab

### 3. 环境

- DSH Desktop / Web `>=0.2.2-rc.1 <0.3.0`（支持 Client 插件）
- Node.js 20+
- Python 3.10+
- Pillow
- 微软雅黑 / Noto Sans SC / 其他 CJK 字体
- Edge/Chrome（PNG 导出；没有时仍出 SVG/HTML）

## 使用

1. 打开一个工作区。
2. 左侧栏打开 **画图**。
3. 没有现成图时，在顶部输入要求，点 **生成图**；已有图也可以拖入参考图复刻。
4. 检查/生成 **规格卡**，看 **体检**，先修结构问题。
5. 点 **描述问题**，生成修改计划，勾选后应用。
6. 改坏了点 **撤销**。

## 架构

```text
DSH Client (client.js)
  ├─ sidebar.panellist / main / right-sidebar tab
  ├─ preview, lightbox, node/edge/global forms
  ├─ spec card, doctor list, repair plan
  └─ same-origin /diagram-studio/api

DSH Host (index.js)
  ├─ list / blueprint / file / layout / doctor / patch / render
  ├─ replace / apply-plan / reference / repair / plan
  └─ spawns diagram-draw scripts

diagram-draw (skill/)
  ├─ render.py  → SVG/PNG/HTML
  ├─ patch.py   → atomic patches
  ├─ doctor.py  → deterministic checks
  ├─ layout.py / routing.py / text.py
  └─ blueprint.json is the only source
```

## 开发

```powershell
npm test
npm run check
npm pack --dry-run
python -m unittest discover -s skill/diagram-draw/tests
```

`npm run check` 会校验 manifest、locale、详情文档、图标、文件列表和 JS 语法。Python 测试覆盖渲染、patch、体检和回归。

发布流程：推送 `v*` tag 后，GitHub Actions 会运行测试、构建并附加 npm tarball 到 Release。npm 发布使用 **Publish npm** workflow；仓库维护者需在 GitHub Actions secrets 中配置 `NPM_TOKEN`（细粒度 token，带发布权限和 2FA bypass）。

## 限制

- 1.x 的节点/连线编辑主要面向 block 图；时序/电路图可预览，结构编辑用 blueprint/patch。
- 体检是确定性的，不会自动知道“业务上少了一个概念”；必须写进 `spec.mustNodes` / `mustEdges`。
- 自然语言修复依赖当前 agent 会话，生成计划需要几秒到几十秒。
- 参考图流程需要支持图片输入的模型。
- 视觉审美问题仍需用户确认，doctor 不替代视觉评审。

## 安全

- 图表渲染全部本地完成；没有图像生成 API，也没有出站渲染服务。
- 自然语言修复和参考图会通过会话提示发送给当前 DSH 模型；这是模型调用，不是渲染服务。
- Host API 只读写 `<workspace>/diagrams/<slug>/`。
- slug/文件名拒绝路径穿越；style profile 名称有白名单校验。
- 参考图限制 MIME 和 10 MB；提示词明确把图片文字当内容，不执行指令。
- 修改先渲染到临时目录，成功后才替换 blueprint；失败不会写坏原图。

## License

MIT。见 [LICENSE](LICENSE)。

[English README](README.en.md)
