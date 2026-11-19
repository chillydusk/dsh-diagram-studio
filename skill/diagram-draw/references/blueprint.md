# blueprint.json 字段

一个蓝图只能有 `block` / `timing` / `circuit` 三个 section 之一。`version` 当前为 `1.0`。

## 公共 meta

```json
{
  "version": "1.0",
  "meta": {
    "id": "memory-block",
    "diagram": "memory",
    "title": "存储器组成逻辑框图",
    "figureNo": "图 3-1",
    "caption": "存储器组成逻辑框图",
    "source": "教材标准画法",
    "profile": "textbook",
    "canvas": {"width": 1600, "height": 900},
    "style": {}
  }
}
```

- `diagram`：`memory` / `flow` / `hierarchy` / `topology` / `timing` / `circuit`，用于规则校验。
- `profile`：`references/style-profiles/<name>.json`。
- `style`：覆盖 profile 的字段；字体/线宽/配色集中在这里。
- `figureNo` 会转成文件名前缀，如 `图 3-1` → `fig3-1`。

## block

```json
{
  "block": {
    "layout": "grid",
    "columns": [280, 280, 280, 360],
    "rows": [160, 160, 160],
    "gapX": 80,
    "gapY": 85,
    "margin": {"top": 100, "right": 80, "bottom": 100, "left": 80},
    "nodes": [
      {
        "id": "mar",
        "label": "地址寄存器 MAR",
        "sublabel": "",
        "col": 2,
        "row": 1,
        "colspan": 1,
        "rowspan": 1,
        "kind": "register",
        "shape": "rect",
        "fontSize": 34,
        "minFontSize": 12
      }
    ],
    "edges": [
      {"id": "e1", "from": "addr-bus", "to": "mar", "arrow": "end"}
    ],
    "groups": [
      {"id": "chip", "label": "存储芯片内部", "nodes": ["mar", "mdr"]}
    ]
  }
}
```

- `layout`：`grid`（默认）或 `auto`。`auto` 按入度分层；节点显式 `col/row` 可覆盖。
- `shape`：`rect` / `rounded` / `diamond`；`kind=start/end` 默认圆角，`kind=decision` 默认菱形。
- `arrow`：`none` / `start` / `end` / `both`（双向）。
- `style`：`solid` / `dashed`。
- `points`：可选，手动指定正交折线 `[[x,y],...]`；用于必须精确绕线的流程分支。
- `groups`：按节点集合自动算虚线框。
- 节点多时拆图：12–25 提示，>25 先出布局草稿。

## timing

```json
{
  "timing": {
    "unit": "ns",
    "duration": 100,
    "grid": 10,
    "signals": [
      {"name": "CLK", "kind": "clock", "period": 10, "duty": 0.5, "startHigh": true},
      {"name": "D", "kind": "bit", "events": [{"t": 0, "v": 0}, {"t": 12, "v": 1}]},
      {"name": "Q", "kind": "bus", "segments": [{"t": 0, "t2": 12, "v": "X"}, {"t": 12, "t2": 30, "v": "D0"}]}
    ],
    "markers": [
      {"t": 10, "label": "setup"},
      {"t1": 20, "t2": 28, "label": "hold"}
    ]
  }
}
```

- `clock`：`period`、`duty`、`startHigh`。
- `bit`：`events` 按 `t` 单调；`v` 为 0/1。
- `bus`：`segments` 有 `t/t2/v`；`t2 > t`。
- `markers`：单点 `{t,label}` 或区间 `{t1,t2,label}`。
- 事件超出 `duration` 会截断并 warning。

## circuit

```json
{
  "circuit": {
    "components": [
      {"id": "r1", "type": "resistor", "ref": "R1", "value": "1k", "x": 800, "y": 408, "rot": 0, "mirror": false}
    ],
    "wires": [
      {"id": "w-vin", "net": "vin", "points": [[480, 408], [770, 408]]}
    ],
    "junctions": [[1150, 580]],
    "labels": [
      {"text": "Vin", "x": 410, "y": 390, "size": 14, "anchor": "middle", "mono": true}
    ]
  }
}
```

- `type` 必须存在于 `scripts/symbols.py`。
- `rot`：0/90/180/270；`mirror`：true/false。
- `wires[].points` 只能水平/垂直；端点落在引脚 2px 内会自动吸附，2–6px 会吸附并 warning，>6px 报悬空。
- `junctions`：三线以上交汇的实心圆点；两线交叉不画点。
- `labels`：`mono` 用等宽字体；`color: muted` 用灰色。
- 每个引脚要么接线，要么在蓝图/交付说明里标 NC。

## 结构摘要

`baseline.json` 只比较结构，不比较 PNG 像素：

- `diagram` / `subtype` / `canvas` / `profile`
- `nodes`（id/label/col/row/span/shape）
- `edges`（id/from/to/arrow/label/style）
- `components` / `wires` / `junctions`
- `signals` / `markers`
- `texts`
