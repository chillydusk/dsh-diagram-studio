---
name: diagram-draw
description: 离线、确定性、可编辑的图表渲染技能：先把需求或参考图解析成 blueprint.json，再由本地脚本渲染 SVG/PNG/HTML；支持框图、流程图、层次图、拓扑图、时序图、电路图，支持局部 patch、标准要素校验和结构回归。
whenToUse: 用户说“画图/画个框图/示意图/流程图/时序图/电路图/拓扑图/照着这张图画”，或要求修改上一版图、复刻参考图、要可编辑的 SVG/PNG/HTML 时。
metadata:
  version: 0.1.0
  tags: [diagram, drawing, svg, blueprint, 画图, 时序图, 电路图]
---

# diagram-draw

只做一件事：**把结构、文字、连线用代码画准**。不调图像生成 API，不联网，不做“提示词中转”。默认交付图；用户额外要提示词时才给。

## 0 铁律

1. **蓝图即源码**。`blueprint.json` 是唯一源文件；SVG/PNG/HTML 都由它派生，不手改产物。
2. **不随机**。同一蓝图重复渲染，结构摘要必须一致；禁止随机布局、随机配色。
3. **不改用户的图**。补要素、改标签、换布局、改线型都要写进 `changelog.md`。
4. **不拿矩形顶替专用图元**。时序图必须真台阶；电路图必须标准符号、引脚、正交导线、节点圆点。
5. **画不准就报错**。缺符号先补符号库；时序/电路不得降级成 Mermaid。只有块图允许 Mermaid + 结构表兜底。
6. **文字逐字渲染**。不换字、不缩写；中文避头尾；块内放不下要报警或缩字号到 12px 下限。

## 1 快速开始

在技能根目录执行：

```bash
# 1. 用模板出图
python scripts/render.py \
  --blueprint references/templates/memory-block.json \
  --out <workspace>/diagrams/memory-block

# 2. 写回归基线 / 对比基线
python scripts/render.py --blueprint my.json --out diagrams/my --baseline
python scripts/render.py --blueprint my.json --check examples/memory-block/baseline.json

# 3. 局部改一个字，只重渲染
python scripts/patch.py --blueprint diagrams/memory-block/blueprint.json \
  --op set_label --id rw --value "读写控制电路" \
  --out diagrams/memory-block/v2.json \
  --render-out diagrams/memory-block/v2
```

默认输出到 `--out`；不传时输出到 `./diagrams/<meta.id>/`。产物：

- `blueprint.json`：源文件
- `figX-Y-<id>.svg`：主产物，可编辑
- `figX-Y-<id>.png`：1600×900，2× 降采样
- `figX-Y-<id>.html`：单文件，A4 横向打印
- `baseline.json`：结构摘要
- `changelog.md`：首次渲染/每次 patch 的变更

## 2 工作流

### 2.1 解析

先判断图种：块图 / 流程图 / 层次图 / 拓扑图 / 时序图 / 电路图。记录：

- 用途、画幅、语言
- 必须出现的图元与逐字文字
- 连线起止、方向、实线/虚线、线上标注
- 参考图：有/无；同构复刻还是同风格重画

只有**会改变结构**的缺口才问（例如“存储器”指芯片、存储层次还是内存条）。其余按标准画法假设，并在交付说明里声明。

### 2.2 有参考图

1. 用 `read_image` 看参考图。
2. 填观察卡（见 `references/reference.md`）：比例/行列/每块文字/连线起止/线型/字体/线宽/留白/分组框。
3. 看不清的标“不确定”，不要凭文件名猜。
4. 参考图本身画错的（漏 MAR、单向画成双向、5 片只有 4 个片选），按标准画法纠正，并在对照表指出。
5. 复刻最多 3 轮；每轮附对照表。

### 2.3 写蓝图

只选一个 section：`block` / `timing` / `circuit`。字段见 `references/blueprint.md`。

