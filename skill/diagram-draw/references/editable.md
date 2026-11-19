# SVG 可编辑规范

## 1 结构

每个图元一个 `<g>`，带稳定 id 和 data 属性：

```xml
<g id="node-rw" class="node" data-kind="node" data-label="读写电路" data-col="3" data-row="2">
  <rect .../>
  <text ...>读写电路</text>
</g>
<path id="edge-e5" class="edge" data-from="matrix" data-to="rw" data-arrow="both" d="..."/>
```

- 节点：`node-<id>`
- 连线：`edge-<id>`，带 `data-from` / `data-to`
- 标签：`label-<edge-id>`
- 时序波形：`wave-<index>`，带 `data-signal`
- 电路元件：`component-<id>`，带 `data-type` / `data-ref`
- 导线：`wire-<id>`，带 `data-net`
- 节点圆点：`junction-<n>`

## 2 图层顺序

固定为：

```text
网格/背景 → 分组 → 连线 → 节点 → 标注 → 图题/图注
```

电路图为：

```text
背景 → 导线 → 元件 → 节点圆点 → 标注 → 图注
```

不要在图层之间随意插入图元；否则局部修改会改变遮挡关系。

## 3 文字

- 默认保留 `<text>`，不转曲；可以直接用文本编辑器改一个 label，图形不错位、不丢样式。
- 每个文字有 `font-family` / `font-size` / `fill` 内联属性，同时 CSS 变量提供主题。
- 中文使用微软雅黑 / 思源黑体 / Noto Sans SC；找不到会回退。
- 上划线用 `text-decoration="overline"`（CS、MREQ、Y0 等）。
- 折行由蓝图渲染时用真实字体度量决定；手改文字过长可能溢出，需要重渲染或调字号。

## 4 配色

集中在 `<style>` 的 CSS 变量：

```css
:root {
  --paper: #ffffff;
  --ink: #111111;
  --wire: #222222;
  --bus: #1f4e79;
  --control: #8b1a1a;
  --font: "Microsoft YaHei", ...;
}
```

改主题只改一处；内联属性用于 Word/PPT 等不识别 CSS 变量的环境。

## 5 字体内嵌与转曲

```bash
# 子集内嵌（默认仍保留 <text>）
python scripts/render.py --blueprint x.json --embed-font

# 文字转曲（不再可改字）
python scripts/render.py --blueprint x.json --outline-text
```

- `--embed-font`：用 fonttools 子集化 Noto Sans SC/微软雅黑，base64 嵌入 `@font-face`。
- `--outline-text`：把 `<text>` 换成 `<path>`；适合定稿印刷/跨机器打开，不适合再改字。
- 转曲后交付说明必须写：“文字已转曲，不可再改字；需要改字请用未转曲版本重渲染”。

## 6 进 PPT / Word / Illustrator

- SVG 可直接插入 PPT/Word（Office 2016+）或 Illustrator。
- 改字：双击文本或用文本工具；字体缺失时替换为微软雅黑/思源黑体。
- 改色：改 `<style>` 变量，或选中图元改 fill/stroke。
- 如果 Office 不识别 CSS 变量，内联 fill/stroke 仍能保证图形不丢。
- 表格/公式不要硬画；公式用文本或说明，避免转曲后乱码。