- 块图：优先 `col/row/colspan/rowspan` 网格；节点多时用 `layout: auto`。
- 时序图：`timing.signals` 用 `clock/bit/bus`，时间单位与 `duration` 必须写。
- 电路图：`circuit.components` 的 `type` 必须来自 `scripts/symbols.py`；导线只走水平/垂直。

### 2.4 渲染

```bash
python scripts/render.py --blueprint <path> --out <dir> --formats svg,png,html
```

- 默认先跑 `rules.json` 标准要素校验；不适用时加 `--no-rules`，并在交付说明里写“为什么跳过”。
- `--embed-font`：子集内嵌中文字体。
- `--outline-text`：文字转曲；**转曲后不可再改字**，默认不要开。
- PNG 由浏览器 2× 截图后降采样；没有浏览器时保留 SVG/HTML 并说明。

### 2.5 自检

1. 用 `read_image` 读回 PNG。
2. 查图元数、文字溢出、块重叠、连线穿框、箭头方向、字体、中文乱码。
3. PNG 空白/乱码视为失败，不得交付。
4. 复杂图先给“结构表 + 低保真线框”，确认后再精修。
5. 12–25 个节点提示可拆图；>25 个节点先出布局草稿。

### 2.6 交付

- 一句话结构
- PNG（有 `present` 就 present）+ 文件路径
- SVG/HTML 路径
- 文字版：分列结构 / 连线表 / Mermaid（仅块图）
- changelog
- 验收提示：这次补了什么、哪些是假设、下一轮可改什么

## 3 三类图元

### 3.1 块图

- 形状：`rect`、`rounded`（起止）、`diamond`（判断）。
- 布局：网格（`columns/rows/gapX/gapY/margin`）或 `layout: auto`（按入度分层，同层按连接顺序排序）。
- 连线：正交、实心三角箭头、双向两端都有箭头；禁止斜线；不穿图元。
- 分组：`groups` 灰色虚线框，标签在框上方。
- 交叉：无圆点=不连接；有交叉输出调整建议（换层/换列/加通道）。
- 字号：块内居中，超宽折行并缩字号；最小 12px，仍放不下报警。

### 3.2 时序图

- 每信号一行，左侧信号名右对齐。
- `clock` 按 `period/duty` 自动重复；`bit` 按 `events` 跳变；`bus` 用两条平行线夹斜线端。
- 高/低电平水平，上升/下降沿垂直，拐角直角；**不得有斜边**。
- 底部时间轴带刻度与单位；竖向虚线网格。
- markers：单点竖虚线 + 文字；区间双竖线 + 双向箭头；标注不压波形。
- 校验：事件时间单调；超出 `duration` 截断并报警；总线文字重叠报警；信号名与波形不重叠。

### 3.3 电路图

- 符号库：电阻、电容、电解电容、电感、二极管、LED、稳压管、NPN/PNP、NMOS/PMOS、运放、与/或/非/与非/或非/异或、D 触发器、VCC、GND、开关、晶振、连接器。
- 每个符号含路径、引脚名/坐标/朝向、参考号与参数锚点；支持 0/90/180/270 旋转与左右镜像。
- 导线只走水平/垂直；端点吸附引脚，偏差 >2px 报警。
- 三线以上交汇画实心圆点；两线交叉不画点；导线不得穿过符号本体。
- 参考号在上、参数在下；电源在上、地在下的常规布局。
- 缺符号先补 `symbols.py` + 测试蓝图 + 成图，不得自创形状。

## 4 右侧工作台（可选 UI）

如果当前 profile 安装了 `@local/diagram-studio`，右侧栏的 guide 里会出现 **画图** 标签：

- 选择当前工作区的 `diagrams/<slug>`
- 预览 PNG；点“重新渲染”可刷新
- 点预览里的块直接选中节点；节点/连线列表同步高亮
- 改节点文字、列/行、形状/字号
- 改连线的箭头、实线/虚线、线上标注
- **整体 tab**：画布比例、`auto/grid`、列宽/行高、间距、边距、字号、线宽、style profile
- **参考图拖入**：保存为 `diagrams/ref-<时间>/reference.*`，然后通过 Host `sessionController.prompt` 触发 agent 走“观察卡 → 蓝图 → 渲染 → 对照表”
- 每次修改都调用同一套 `patch.py` / `render.py`，changelog 追加到图的目录
- 支持撤销；patch 是原子的，规则失败不会写坏蓝图

工作台不是另一套渲染器；它只调用本技能的脚本，所以蓝图仍是唯一源文件。时序图/电路图在当前 UI 第一版里可预览，编辑仍用 blueprint 或 patch CLI。参考图上传要求当前模型支持看图；否则 `read_image` 阶段会失败。

### 4.1 规格、体检、修复计划

- `blueprint.spec`：意图、`mustNodes`、`mustEdges`、分组、约束；是验收契约，不重复节点坐标。
- `doctor.py`：只读体检，返回 `specMissing`、`issues`、`summary`、`metrics`；覆盖缺节点/缺边、坏端点、重复边、孤立节点、分组引用、节点上限、缺连线名、越界、重叠、估算交叉。
- `patch.py --op apply_plan --json '{"operations":[...]}'`：批量应用修改计划；每条 op 复用同一套 patch 逻辑，仍先渲染到临时目录，成功后才提交。
- UI 的“描述问题”只生成并预览 `repair-plan.json`，用户勾选后才调用 apply_plan；不直接整图重画。

## 5 局部修改（patch）

```bash
python scripts/patch.py --blueprint <path> --op set_label --id rw --value "读写控制电路" --out v2.json --render-out v2
```

支持：

- `set_label`：改节点文字
- `add_node`：`--node '{"id":"buf","label":"缓冲器","col":4,"row":3}'`
- `remove_node`：连带删除相关边
- `move_node`：`--col/--row`；电路图可用 `--x/--y`
- `set_edge`：`--from/--to/--arrow/--label/--style/--points`
- `set_style`：`--target node:rw --json '{"shape":"rounded"}'`

每次 patch 输出 `changelog.md`：改了哪个 id、从什么到什么。改一个字只重渲染，其余图元位置/文字/线型不变。

## 6 规则与回归

- `references/rules.json` 是机器可校验的标准要素：required / edges / aliases / forbid。
- 渲染前自动校验；缺项、方向错、禁止装饰直接报错，并给修复建议。
- `--check baseline.json` 比对结构摘要（节点/连线/文字/圆点）；不一致退出码 1。
- 同一蓝图重复渲染，SVG/基线应逐字节一致；PNG 允许字体栅格化差异，需说明。
- 示例基线在 `examples/*/baseline.json`。

## 7 目录

```text
SKILL.md
scripts/        render.py model.py layout.py layout_json.py routing.py text.py svg.py
                block.py timing.py circuit.py symbols.py patch.py rules.py
                export.py errors.py doctor.py
references/     blueprint.md cookbook.md reference.md editable.md rules.json
                style-profiles/ templates/
examples/       memory-block login-flow three-tier clock-data-timing
                rc-lowpass auto-layout-25
tests/          test_core.py
```

## 8 环境与降级

启动先探测：

- Python ≥ 3.10
- Pillow（必需，用于字体度量/PNG 降采样）
- 中文字体：微软雅黑 / 思源黑体 / Noto Sans SC；找不到会回退并告警
- Edge/Chrome（PNG 导出）；没有则只出 SVG/HTML
- `~/.dsh/skills` 写权限
- `present` 工具（有就展示 PNG，没有就给路径）

缺 Pillow：只出 SVG/HTML，并说明。缺字体：回退并告警。缺浏览器：保留 SVG/HTML，不报“成功出 PNG”。

## 9 参考文档

- `references/blueprint.md`：三种 section 的字段
- `references/cookbook.md`：各图种标准要素、高频错误、验收清单
- `references/reference.md`：参考图观察卡、复刻协议、对照表模板
- `references/editable.md`：SVG 图层/ID/文字编辑、字体内嵌/转曲
- `references/rules.json`：机器可校验标准要素
- `references/templates/*.json`：5 个基础模板 + 25 节点自动布局验收样例
- `examples/*/`：模板的成图 + baseline + changelog
