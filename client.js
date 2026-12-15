window.__ModuleLoader__.load({
  id: 'dsh-diagram-studio',
  factory(require) {
    const React = require('react');
    const h = React.createElement;
    const { useCallback, useEffect, useMemo, useRef, useState } = React;

    const API = '/diagram-studio/api';
    const NS = 'diagram-studio';
    const KNOWN_SYMBOLS = new Set([
      'resistor', 'capacitor', 'electrolytic_cap', 'inductor', 'diode', 'led', 'zener',
      'npn', 'pnp', 'nmos', 'pmos', 'opamp', 'and', 'or', 'not', 'nand', 'nor', 'xor',
      'dff', 'vcc', 'gnd', 'switch', 'crystal', 'connector',
    ]);

    const ZH = {
      title: '画图',
      studioTitle: '画图工作台',
      guide: '用一句话直接生成 diagram-draw 图，再预览、体检并修复：规格、节点/连线编辑、整体布局和可勾选的修改计划。',
      subtitle: '从一句话开始，把图调成你想要的样子',
      refresh: '刷新',
      selectDiagram: '选择图',
      currentDiagram: '当前图',
      workspaceEmpty: '空工作区',
      workspaceReady: '已载入',
      localBadge: '本地渲染',
      newChatBadge: '新对话生成',
      deleteDiagram: '删除',
      deleteTitle: '删除当前图',
      deleteConfirm: '删除这张图？将移除 diagrams/{slug} 整个目录，无法撤销。',
      deleteDone: '图已删除',
      workspace: '工作区',
      nodes: '节点',
      edges: '连线',
      controls: '调整',
      globalSection: '整体',
      position: '位置',
      styleSection: '样式',
      canvas: '画布比例',
      layoutMode: '布局',
      grid: '网格',
      auto: '自动',
      columns: '列宽',
      rows: '行高',
      gapX: '水平间距',
      gapY: '垂直间距',
      margin: '边距',
      top: '上',
      right: '右',
      bottom: '下',
      left: '左',
      lineWidth: '线宽',
      edgeWidth: '连线宽',
      profile: '风格',
      profileTextbook: '教材',
      profileCompact: '紧凑',
      applyGlobal: '应用整体设置',
      gridNeedsSizes: '网格布局需要有效的列宽/行高，例如 280, 280, 360',
      generateTitle: '输入要求，直接生成图',
      generateHint: '会在新对话中生成并自动打开；描述结构、层级和连线即可。',
      generatePlaceholder: '例如：画一张三层 Web 架构图：浏览器 → 负载均衡 → 两个应用服务 → 主从数据库，并标出读写路径。',
      generateButton: '生成图',
      generateSent: '已在新对话中生成，正在打开…',
      generateReady: '图已生成',
      generateEmpty: '请先描述你要画什么',
      generateTip: 'Ctrl+Enter 发送',
      generatePendingLabel: '新对话生成中',
      referenceTitle: '或拖入参考图',
      referenceCardTitle: '参考图复刻',
      referenceCardHint: '拖入或点击上传，新建一张复刻图',
      referenceHint: '会新建一张复刻图，并让 agent 走观察卡 → 蓝图 → 重渲染',
      referenceUploading: '上传参考图…',
      referenceSent: '已触发复刻，生成中…',
      referenceReady: '复刻图已生成',
      referenceNeedsImage: '请选择 PNG/JPEG/WebP/GIF 图片',
      referenceTooLarge: '参考图不能超过 10MB',
      openPng: '查看 PNG',
      viewPng: '查看 PNG',
      downloadPng: '下载 PNG',
      close: '关闭',
      zoomHint: '点击背景或按 Esc 关闭',
      emptyTitle: '还没有可调整的图',
      emptyHint: '在上方描述你要画什么，点“生成图”；也可以拖入参考图。',
      noRoot: '无法确定当前工作区目录；请先在会话中打开一个工作区。',
      noDiagrams: '当前工作区还没有图。描述要求生成一张，或拖入参考图；也可以刷新。',
      noDiagramOption: '还没有图',
      noPng: 'PNG 尚未生成，可点“重新渲染”。',
      preview: '预览',
      nodeSection: '节点',
      edgeSection: '连线',
      selectNode: '选择节点',
      selectEdge: '选择连线',
      edgeLabelName: '连线名称 / 标注',
      unnamedEdge: '未命名',
      label: '文字',
      col: '列',
      row: '行',
      applyText: '改文字并重渲染',
      applyMove: '挪到该列 / 行',
      applyStyle: '应用形状 / 字号',
      shape: '形状',
      fontSize: '字号',
      rect: '矩形',
      rounded: '圆角',
      diamond: '菱形',
      applyEdge: '应用连线修改',
      arrow: '箭头',
      edgeStyle: '线型',
      solid: '实线',
      dashed: '虚线',
      none: '无',
      start: '起点',
      end: '终点',
      both: '双向',
      rerender: '重新渲染',
      spec: '规格',
      specMissing: '还没有规格卡',
      specMissingHint: '先把当前图提取成节点/连线/约束，再让体检按规格检查。',
      specGenerate: '从当前图生成规格',
      specEdit: '编辑规格',
      specIntent: '这张图要说明什么',
      mustNodes: '必须节点',
      mustEdges: '必须连线',
      direction: '方向',
      maxNodes: '节点上限',
      maxCrossings: '交叉上限',
      requireEdgeLabels: '连线必须有名称',
      saveSpec: '保存规格',
      doctor: '体检',
      doctorPass: '体检通过',
      doctorIssues: '个问题',
      doctorRefresh: '重新体检',
      doctorMore: '查看全部',
      doctorLess: '收起',
      repairButton: '描述问题',
      repairTitle: '描述这张图要改什么',
      repairHint: '用自然语言说明；系统会生成修改方案，确认后才应用。',
      repairScope: '范围',
      scopeLayout: '只改布局',
      scopeStructure: '可改结构',
      scopeStyle: '只改风格',
      generatePlan: '生成修改方案',
      planWaiting: '等待 agent 生成修改方案…',
      planSummary: '方案',
      applySelected: '应用选中修改',
      planEmpty: '方案里没有可应用的操作',
      planQuestions: '需要确认',
      repairTimeout: '等待超时，请重试或查看聊天',
      repairSent: '已发送给 agent',
      repairEmpty: '请先描述要改什么',
      selectedCount: '已选',
      changelog: '变更记录',
      noChangelog: '还没有变更记录。',
      blockOnly: '当前版本支持 block 图的文字、位置和连线调整；时序图/电路图可预览。',
      readOnly: '这张图包含当前符号库之外的图元，预览只读；请用 blueprint 或原渲染器修改。',
      busy: '处理中…',
      saved: '已重渲染',
      failed: '操作失败',
      noNode: '请选择节点',
      noEdge: '请选择连线',
      openSvg: '打开 SVG',
      openHtml: '打开 HTML',
      undo: '撤销',
      redo: '重做',
      history: '历史',
      opSetLabel: '改文字',
      opMove: '移动',
      opEdge: '改连线',
      opStyle: '改样式',
      opGlobal: '调整整体设置',
      opSpec: '调整规格',
      opAddGroup: '新增分组',
      opRemoveGroup: '删除分组',
      directionLeftRight: '左 → 右',
      directionTopDown: '上 → 下',
      mustNodesHint: 'id，一行一个',
      mustEdgesHint: 'from -> to，一行一条',
      repairPlaceholder: '例如：存储矩阵放到上面，地址译码器放左边，地址总线和数据总线分开……',
    };
    const EN = {
      title: 'Diagram Studio',
      studioTitle: 'Diagram Studio',
      guide: 'Describe a diagram in one line, then preview, inspect, and repair diagram-draw output: specs, node/edge editing, overall layout, and a selectable repair plan.',
      subtitle: 'Start with one line, then shape it the way you want',
      refresh: 'Refresh',
      selectDiagram: 'Diagram',
      currentDiagram: 'Current diagram',
      workspaceEmpty: 'Empty workspace',
      workspaceReady: 'Loaded',
      localBadge: 'Local rendering',
      newChatBadge: 'New-chat generation',
      deleteDiagram: 'Delete',
      deleteTitle: 'Delete current diagram',
      deleteConfirm: 'Delete this diagram? This removes the entire diagrams/{slug} directory and cannot be undone.',
      deleteDone: 'Diagram deleted',
      workspace: 'Workspace',
      nodes: 'Nodes',
      edges: 'Edges',
      controls: 'Adjust',
      globalSection: 'Overall',
      position: 'Position',
      styleSection: 'Style',
      canvas: 'Canvas ratio',
      layoutMode: 'Layout',
      grid: 'Grid',
      auto: 'Auto',
      columns: 'Columns',
      rows: 'Rows',
      gapX: 'Horizontal gap',
      gapY: 'Vertical gap',
      margin: 'Margins',
      top: 'Top',
      right: 'Right',
      bottom: 'Bottom',
      left: 'Left',
      lineWidth: 'Line width',
      edgeWidth: 'Edge width',
      profile: 'Profile',
      profileTextbook: 'Textbook',
      profileCompact: 'Compact',
      applyGlobal: 'Apply overall settings',
      gridNeedsSizes: 'Grid layout needs valid column widths / row heights, e.g. 280, 280, 360',
      generateTitle: 'Describe a diagram',
      generateHint: 'Runs in a new conversation that opens automatically; describe the structure, hierarchy, and connections.',
      generatePlaceholder: 'For example: a three-tier web architecture: browser → load balancer → two app services → primary/replica database, with read and write paths.',
      generateButton: 'Generate diagram',
      generateSent: 'Started in a new conversation — opening…',
      generateReady: 'Diagram created',
      generateEmpty: 'Describe the diagram first',
      generateTip: 'Ctrl+Enter to send',
      generatePendingLabel: 'Generating in a new conversation',
      referenceTitle: 'or drop a reference image',
      referenceCardTitle: 'Reference replica',
      referenceCardHint: 'Drop or click to upload; creates a new replica',
      referenceHint: 'Creates a new replica diagram and asks the agent to run observation → blueprint → re-render.',
      referenceUploading: 'Uploading reference…',
      referenceSent: 'Replica triggered — generating…',
      referenceReady: 'Replica diagram created',
      referenceNeedsImage: 'Choose a PNG/JPEG/WebP/GIF image',
      referenceTooLarge: 'Reference image must be under 10 MB',
      openPng: 'View PNG',
      viewPng: 'View PNG',
      downloadPng: 'Download PNG',
      close: 'Close',
      zoomHint: 'Click the backdrop or press Esc to close',
      emptyTitle: 'No diagram to adjust yet',
      emptyHint: 'Describe a diagram above and click Generate; you can also drop a reference image.',
      noRoot: 'Cannot determine the current workspace directory. Open a workspace first.',
      noDiagrams: 'No diagrams in this workspace yet. Describe one, drop a reference image, or refresh.',
      noDiagramOption: 'No diagrams yet',
      noPng: 'PNG is not generated yet. Try Re-render.',
      preview: 'Preview',
      nodeSection: 'Node',
      edgeSection: 'Edge',
      selectNode: 'Select node',
      selectEdge: 'Select edge',
      edgeLabelName: 'Edge name / label',
      unnamedEdge: 'Unnamed',
      label: 'Label',
      col: 'Column',
      row: 'Row',
      applyText: 'Apply label',
      applyMove: 'Move to column / row',
      applyStyle: 'Apply shape / font size',
      shape: 'Shape',
      fontSize: 'Font size',
      rect: 'Rectangle',
      rounded: 'Rounded',
      diamond: 'Diamond',
      applyEdge: 'Apply edge',
      arrow: 'Arrow',
      edgeStyle: 'Style',
      solid: 'Solid',
      dashed: 'Dashed',
      none: 'None',
      start: 'Start',
      end: 'End',
      both: 'Both',
      rerender: 'Re-render',
      spec: 'Spec',
      specMissing: 'No spec yet',
      specMissingHint: 'Extract nodes, edges, and constraints from this diagram for the doctor.',
      specGenerate: 'Generate spec from diagram',
      specEdit: 'Edit spec',
      specIntent: 'What is this diagram about?',
      mustNodes: 'Required nodes',
      mustEdges: 'Required edges',
      direction: 'Direction',
      maxNodes: 'Max nodes',
      maxCrossings: 'Max crossings',
      requireEdgeLabels: 'Require edge labels',
      saveSpec: 'Save spec',
      doctor: 'Doctor',
      doctorPass: 'All checks passed',
      doctorIssues: 'issues',
      doctorRefresh: 'Re-check',
      doctorMore: 'Show all',
      doctorLess: 'Collapse',
      repairButton: 'Describe issue',
      repairTitle: 'What should change?',
      repairHint: 'Describe it in natural language; the system generates a plan before applying.',
      repairScope: 'Scope',
      scopeLayout: 'Layout only',
      scopeStructure: 'Structure allowed',
      scopeStyle: 'Style only',
      generatePlan: 'Generate plan',
      planWaiting: 'Waiting for the agent to write a repair plan…',
      planSummary: 'Plan',
      applySelected: 'Apply selected changes',
      planEmpty: 'No applicable operations in this plan',
      planQuestions: 'Needs confirmation',
      repairTimeout: 'Timed out; retry or check the chat',
      repairSent: 'Sent to the agent',
      repairEmpty: 'Describe what should change first',
      selectedCount: 'selected',
      changelog: 'Changelog',
      noChangelog: 'No changes yet.',
      blockOnly: 'This release edits block nodes, positions, and edges. Timing/circuit diagrams are preview-only.',
      readOnly: 'This diagram contains components outside the current symbol library; preview is read-only. Edit the blueprint or use the original renderer.',
      busy: 'Working…',
      saved: 'Re-rendered',
      failed: 'Failed',
      noNode: 'Select a node',
      noEdge: 'Select an edge',
      openSvg: 'Open SVG',
      openHtml: 'Open HTML',
      undo: 'Undo',
      redo: 'Redo',
      history: 'History',
      opSetLabel: 'Change label',
      opMove: 'Move',
      opEdge: 'Change edge',
      opStyle: 'Change style',
      opGlobal: 'Adjust overall settings',
      opSpec: 'Adjust spec',
      opAddGroup: 'Add group',
      opRemoveGroup: 'Remove group',
      directionLeftRight: 'Left → right',
      directionTopDown: 'Top → down',
      mustNodesHint: 'one id per line',
      mustEdgesHint: 'one from -> to per line',
      repairPlaceholder: 'For example: move the memory matrix up, put the decoder on the left, and separate the address and data paths.',
    };

    const STYLE = `
      .dgs-root{height:100%;min-width:0;overflow:auto;padding:16px;color:var(--dsw-alias-label-primary);background:radial-gradient(1000px 420px at 0% -8%,color-mix(in srgb,var(--dsw-alias-brand-primary) 7%,transparent),transparent 58%),radial-gradient(900px 380px at 104% 0%,color-mix(in srgb,var(--dsw-alias-state-success-primary) 5%,transparent),transparent 60%),var(--dsw-alias-bg-base);font-size:12.5px;line-height:1.55;box-sizing:border-box;scrollbar-width:thin;scrollbar-color:color-mix(in srgb,var(--dsw-alias-label-secondary) 34%,transparent) transparent}
      .dgs-root.dgs-full{max-width:1240px;margin:0 auto;padding:32px 36px 56px}
      .dgs-head{position:relative;display:flex;align-items:center;gap:13px;padding:16px 18px;border:1px solid color-mix(in srgb,var(--dsw-alias-brand-primary) 18%,var(--dsw-alias-border-l1));border-radius:18px;background:linear-gradient(130deg,color-mix(in srgb,var(--dsw-alias-brand-primary) 14%,transparent),transparent 48%),linear-gradient(315deg,color-mix(in srgb,var(--dsw-alias-state-success-primary) 6%,transparent),transparent 55%),linear-gradient(180deg,var(--dsw-alias-bg-layer-1),color-mix(in srgb,var(--dsw-alias-bg-layer-1) 86%,var(--dsw-alias-bg-base)));box-shadow:0 8px 26px color-mix(in srgb,var(--dsw-alias-label-primary) 7%,transparent);margin-bottom:14px;overflow:hidden}
      .dgs-head::before{content:"";position:absolute;inset:0 0 auto 0;height:2px;background:linear-gradient(90deg,transparent,var(--dsw-alias-brand-primary),color-mix(in srgb,var(--dsw-alias-state-success-primary) 70%,transparent),transparent);opacity:.65;pointer-events:none}
      .dgs-head::after{content:"";position:absolute;right:-46px;bottom:-70px;width:200px;height:200px;border-radius:50%;background:radial-gradient(circle,color-mix(in srgb,var(--dsw-alias-brand-primary) 13%,transparent),transparent 68%);pointer-events:none}
      .dgs-head-icon{position:relative;z-index:1;width:42px;height:42px;flex:none;border-radius:14px;background:linear-gradient(145deg,color-mix(in srgb,var(--dsw-alias-brand-primary) 25%,var(--dsw-alias-bg-layer-1)),color-mix(in srgb,#a78bfa 28%,var(--dsw-alias-bg-layer-1)));color:var(--dsw-alias-brand-primary);display:flex;align-items:center;justify-content:center;box-shadow:inset 0 1px 0 color-mix(in srgb,var(--dsw-alias-bg-base) 55%,transparent),0 2px 8px color-mix(in srgb,var(--dsw-alias-brand-primary) 16%,transparent)}
      .dgs-head-text{position:relative;z-index:1;min-width:0;flex:1}
      .dgs-head-actions{position:relative;z-index:1;display:flex;gap:6px;align-items:center;flex:none}
      .dgs-head-badges{position:relative;z-index:1;display:flex;flex-wrap:wrap;gap:5px;margin-top:7px}
      .dgs-head-badge{display:inline-flex;align-items:center;gap:5px;padding:2px 8px;border:1px solid var(--dsw-alias-border-l1);border-radius:999px;background:color-mix(in srgb,var(--dsw-alias-bg-layer-1) 76%,transparent);color:var(--dsw-alias-label-secondary);font-size:10px;line-height:1.65;white-space:nowrap}
      .dgs-head-badge .dot{width:5px;height:5px;border-radius:50%;background:currentColor}
      .dgs-head-badge.is-local{color:var(--dsw-alias-state-success-primary);border-color:color-mix(in srgb,var(--dsw-alias-state-success-primary) 30%,var(--dsw-alias-border-l1))}
      .dgs-head-badge.is-new{color:color-mix(in srgb,var(--dsw-alias-brand-primary) 78%,#a78bfa);border-color:color-mix(in srgb,var(--dsw-alias-brand-primary) 28%,var(--dsw-alias-border-l1))}
      .dgs-full .dgs-head{padding:21px 24px}
      .dgs-full .dgs-head-icon{width:50px;height:50px;border-radius:16px}
      .dgs-title{font-size:16px;font-weight:700;line-height:1.2;letter-spacing:-.02em}
      .dgs-sub{font-size:11.5px;color:var(--dsw-alias-label-secondary);margin-top:3px}
      .dgs-full .dgs-title{font-size:22px}
      .dgs-full .dgs-sub{font-size:12.5px;margin-top:4px}
      .dgs-icon-btn{width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;border:1px solid var(--dsw-alias-border-l2);border-radius:10px;background:color-mix(in srgb,var(--dsw-alias-bg-layer-1) 82%,transparent);color:var(--dsw-alias-label-secondary);cursor:pointer;padding:0;transition:color .15s ease,border-color .15s ease,background .15s ease,transform .15s ease}
      .dgs-icon-btn:hover{color:var(--dsw-alias-label-primary);border-color:color-mix(in srgb,var(--dsw-alias-brand-primary) 55%,var(--dsw-alias-border-l2));background:var(--dsw-alias-bg-layer-1)}
      .dgs-icon-btn:active{transform:translateY(1px)}
      .dgs-icon-btn:disabled{opacity:.4;cursor:default;transform:none}
      .dgs-workspace{display:flex;flex-direction:column;gap:12px}
      .dgs-column{min-width:0;display:flex;flex-direction:column;gap:12px}
      .dgs-full .dgs-workspace{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(320px,.78fr);align-items:start;gap:18px}
      .dgs-full .dgs-column-controls{position:sticky;top:0}
      .dgs-toolbar{display:flex;gap:10px;align-items:center;padding:8px 10px;border:1px solid var(--dsw-alias-border-l1);border-radius:12px;background:color-mix(in srgb,var(--dsw-alias-bg-layer-1) 72%,transparent);margin-bottom:10px}
      .dgs-toolbar-main{flex:1;min-width:0;display:flex;align-items:center;gap:9px}
      .dgs-toolbar .dgs-label{margin:0;white-space:nowrap}
      .dgs-toolbar .dgs-select{min-height:30px}
      .dgs-deck{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(300px,.82fr);gap:12px;margin-bottom:12px;align-items:start}
      .dgs-deck .dgs-compose{margin-bottom:0}
      .dgs-current-card{position:relative;display:flex;flex-direction:column;gap:9px;padding:14px;border-color:color-mix(in srgb,var(--dsw-alias-state-success-primary) 22%,var(--dsw-alias-border-l1));background:linear-gradient(150deg,color-mix(in srgb,var(--dsw-alias-state-success-primary) 5%,transparent),transparent 58%),var(--dsw-alias-bg-layer-1);overflow:hidden}
      .dgs-current-card::before{content:"";position:absolute;left:14px;right:14px;top:0;height:2px;border-radius:0 0 2px 2px;background:linear-gradient(90deg,transparent,color-mix(in srgb,var(--dsw-alias-state-success-primary) 75%,transparent),transparent);opacity:.55}
      .dgs-current-head{display:flex;align-items:center;gap:7px;min-width:0}
      .dgs-current-title{display:flex;align-items:center;gap:6px;font-size:10.5px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:color-mix(in srgb,var(--dsw-alias-state-success-primary) 62%,var(--dsw-alias-label-secondary))}
      .dgs-current-status{margin-left:auto;font-size:10px;color:var(--dsw-alias-label-secondary);white-space:nowrap}
      .dgs-current-status.is-ready{color:var(--dsw-alias-state-success-primary)}
      .dgs-current-actions{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
      .dgs-current-card .dgs-dropzone{margin:0;border-color:color-mix(in srgb,var(--dsw-alias-state-warn-primary) 30%,var(--dsw-alias-border-l2));background:color-mix(in srgb,var(--dsw-alias-state-warn-primary) 3%,transparent)}
      .dgs-current-card .dgs-dropzone:hover,.dgs-current-card .dgs-dropzone.is-dragging{border-color:color-mix(in srgb,var(--dsw-alias-state-warn-primary) 60%,var(--dsw-alias-border-l2));background:color-mix(in srgb,var(--dsw-alias-state-warn-primary) 7%,var(--dsw-alias-bg-layer-1))}
      .dgs-current-card .dgs-dropzone-icon{background:color-mix(in srgb,var(--dsw-alias-state-warn-primary) 12%,transparent);color:var(--dsw-alias-state-warn-primary)}
      .dgs-current-card .dgs-dropzone-title{font-size:11px}
      .dgs-current-card .dgs-dropzone-hint{font-size:10px}
      .dgs-current-card .dgs-dropzone-status{padding-left:0;margin-top:0}
      .dgs-spec-card{border-top:2px solid color-mix(in srgb,var(--dsw-alias-state-success-primary) 36%,transparent)}
      .dgs-spec-card .dgs-card-title{color:color-mix(in srgb,var(--dsw-alias-state-success-primary) 68%,var(--dsw-alias-label-secondary))}
      .dgs-preview-card{border-top:2px solid color-mix(in srgb,var(--dsw-alias-brand-primary) 34%,transparent)}
      .dgs-preview-card .dgs-card-title{color:color-mix(in srgb,var(--dsw-alias-brand-primary) 72%,var(--dsw-alias-label-secondary))}
      .dgs-doctor-card{border-top:2px solid color-mix(in srgb,var(--dsw-alias-state-warn-primary) 34%,transparent)}
      .dgs-doctor-card .dgs-card-title{color:color-mix(in srgb,var(--dsw-alias-state-warn-primary) 68%,var(--dsw-alias-label-secondary))}
      .dgs-column-controls > .dgs-card{border-top:2px solid color-mix(in srgb,#a78bfa 32%,var(--dsw-alias-border-l1))}
      .dgs-column-controls > .dgs-card > .dgs-card-head .dgs-card-title{color:color-mix(in srgb,#a78bfa 52%,var(--dsw-alias-label-secondary))}
      .dgs-spec-chips .dgs-chip{border-color:color-mix(in srgb,var(--dsw-alias-brand-primary) 20%,var(--dsw-alias-border-l1));background:color-mix(in srgb,var(--dsw-alias-brand-primary) 6%,var(--dsw-alias-bg-layer-1))}
      .dgs-card{background:var(--dsw-alias-bg-layer-1);border:1px solid var(--dsw-alias-border-l1);border-radius:14px;padding:13px;box-shadow:0 1px 2px color-mix(in srgb,var(--dsw-alias-label-primary) 4%,transparent),0 8px 24px color-mix(in srgb,var(--dsw-alias-label-primary) 3%,transparent)}
      .dgs-full .dgs-card{padding:16px}
      .dgs-card-head{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:9px;min-width:0}
      .dgs-card-title{display:flex;align-items:center;gap:6px;font-size:10.5px;font-weight:700;letter-spacing:.06em;color:var(--dsw-alias-label-secondary);text-transform:uppercase}
      .dgs-card-actions{display:flex;gap:6px;align-items:center;flex:none}
      .dgs-spec-card{padding:10px 12px}
      .dgs-spec-body{display:flex;flex-direction:column;gap:7px}
      .dgs-spec-intent{font-size:12px;font-weight:550;line-height:1.55;color:var(--dsw-alias-label-primary)}
      .dgs-spec-chips{display:flex;flex-wrap:wrap;gap:4px}
      .dgs-spec-empty{display:flex;flex-direction:column;gap:5px;padding:4px 0 2px}
      .dgs-spec-empty-title{font-size:12px;font-weight:600}
      .dgs-spec-empty-hint{font-size:10.5px;color:var(--dsw-alias-label-secondary);line-height:1.55}
      .dgs-doctor-count{font-size:9.5px;padding:1px 6px;border-radius:999px;border:1px solid var(--dsw-alias-border-l1);background:var(--dsw-alias-bg-layer-2);color:var(--dsw-alias-label-secondary);white-space:nowrap}
      .dgs-doctor-count.is-error{color:var(--dsw-alias-state-error-primary);border-color:color-mix(in srgb,var(--dsw-alias-state-error-primary) 45%,var(--dsw-alias-border-l1))}
      .dgs-doctor-count.is-warn{color:var(--dsw-alias-state-warn-primary);border-color:color-mix(in srgb,var(--dsw-alias-state-warn-primary) 45%,var(--dsw-alias-border-l1))}
      .dgs-doctor-count.is-ok{color:var(--dsw-alias-state-success-primary);border-color:color-mix(in srgb,var(--dsw-alias-state-success-primary) 40%,var(--dsw-alias-border-l1))}
      .dgs-issue-list{display:flex;flex-direction:column;gap:3px}
      .dgs-issue{display:flex;align-items:flex-start;gap:7px;width:100%;border:1px solid transparent;border-radius:6px;background:transparent;padding:4px 5px;text-align:left;color:var(--dsw-alias-label-primary);font:inherit;font-size:10.5px;line-height:1.5;cursor:pointer}
      .dgs-issue:hover{background:var(--dsw-alias-bg-layer-2)}
      .dgs-issue-dot{width:6px;height:6px;border-radius:50%;flex:none;margin-top:4px;background:var(--dsw-alias-label-secondary)}
      .dgs-issue.is-error .dgs-issue-dot{background:var(--dsw-alias-state-error-primary)}
      .dgs-issue.is-warn .dgs-issue-dot{background:var(--dsw-alias-state-warn-primary)}
      .dgs-issue.is-info .dgs-issue-dot{background:var(--dsw-alias-brand-primary)}
      .dgs-issue-text{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
      .dgs-doctor-pass{display:flex;align-items:center;gap:6px;color:var(--dsw-alias-state-success-primary);font-size:11px;padding:5px 0}
      .dgs-doctor-actions{display:flex;gap:8px;margin-top:5px}
      .dgs-link-btn{display:inline-flex;align-items:center;gap:4px;border:0;background:transparent;color:var(--dsw-alias-brand-primary);font:inherit;font-size:10.5px;padding:2px 0;cursor:pointer}
      .dgs-link-btn:disabled{opacity:.45;cursor:default}
      .dgs-sheet{position:fixed;inset:0;z-index:10000;display:flex;align-items:center;justify-content:center;padding:24px;background:color-mix(in srgb,var(--dsw-alias-label-primary) 54%,transparent);backdrop-filter:blur(2px)}
      .dgs-sheet-panel{width:min(720px,94vw);max-height:90vh;display:flex;flex-direction:column;overflow:hidden;background:var(--dsw-alias-bg-layer-1);border:1px solid var(--dsw-alias-border-l2);border-radius:16px;box-shadow:0 24px 80px color-mix(in srgb,var(--dsw-alias-label-primary) 35%,transparent)}
      .dgs-repair-panel{width:min(760px,94vw)}
      .dgs-sheet-head{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:11px 12px 11px 16px;border-bottom:1px solid var(--dsw-alias-border-l1)}
      .dgs-sheet-title{font-size:13px;font-weight:650}
      .dgs-sheet-body{padding:14px 16px;overflow:auto;display:flex;flex-direction:column;gap:2px}
      .dgs-sheet-foot{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 16px;border-top:1px solid var(--dsw-alias-border-l1);background:var(--dsw-alias-bg-base)}
      .dgs-textarea{resize:vertical;min-height:72px;line-height:1.55;font:inherit}
      .dgs-mono{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:10.5px}
      .dgs-check{display:flex;align-items:center;gap:6px;font-size:10.5px;color:var(--dsw-alias-label-secondary);margin-top:22px;cursor:pointer}
      .dgs-check input{accent-color:var(--dsw-alias-brand-primary)}
      .dgs-plan-summary{padding:9px 10px;border-radius:8px;background:color-mix(in srgb,var(--dsw-alias-brand-primary) 8%,var(--dsw-alias-bg-base));border:1px solid color-mix(in srgb,var(--dsw-alias-brand-primary) 25%,var(--dsw-alias-border-l1));font-size:12px;font-weight:550;line-height:1.55}
      .dgs-plan-risks{display:flex;flex-direction:column;gap:2px;color:var(--dsw-alias-state-warn-primary);font-size:10.5px;margin:6px 0 2px}
      .dgs-plan-questions{margin:4px 0 2px}
      .dgs-plan-question{padding:5px 8px;border-left:2px solid var(--dsw-alias-brand-primary);background:var(--dsw-alias-bg-base);font-size:10.5px;line-height:1.55;margin-bottom:3px;border-radius:0 5px 5px 0}
      .dgs-plan-list{display:flex;flex-direction:column;gap:4px;max-height:280px;overflow:auto;margin:8px 0;padding-right:2px}
      .dgs-plan-op{display:flex;align-items:flex-start;gap:8px;padding:6px 7px;border:1px solid var(--dsw-alias-border-l1);border-radius:7px;background:var(--dsw-alias-bg-base);font-size:10.5px;line-height:1.5;cursor:pointer}
      .dgs-plan-op:hover{border-color:var(--dsw-alias-brand-primary)}
      .dgs-plan-op input{margin-top:2px;accent-color:var(--dsw-alias-brand-primary);flex:none}
      .dgs-plan-op-text{min-width:0}
      .dgs-check input,.dgs-plan-op input{width:13px;height:13px}
      .dgs-preview-card{padding:11px;background:linear-gradient(180deg,var(--dsw-alias-bg-layer-1),color-mix(in srgb,var(--dsw-alias-bg-layer-1) 92%,var(--dsw-alias-bg-base)))}
      .dgs-preview-head{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:9px}
      .dgs-preview-stage{background:radial-gradient(circle at 1px 1px,color-mix(in srgb,var(--dsw-alias-label-primary) 8%,transparent) 1px,transparent 0) 0 0/14px 14px,linear-gradient(180deg,color-mix(in srgb,var(--dsw-alias-bg-layer-2) 72%,var(--dsw-alias-bg-base)),var(--dsw-alias-bg-layer-2));border:1px solid var(--dsw-alias-border-l1);border-radius:12px;padding:10px;min-height:110px;display:flex;align-items:center;justify-content:center;overflow:hidden;box-shadow:inset 0 1px 4px color-mix(in srgb,var(--dsw-alias-label-primary) 3%,transparent)}
      .dgs-preview-relative{position:relative;width:100%;line-height:0;border-radius:8px;overflow:hidden;background:#fff;box-shadow:0 2px 10px color-mix(in srgb,var(--dsw-alias-label-primary) 10%,transparent)}
      .dgs-preview-relative img{display:block;width:100%;height:auto}
      .dgs-preview-empty{color:var(--dsw-alias-label-secondary);font-size:11px;padding:28px 12px;text-align:center;line-height:1.7}
      .dgs-preview-foot{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:10px;min-width:0}
      .dgs-chips{display:flex;flex-wrap:wrap;gap:5px;min-width:0}
      .dgs-chip{display:inline-flex;align-items:center;gap:4px;padding:2px 8px;border:1px solid var(--dsw-alias-border-l1);border-radius:999px;background:color-mix(in srgb,var(--dsw-alias-bg-layer-2) 70%,transparent);color:var(--dsw-alias-label-secondary);font-size:9.5px;line-height:1.7;white-space:nowrap;max-width:180px;overflow:hidden;text-overflow:ellipsis}
      .dgs-path{color:var(--dsw-alias-label-secondary);font-size:9.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:48%;text-align:right;font-family:ui-monospace,SFMono-Regular,Consolas,monospace}
      .dgs-hit{position:absolute;padding:0;margin:0;background:transparent;border:1px solid transparent;border-radius:4px;cursor:pointer;transition:background .12s ease,border-color .12s ease,box-shadow .12s ease}
      .dgs-hit:hover{background:color-mix(in srgb,var(--dsw-alias-brand-primary) 10%,transparent);border-color:var(--dsw-alias-brand-primary)}
      .dgs-hit.is-selected{background:color-mix(in srgb,var(--dsw-alias-brand-primary) 14%,transparent);border:2px solid var(--dsw-alias-brand-primary);box-shadow:0 0 0 2px color-mix(in srgb,var(--dsw-alias-brand-primary) 18%,transparent)}
      .dgs-form{display:flex;flex-direction:column;gap:2px}
      .dgs-label{display:block;font-size:10.5px;font-weight:600;color:var(--dsw-alias-label-secondary);margin:8px 0 5px;letter-spacing:.01em}
      .dgs-input,.dgs-select{width:100%;box-sizing:border-box;padding:7px 9px;border:1px solid var(--dsw-alias-border-l2);border-radius:8px;background:color-mix(in srgb,var(--dsw-alias-bg-base) 84%,var(--dsw-alias-bg-layer-1));color:var(--dsw-alias-label-primary);font:inherit;min-height:32px;transition:border-color .15s ease,box-shadow .15s ease,background .15s ease}
      .dgs-select{cursor:pointer;appearance:none;background-image:linear-gradient(45deg,transparent 50%,var(--dsw-alias-label-secondary) 50%),linear-gradient(135deg,var(--dsw-alias-label-secondary) 50%,transparent 50%);background-position:calc(100% - 13px) 13px,calc(100% - 8px) 13px;background-size:5px 5px,5px 5px;background-repeat:no-repeat;padding-right:24px}
      .dgs-input:hover,.dgs-select:hover{border-color:color-mix(in srgb,var(--dsw-alias-brand-primary) 30%,var(--dsw-alias-border-l2))}
      .dgs-input:focus,.dgs-select:focus{outline:0;border-color:var(--dsw-alias-brand-primary);box-shadow:0 0 0 3px color-mix(in srgb,var(--dsw-alias-brand-primary) 12%,transparent)}
      .dgs-grid2{display:grid;grid-template-columns:1fr 1fr;gap:7px}
      .dgs-btn{display:inline-flex;align-items:center;justify-content:center;gap:5px;border:1px solid var(--dsw-alias-border-l2);background:color-mix(in srgb,var(--dsw-alias-bg-layer-2) 78%,transparent);color:var(--dsw-alias-label-primary);border-radius:8px;padding:7px 10px;font:inherit;font-size:11px;cursor:pointer;white-space:nowrap;transition:border-color .15s ease,background .15s ease,box-shadow .15s ease,transform .12s ease}
      .dgs-btn:hover{border-color:color-mix(in srgb,var(--dsw-alias-brand-primary) 55%,var(--dsw-alias-border-l2));background:color-mix(in srgb,var(--dsw-alias-brand-primary) 7%,var(--dsw-alias-bg-layer-2))}
      .dgs-btn:active{transform:translateY(1px)}
      .dgs-btn:focus-visible,.dgs-icon-btn:focus-visible,.dgs-tab:focus-visible,.dgs-seg:focus-visible{outline:2px solid color-mix(in srgb,var(--dsw-alias-brand-primary) 40%,transparent);outline-offset:2px}
      .dgs-btn:disabled{opacity:.42;cursor:default;border-color:var(--dsw-alias-border-l2);background:var(--dsw-alias-bg-layer-2);transform:none;box-shadow:none}
      .dgs-btn-sm{padding:4px 8px;font-size:10.5px;border-radius:7px}
      .dgs-primary{border-color:var(--dsw-alias-brand-primary);background:linear-gradient(180deg,color-mix(in srgb,var(--dsw-alias-brand-primary) 88%,var(--dsw-alias-bg-layer-1)),var(--dsw-alias-brand-primary));color:var(--dsw-alias-bg-base);font-weight:650;box-shadow:0 1px 2px color-mix(in srgb,var(--dsw-alias-brand-primary) 24%,transparent),inset 0 1px 0 color-mix(in srgb,var(--dsw-alias-bg-base) 24%,transparent)}
      .dgs-danger{color:var(--dsw-alias-state-error-primary);border-color:color-mix(in srgb,var(--dsw-alias-state-error-primary) 32%,var(--dsw-alias-border-l2));background:color-mix(in srgb,var(--dsw-alias-state-error-primary) 5%,var(--dsw-alias-bg-layer-2))}
      .dgs-danger:hover{border-color:var(--dsw-alias-state-error-primary);background:color-mix(in srgb,var(--dsw-alias-state-error-primary) 10%,var(--dsw-alias-bg-layer-2))}
      .dgs-danger:disabled{color:var(--dsw-alias-label-secondary);border-color:var(--dsw-alias-border-l2);background:var(--dsw-alias-bg-layer-2)}
      .dgs-primary:hover{background:linear-gradient(180deg,var(--dsw-alias-brand-primary),color-mix(in srgb,var(--dsw-alias-brand-primary) 86%,var(--dsw-alias-label-primary)));border-color:var(--dsw-alias-brand-primary);box-shadow:0 2px 6px color-mix(in srgb,var(--dsw-alias-brand-primary) 24%,transparent)}
      .dgs-wide{width:100%;margin-top:8px}
      .dgs-actions{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
      .dgs-muted{color:var(--dsw-alias-label-secondary);font-size:11px}
      .dgs-error{color:var(--dsw-alias-state-error-primary);background:color-mix(in srgb,var(--dsw-alias-state-error-primary) 7%,var(--dsw-alias-bg-layer-1));border:1px solid color-mix(in srgb,var(--dsw-alias-state-error-primary) 55%,var(--dsw-alias-border-l1));border-radius:9px;padding:9px 11px;margin:10px 0;white-space:pre-wrap;word-break:break-word;max-height:150px;overflow:auto;font-size:11px}
      .dgs-ok{color:var(--dsw-alias-state-success-primary);background:color-mix(in srgb,var(--dsw-alias-state-success-primary) 8%,var(--dsw-alias-bg-layer-1));border:1px solid color-mix(in srgb,var(--dsw-alias-state-success-primary) 40%,var(--dsw-alias-border-l1));border-radius:9px;padding:7px 10px;margin:10px 0;font-size:11px}
      .dgs-busy{display:flex;align-items:center;gap:7px;color:var(--dsw-alias-label-secondary);font-size:11px;margin:8px 0}
      .dgs-spinner{width:12px;height:12px;border:2px solid color-mix(in srgb,var(--dsw-alias-label-secondary) 30%,transparent);border-top-color:var(--dsw-alias-brand-primary);border-radius:50%;animation:dgs-spin .7s linear infinite}
      @keyframes dgs-spin{to{transform:rotate(360deg)}}
      .dgs-empty-card{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;padding:30px 18px;border:1px dashed color-mix(in srgb,var(--dsw-alias-border-l2) 78%,var(--dsw-alias-brand-primary));border-radius:16px;background:radial-gradient(420px 180px at 50% 0%,color-mix(in srgb,var(--dsw-alias-brand-primary) 7%,transparent),transparent 70%),color-mix(in srgb,var(--dsw-alias-bg-layer-1) 68%,transparent);text-align:center;margin-top:10px}
      .dgs-empty-icon{width:46px;height:46px;border-radius:15px;display:flex;align-items:center;justify-content:center;background:color-mix(in srgb,var(--dsw-alias-brand-primary) 12%,transparent);color:var(--dsw-alias-brand-primary);box-shadow:inset 0 1px 0 color-mix(in srgb,var(--dsw-alias-bg-base) 45%,transparent)}
      .dgs-empty-title{font-size:13.5px;font-weight:700;letter-spacing:-.01em}
      .dgs-empty-hint{font-size:10.5px;color:var(--dsw-alias-label-secondary);max-width:300px;line-height:1.6}
      .dgs-empty{color:var(--dsw-alias-label-secondary);font-size:11px;padding:10px 2px}
      .dgs-tabs{display:grid;grid-template-columns:1fr 1fr;gap:4px;padding:3px;border:1px solid var(--dsw-alias-border-l1);border-radius:10px;background:var(--dsw-alias-bg-base);margin:2px 0 4px}
      .dgs-tabs-3{grid-template-columns:repeat(3,1fr)}
      .dgs-tab{padding-left:4px;padding-right:4px;font-size:10.5px;transition:color .15s ease,background .15s ease,box-shadow .15s ease}
      .dgs-compose{position:relative;display:flex;flex-direction:column;gap:9px;padding:15px;border:1px solid color-mix(in srgb,var(--dsw-alias-brand-primary) 22%,var(--dsw-alias-border-l1));border-radius:16px;background:linear-gradient(135deg,color-mix(in srgb,var(--dsw-alias-brand-primary) 8%,transparent),transparent 62%),linear-gradient(180deg,var(--dsw-alias-bg-layer-1),color-mix(in srgb,var(--dsw-alias-bg-layer-1) 90%,var(--dsw-alias-bg-base)));box-shadow:0 8px 28px color-mix(in srgb,var(--dsw-alias-label-primary) 5%,transparent);margin-bottom:10px;overflow:hidden}
      .dgs-compose::before{content:"";position:absolute;left:0;top:18px;bottom:18px;width:3px;border-radius:0 3px 3px 0;background:linear-gradient(180deg,var(--dsw-alias-brand-primary),color-mix(in srgb,var(--dsw-alias-brand-primary) 20%,transparent));opacity:.8}
      .dgs-compose-head{display:flex;align-items:flex-start;gap:10px;min-width:0;padding-left:5px}
      .dgs-compose-icon{width:30px;height:30px;flex:none;border-radius:10px;display:flex;align-items:center;justify-content:center;background:color-mix(in srgb,var(--dsw-alias-brand-primary) 14%,transparent);color:var(--dsw-alias-brand-primary);box-shadow:inset 0 1px 0 color-mix(in srgb,var(--dsw-alias-bg-base) 45%,transparent)}
      .dgs-compose-title{font-size:13px;font-weight:700;line-height:1.3;letter-spacing:-.01em}
      .dgs-compose-hint{font-size:10.5px;color:var(--dsw-alias-label-secondary);line-height:1.55;margin-top:2px}
      .dgs-compose textarea{width:100%;box-sizing:border-box;min-height:72px;max-height:180px;padding:10px 11px;border:1px solid var(--dsw-alias-border-l2);border-radius:11px;background:color-mix(in srgb,var(--dsw-alias-bg-base) 86%,var(--dsw-alias-bg-layer-1));color:var(--dsw-alias-label-primary);font:inherit;font-size:12px;line-height:1.6;resize:vertical;transition:border-color .15s ease,box-shadow .15s ease}
      .dgs-compose textarea:hover{border-color:color-mix(in srgb,var(--dsw-alias-brand-primary) 38%,var(--dsw-alias-border-l2))}
      .dgs-compose textarea:focus{outline:0;border-color:var(--dsw-alias-brand-primary);box-shadow:0 0 0 3px color-mix(in srgb,var(--dsw-alias-brand-primary) 14%,transparent)}
      .dgs-compose textarea::placeholder{color:var(--dsw-alias-label-secondary);opacity:.65}
      .dgs-compose-actions{display:flex;align-items:center;justify-content:space-between;gap:10px;padding-left:5px}
      .dgs-compose-tip{font-size:10px;color:var(--dsw-alias-label-secondary);min-width:0;font-variant-numeric:tabular-nums}
      .dgs-compose-pending{display:flex;align-items:center;gap:6px;font-size:10.5px;color:var(--dsw-alias-brand-primary);word-break:break-all;padding-left:5px}
      .dgs-compose-count{font-variant-numeric:tabular-nums;opacity:.7}
      .dgs-dropzone{display:flex;flex-direction:row;align-items:center;justify-content:flex-start;gap:9px;padding:10px 12px;border:1.5px dashed var(--dsw-alias-border-l2);border-radius:12px;background:color-mix(in srgb,var(--dsw-alias-bg-layer-1) 44%,transparent);cursor:pointer;text-align:left;transition:border-color .15s ease,background .15s ease;flex-wrap:wrap;margin-bottom:10px}
      .dgs-dropzone:hover,.dgs-dropzone.is-dragging{border-color:color-mix(in srgb,var(--dsw-alias-brand-primary) 65%,var(--dsw-alias-border-l2));background:color-mix(in srgb,var(--dsw-alias-brand-primary) 6%,var(--dsw-alias-bg-layer-1))}
      .dgs-dropzone:focus-visible{outline:2px solid color-mix(in srgb,var(--dsw-alias-brand-primary) 32%,transparent);outline-offset:2px}
      .dgs-dropzone-icon{width:30px;height:30px;flex:none;border-radius:9px;display:flex;align-items:center;justify-content:center;background:color-mix(in srgb,var(--dsw-alias-brand-primary) 9%,transparent);color:var(--dsw-alias-brand-primary)}
      .dgs-dropzone-copy{display:flex;flex-direction:column;gap:2px;flex:1;min-width:0}
      .dgs-dropzone-title{font-size:11.5px;font-weight:650;flex:none}
      .dgs-dropzone-hint{font-size:10px;color:var(--dsw-alias-label-secondary);max-width:none}
      .dgs-dropzone-status{flex-basis:100%;font-size:10px;color:var(--dsw-alias-brand-primary);padding-left:39px;margin-top:-2px}
      .dgs-tab{display:inline-flex;align-items:center;justify-content:center;gap:5px;border:0;background:transparent;color:var(--dsw-alias-label-secondary);border-radius:7px;padding:6px 8px;font:inherit;font-size:11px;font-weight:600;cursor:pointer}
      .dgs-tab:hover{color:var(--dsw-alias-label-primary)}
      .dgs-tab.is-active{background:var(--dsw-alias-bg-layer-1);color:var(--dsw-alias-label-primary);box-shadow:0 1px 2px color-mix(in srgb,var(--dsw-alias-label-primary) 10%,transparent)}
      .dgs-node-list{display:flex;flex-direction:column;gap:3px;max-height:164px;overflow:auto;padding:2px 2px 2px 0;margin-bottom:3px;scrollbar-width:thin}
      .dgs-full .dgs-node-list{max-height:240px}
      .dgs-node-item{display:flex;align-items:center;gap:8px;width:100%;border:1px solid transparent;background:transparent;border-radius:8px;padding:6px 7px;color:var(--dsw-alias-label-primary);font:inherit;font-size:11px;text-align:left;cursor:pointer;min-width:0;transition:background .15s ease,border-color .15s ease}
      .dgs-node-item:hover{background:color-mix(in srgb,var(--dsw-alias-bg-layer-2) 70%,transparent)}
      .dgs-node-item.is-active{background:color-mix(in srgb,var(--dsw-alias-brand-primary) 9%,transparent);border-color:color-mix(in srgb,var(--dsw-alias-brand-primary) 34%,transparent)}
      .dgs-node-dot{width:7px;height:7px;border-radius:2px;background:var(--dsw-alias-border-l2);flex:none;box-shadow:0 0 0 2px color-mix(in srgb,var(--dsw-alias-bg-layer-1) 70%,transparent)}
      .dgs-node-item.is-active .dgs-node-dot{background:var(--dsw-alias-brand-primary);box-shadow:0 0 0 2px color-mix(in srgb,var(--dsw-alias-brand-primary) 18%,transparent)}
      .dgs-node-label{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
      .dgs-node-id{flex:none;color:var(--dsw-alias-label-secondary);font-size:9.5px;font-family:ui-monospace,SFMono-Regular,Consolas,monospace}
      .dgs-edge-main{display:flex;align-items:center;gap:4px;flex:1;min-width:0}
      .dgs-edge-arrow{flex:none;width:11px;text-align:center;color:var(--dsw-alias-brand-primary);font-size:10px;font-weight:700}
      .dgs-edge-tag{flex:none;max-width:78px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;padding:0 4px;border-radius:4px;background:color-mix(in srgb,var(--dsw-alias-brand-primary) 10%,transparent);color:var(--dsw-alias-brand-primary);font-size:9.5px;line-height:1.7}
      .dgs-edge-tag.is-empty{background:var(--dsw-alias-bg-layer-2);color:var(--dsw-alias-label-secondary);font-style:italic}
      .dgs-section-title{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:11px;font-weight:650;margin:10px 0 2px}
      .dgs-section-title:first-child{margin-top:2px}
      .dgs-subhead{font-size:10.5px;color:var(--dsw-alias-label-secondary);margin:10px 0 2px;font-weight:600}
      .dgs-segmented{display:grid;grid-template-columns:1fr 1fr;gap:3px;padding:3px;border:1px solid var(--dsw-alias-border-l1);border-radius:8px;background:var(--dsw-alias-bg-base)}
      .dgs-seg{border:0;background:transparent;color:var(--dsw-alias-label-secondary);border-radius:6px;padding:5px 6px;font:inherit;font-size:10.5px;cursor:pointer}
      .dgs-seg.is-active{background:var(--dsw-alias-bg-layer-1);color:var(--dsw-alias-label-primary);box-shadow:0 1px 2px color-mix(in srgb,var(--dsw-alias-label-primary) 10%,transparent)}
      .dgs-details summary{display:flex;align-items:center;justify-content:space-between;cursor:pointer;color:var(--dsw-alias-label-secondary);font-size:11px;font-weight:600;list-style:none}
      .dgs-details summary::-webkit-details-marker{display:none}
      .dgs-details summary::after{content:"⌄";font-size:13px;line-height:1;transform:translateY(-2px)}
      .dgs-pre{white-space:pre-wrap;word-break:break-word;max-height:190px;overflow:auto;font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:10px;color:var(--dsw-alias-label-secondary);margin:8px 0 0;padding:8px;border-radius:8px;background:var(--dsw-alias-bg-base);border:1px solid var(--dsw-alias-border-l1)}
      .dgs-log-wrap{margin-top:8px;max-height:230px;overflow:auto;padding-right:4px}
      .dgs-log{display:flex;flex-direction:column;gap:5px;font-size:11px;line-height:1.6}
      .dgs-log-title{font-size:12px;font-weight:650;color:var(--dsw-alias-label-primary)}
      .dgs-log-heading{font-size:10.5px;font-weight:650;color:var(--dsw-alias-label-secondary);letter-spacing:.01em;padding-top:7px;border-top:1px solid var(--dsw-alias-border-l1);margin-top:2px}
      .dgs-log-heading:first-child{border-top:0;padding-top:0;margin-top:0}
      .dgs-log-list{display:flex;flex-direction:column;gap:3px;margin:0;padding-left:16px}
      .dgs-log-list li{padding-left:1px}
      .dgs-log-list li::marker{color:var(--dsw-alias-brand-primary)}
      .dgs-log-p{margin:0;color:var(--dsw-alias-label-secondary)}
      .dgs-log-code{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:9.5px;padding:0 4px;border:1px solid var(--dsw-alias-border-l1);border-radius:4px;background:var(--dsw-alias-bg-base);color:var(--dsw-alias-label-primary)}
      .dgs-log-pre{white-space:pre-wrap;word-break:break-word;font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:9.5px;background:var(--dsw-alias-bg-base);border:1px solid var(--dsw-alias-border-l1);border-radius:6px;padding:7px;margin:2px 0}
      .dgs-log-empty{color:var(--dsw-alias-label-secondary);font-size:11px;padding:4px 0}
      .dgs-lightbox{position:fixed;inset:0;z-index:10000;display:flex;align-items:center;justify-content:center;padding:24px;background:color-mix(in srgb,var(--dsw-alias-label-primary) 54%,transparent);backdrop-filter:blur(2px)}
      .dgs-lightbox-panel{width:fit-content;max-width:min(1200px,94vw);max-height:92vh;display:flex;flex-direction:column;overflow:hidden;background:var(--dsw-alias-bg-layer-1);border:1px solid var(--dsw-alias-border-l2);border-radius:16px;box-shadow:0 24px 80px color-mix(in srgb,var(--dsw-alias-label-primary) 35%,transparent)}
      .dgs-lightbox-head{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:10px 12px 10px 16px;border-bottom:1px solid var(--dsw-alias-border-l1)}
      .dgs-lightbox-title{font-size:12px;font-weight:600;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
      .dgs-lightbox-actions{display:flex;align-items:center;gap:6px;flex:none}
      .dgs-lightbox-body{display:flex;align-items:center;justify-content:center;padding:12px;background:var(--dsw-alias-bg-base);overflow:auto}
      .dgs-lightbox-body img{display:block;max-width:100%;max-height:72vh;border-radius:8px;background:#fff}
      .dgs-lightbox-foot{padding:8px 14px;text-align:center;color:var(--dsw-alias-label-secondary);font-size:10.5px}
      .dgs-meta{display:flex;gap:6px;justify-content:space-between;color:var(--dsw-alias-label-secondary);font-size:11px;margin-top:6px;min-width:0}
      .dgs-meta span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
      .dgs-tab-title{font-size:11px;white-space:nowrap}
      .dgs-root::-webkit-scrollbar,.dgs-node-list::-webkit-scrollbar,.dgs-log-wrap::-webkit-scrollbar,.dgs-plan-list::-webkit-scrollbar{width:8px;height:8px}
      .dgs-root::-webkit-scrollbar-thumb,.dgs-node-list::-webkit-scrollbar-thumb,.dgs-log-wrap::-webkit-scrollbar-thumb,.dgs-plan-list::-webkit-scrollbar-thumb{border-radius:999px;background:color-mix(in srgb,var(--dsw-alias-label-secondary) 26%,transparent);border:2px solid transparent;background-clip:padding-box}
      .dgs-root::-webkit-scrollbar-track,.dgs-node-list::-webkit-scrollbar-track,.dgs-log-wrap::-webkit-scrollbar-track,.dgs-plan-list::-webkit-scrollbar-track{background:transparent}
      .dgs-sheet,.dgs-lightbox{animation:dgs-fade .16s ease-out}
      @keyframes dgs-fade{from{opacity:0}to{opacity:1}}
      @media (max-width:760px){.dgs-deck{grid-template-columns:1fr}}
      @media (max-width:600px){
        .dgs-root{padding:12px}
        .dgs-head{padding:14px;gap:10px;border-radius:15px}
        .dgs-head-icon{width:38px;height:38px;border-radius:12px}
        .dgs-title{font-size:15px}
        .dgs-full{padding:20px 16px 34px}
        .dgs-compose-actions{align-items:stretch;flex-direction:column}
        .dgs-compose-actions .dgs-btn{width:100%}
        .dgs-toolbar{flex-wrap:wrap}
        .dgs-toolbar-main{width:100%}
        .dgs-toolbar .dgs-btn{width:100%}
        .dgs-dropzone-copy{flex-basis:calc(100% - 39px)}
        .dgs-preview-foot{align-items:flex-start;flex-direction:column}
        .dgs-path{max-width:100%;text-align:left}
      }
      @media (prefers-reduced-motion:reduce){.dgs-root *{animation-duration:.01ms !important;transition-duration:.01ms !important}}
    `;

    function Icon(props) {
      const size = props && props.size ? props.size : 16;
      return h('svg', {
        viewBox: '0 0 24 24', width: size, height: size, 'aria-hidden': true,
        fill: 'none', stroke: 'currentColor', strokeWidth: 1.8,
        strokeLinecap: 'round', strokeLinejoin: 'round',
      },
        h('rect', { x: 3, y: 4, width: 7, height: 5, rx: 1 }),
        h('rect', { x: 14, y: 4, width: 7, height: 5, rx: 1 }),
        h('rect', { x: 8.5, y: 15, width: 7, height: 5, rx: 1 }),
        h('path', { d: 'M10 6.5h4M6.5 9v4.5h5M17.5 9v4.5h-5' }),
      );
    }

    function Glyph(props) {
      const name = props && props.name;
      const size = props && props.size ? props.size : 16;
      const common = {
        viewBox: '0 0 24 24', width: size, height: size, 'aria-hidden': true,
        fill: 'none', stroke: 'currentColor', strokeWidth: 1.8,
        strokeLinecap: 'round', strokeLinejoin: 'round',
      };
      const icon = {
        diagram: [
          h('rect', { key: 'a', x: 3, y: 4, width: 7, height: 5, rx: 1 }),
          h('rect', { key: 'b', x: 14, y: 4, width: 7, height: 5, rx: 1 }),
          h('rect', { key: 'c', x: 8.5, y: 15, width: 7, height: 5, rx: 1 }),
          h('path', { key: 'd', d: 'M10 6.5h4M6.5 9v4.5h5M17.5 9v4.5h-5' }),
        ],
        refresh: [
          h('path', { key: 'a', d: 'M20 11a8 8 0 1 1-2.3-5.7' }),
          h('path', { key: 'b', d: 'M20 4v5h-5' }),
        ],
        undo: [
          h('path', { key: 'a', d: 'M9 7 4 12l5 5' }),
          h('path', { key: 'b', d: 'M4 12h9a5 5 0 0 1 5 5v1' }),
        ],
        preview: [
          h('path', { key: 'a', d: 'M2.5 12S6 6 12 6s9.5 6 9.5 6-3.5 6-9.5 6-9.5-6-9.5-6Z' }),
          h('circle', { key: 'b', cx: 12, cy: 12, r: 2.6 }),
        ],
        trash: [
          h('path', { key: 'a', d: 'M4 7h16M9 7V4h6v3M7 7l1 13h8l1-13M10 11v6M14 11v6' }),
        ],
        image: [
          h('rect', { key: 'a', x: 3, y: 4, width: 18, height: 16, rx: 2 }),
          h('circle', { key: 'b', cx: 8.5, cy: 9, r: 1.5 }),
          h('path', { key: 'c', d: 'm4 17 5-5 4 4 3-3 4 4' }),
        ],
        spark: [
          h('path', { key: 'a', d: 'm12 3 1.7 4.6L18 9.5l-4.3 1.9L12 16l-1.7-4.6L6 9.5l4.3-1.9L12 3Z' }),
          h('path', { key: 'b', d: 'M18.5 15.5 19.3 18l2.2.8-2.2.8-.8 2.4-.8-2.4-2.2-.8 2.2-.8.8-2.5Z' }),
        ],
        open: [
          h('path', { key: 'a', d: 'M14 4h6v6' }),
          h('path', { key: 'b', d: 'M20 4 11 13' }),
          h('path', { key: 'c', d: 'M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5' }),
        ],
        check: [h('path', { key: 'a', d: 'm5 12 4 4L19 6' })],
        warn: [
          h('path', { key: 'a', d: 'M12 3 2.8 20h18.4L12 3Z' }),
          h('path', { key: 'b', d: 'M12 9v5M12 17h.01' }),
        ],
        node: [
          h('rect', { key: 'a', x: 3, y: 4, width: 8, height: 6, rx: 1.5 }),
          h('rect', { key: 'b', x: 13, y: 14, width: 8, height: 6, rx: 1.5 }),
          h('path', { key: 'c', d: 'M11 7h4a2 2 0 0 1 2 2v5' }),
        ],
        edge: [
          h('path', { key: 'a', d: 'M4 18 20 6' }),
          h('path', { key: 'b', d: 'M14.5 6H20v5.5' }),
        ],
      }[name] || [];
      return h('svg', common, icon);
    }

    async function api(path, params, init) {
      const qs = new URLSearchParams(params || {}).toString();
      const res = await fetch(`${API}/${path}${qs ? `?${qs}` : ''}`, {
        credentials: 'same-origin',
        ...(init || {}),
      });
      let data;
      try { data = await res.json(); } catch { data = { ok: false, error: `HTTP ${res.status}` }; }
      if (!res.ok || data.ok === false) throw new Error(data.error || `HTTP ${res.status}`);
      return data;
    }

    function getCwd(ctx, sessionId) {
      try {
        const sessions = ctx.get('sessions');
        const snap = sessions && sessions.list && typeof sessions.list.getSnapshot === 'function'
          ? sessions.list.getSnapshot()
          : undefined;
        const byId = snap && snap.byId && typeof snap.byId === 'object' ? snap.byId : {};
        const item = sessionId ? byId[sessionId] : undefined;
        if (item && typeof item.cwd === 'string' && item.cwd) return item.cwd;
        for (const value of Object.values(byId)) {
          if (value && typeof value.cwd === 'string' && value.cwd) return value.cwd;
        }
        return '';
      } catch {
        return '';
      }
    }

    function inlineMarkdown(value) {
      const parts = String(value || '').split(/(`[^`]+`|\*\*[^*]+\*\*)/g).filter(Boolean);
      return parts.map((part, index) => {
        if (part.startsWith('`') && part.endsWith('`')) {
          return h('code', { key: index, className: 'dgs-log-code' }, part.slice(1, -1));
        }
        if (part.startsWith('**') && part.endsWith('**')) {
          return h('strong', { key: index }, part.slice(2, -2));
        }
        return h(React.Fragment, { key: index }, part);
      });
    }

    function renderChangelog(text) {
      const lines = String(text || '').replace(/\r\n/g, '\n').split('\n');
      if (!text || !text.trim()) return h('div', { className: 'dgs-log-empty' }, '—');
      const blocks = [];
      let list = [];
      let code = [];
      let inCode = false;
      const flushList = () => {
        if (!list.length) return;
        blocks.push(h('ul', { key: `ul-${blocks.length}`, className: 'dgs-log-list' },
          list.map((item, index) => h('li', { key: index }, inlineMarkdown(item)))));
        list = [];
      };
      const flushCode = () => {
        if (!code.length) return;
        blocks.push(h('pre', { key: `pre-${blocks.length}`, className: 'dgs-log-pre' }, code.join('\n')));
        code = [];
      };
      lines.forEach((line, index) => {
        if (/^```/.test(line.trim())) {
          flushList();
          if (inCode) { flushCode(); inCode = false; } else { inCode = true; }
          return;
        }
        if (inCode) { code.push(line); return; }
        if (/^##\s+/.test(line)) {
          flushList();
          blocks.push(h('div', { key: `h-${index}`, className: 'dgs-log-heading' }, inlineMarkdown(line.replace(/^##\s+/, ''))));
          return;
        }
        if (/^#\s+/.test(line)) {
          flushList();
          blocks.push(h('div', { key: `t-${index}`, className: 'dgs-log-title' }, inlineMarkdown(line.replace(/^#\s+/, ''))));
          return;
        }
        if (/^\s*[-*]\s+/.test(line)) {
          list.push(line.replace(/^\s*[-*]\s+/, ''));
          return;
        }
        if (line.trim() === '') { flushList(); return; }
        flushList();
        blocks.push(h('p', { key: `p-${index}`, className: 'dgs-log-p' }, inlineMarkdown(line)));
      });
      flushList();
      flushCode();
      return h('div', { className: 'dgs-log' }, blocks);
    }

    function parseEdgeLines(value) {
      return String(value || '')
        .split(/\n+/)
        .map((line) => line.trim())
        .filter(Boolean)
        .map((line) => line.split(/\s*(?:->|→)\s*/))
        .filter((parts) => parts.length >= 2 && parts[0] && parts[1])
        .map((parts) => ({ from: parts[0], to: parts[1] }));
    }

    function numberList(value) {
      return String(value || '')
        .split(/[,，\s]+/)
        .filter(Boolean)
        .map((item) => Number(item))
        .filter((item) => Number.isFinite(item) && item > 0);
    }

    function Studio(props) {
      const { sessionId, getCwd: readCwd, t, full, openSession } = props;
      const [root, setRoot] = useState(() => readCwd(sessionId) || '');
      const [diagrams, setDiagrams] = useState([]);
      const [slug, setSlug] = useState('');
      const [blueprint, setBlueprint] = useState(null);
      const [files, setFiles] = useState({});
      const [changelog, setChangelog] = useState('');
      const [layout, setLayout] = useState(null);
      const [history, setHistory] = useState([]);
      const [panelTab, setPanelTab] = useState('node');
      const [version, setVersion] = useState(Date.now());
      const [nodeId, setNodeId] = useState('');
      const [edgeId, setEdgeId] = useState('');
      const [label, setLabel] = useState('');
      const [col, setCol] = useState('');
      const [row, setRow] = useState('');
      const [nodeShape, setNodeShape] = useState('rect');
      const [nodeFont, setNodeFont] = useState('');
      const [edgeArrow, setEdgeArrow] = useState('end');
      const [edgeStyle, setEdgeStyle] = useState('solid');
      const [edgeLabel, setEdgeLabel] = useState('');
      const [busy, setBusy] = useState(false);
      const [error, setError] = useState('');
      const [toast, setToast] = useState('');
      const [imgError, setImgError] = useState(false);
      const [lightboxOpen, setLightboxOpen] = useState(false);
      const [doctor, setDoctor] = useState(null);
      const [doctorLoading, setDoctorLoading] = useState(false);
      const [doctorExpanded, setDoctorExpanded] = useState(false);
      const [specOpen, setSpecOpen] = useState(false);
      const [specDraft, setSpecDraft] = useState(null);
      const [repairOpen, setRepairOpen] = useState(false);
      const [repairText, setRepairText] = useState('');
      const [repairScope, setRepairScope] = useState('structure');
      const [repairPending, setRepairPending] = useState(false);
      const [repairPlan, setRepairPlan] = useState(null);
      const [repairSelected, setRepairSelected] = useState([]);
      const [repairError, setRepairError] = useState('');
      const [canvasPreset, setCanvasPreset] = useState('16:9');
      const [globalLayout, setGlobalLayout] = useState('grid');
      const [globalColumns, setGlobalColumns] = useState('');
      const [globalRows, setGlobalRows] = useState('');
      const [gapX, setGapX] = useState('');
      const [gapY, setGapY] = useState('');
      const [marginTop, setMarginTop] = useState('');
      const [marginRight, setMarginRight] = useState('');
      const [marginBottom, setMarginBottom] = useState('');
      const [marginLeft, setMarginLeft] = useState('');
      const [globalFont, setGlobalFont] = useState('');
      const [globalStroke, setGlobalStroke] = useState('');
      const [globalEdge, setGlobalEdge] = useState('');
      const [profile, setProfile] = useState('textbook');
      const [dragging, setDragging] = useState(false);
      const [pendingSlug, setPendingSlug] = useState('');
      const [pendingKind, setPendingKind] = useState('');
      const [generateText, setGenerateText] = useState('');
      const fileInputRef = useRef(null);

      useEffect(() => {
        const next = readCwd(sessionId) || '';
        setRoot(next);
        setSlug('');
        setDiagrams([]);
        setBlueprint(null);
        setLayout(null);
        setHistory([]);
        setPendingSlug('');
        setPendingKind('');
        setGenerateText('');
        setDoctor(null);
        setSpecOpen(false);
        setRepairOpen(false);
        setRepairPlan(null);
        setRepairError('');
      }, [sessionId, readCwd]);

      useEffect(() => {
        if (root) return undefined;
        let tries = 0;
        const timer = setInterval(() => {
          const next = readCwd(sessionId) || '';
          if (next) {
            setRoot(next);
            clearInterval(timer);
          } else if (++tries >= 12) {
            clearInterval(timer);
          }
        }, 500);
        return () => clearInterval(timer);
      }, [root, sessionId, readCwd]);

      const loadList = useCallback(async (announce) => {
        if (!root) return;
        setBusy(true);
        setError('');
        try {
          const data = await api('list', { root });
          const items = Array.isArray(data.diagrams) ? data.diagrams : [];
          setDiagrams(items);
          setSlug((prev) => (items.some((item) => item.slug === prev) ? prev : (items[0] ? items[0].slug : '')));
          if (items.length === 0) {
            setBlueprint(null);
            setFiles({});
            setChangelog('');
            setLayout(null);
            setDoctor(null);
          }
          if (announce) setToast('');
        } catch (err) {
          setError(String(err && err.message ? err.message : err));
          setDiagrams([]);
        } finally {
          setBusy(false);
        }
      }, [root]);

      useEffect(() => { loadList(false); }, [loadList]);

      const loadBlueprint = useCallback(async (nextSlug, announce) => {
        if (!root || !nextSlug) return;
        setBusy(true);
        setError('');
        try {
          const data = await api('blueprint', { root, slug: nextSlug });
          setBlueprint(data.blueprint || null);
          setFiles(data.files || {});
          setChangelog(data.changelog || '');
          setVersion(Date.now());
          try {
            const layoutData = await api('layout', { root, slug: nextSlug });
            setLayout(layoutData || null);
          } catch {
            setLayout(null);
          }
          setDoctorLoading(true);
          try {
            const doc = await api('doctor', { root, slug: nextSlug });
            setDoctor(doc || null);
          } catch {
            setDoctor(null);
          } finally {
            setDoctorLoading(false);
          }
          if (announce) setToast(t('saved'));
        } catch (err) {
          setError(String(err && err.message ? err.message : err));
          setBlueprint(null);
        } finally {
          setBusy(false);
        }
      }, [root, t]);

      useEffect(() => {
        if (slug) loadBlueprint(slug, false);
      }, [slug, loadBlueprint]);

      useEffect(() => {
        setHistory([]);
        setDoctor(null);
        setDoctorExpanded(false);
        setRepairPlan(null);
        setRepairError('');
      }, [slug]);

      useEffect(() => {
        if (!pendingSlug || !root) return undefined;
        let alive = true;
        const tick = async () => {
          try {
            const data = await api('list', { root });
            if (!alive) return;
            const items = Array.isArray(data.diagrams) ? data.diagrams : [];
            setDiagrams(items);
            if (items.some((item) => item.slug === pendingSlug)) {
              setSlug(pendingSlug);
              setPendingSlug('');
              setToast(t(pendingKind === 'generate' ? 'generateReady' : 'referenceReady'));
              setPendingKind('');
            }
          } catch {
            // The agent may still be writing the blueprint; keep polling.
          }
        };
        tick();
        const timer = setInterval(tick, 3000);
        const stop = setTimeout(() => {
          clearInterval(timer);
          if (alive) {
            setPendingSlug('');
            setPendingKind('');
          }
        }, 120_000);
        return () => {
          alive = false;
          clearInterval(timer);
          clearTimeout(stop);
        };
      }, [pendingSlug, pendingKind, root, t]);

      useEffect(() => {
        if (!repairPending || !root || !slug) return undefined;
        let alive = true;
        const tick = async () => {
          try {
            const data = await api('plan', { root, slug });
            if (!alive) return;
            if (data.error) {
              setRepairError(String(data.error));
              setRepairPending(false);
              return;
            }
            if (data.plan) {
              setRepairPlan(data.plan);
              setRepairSelected(Array.isArray(data.plan.operations) ? data.plan.operations.map((_, index) => index) : []);
              setRepairPending(false);
            }
          } catch {
            // The agent is still writing the plan.
          }
        };
        tick();
        const timer = setInterval(tick, 2000);
        const stop = setTimeout(() => {
          if (alive) {
            setRepairPending(false);
            setRepairError(t('repairTimeout'));
          }
        }, 90_000);
        return () => {
          alive = false;
          clearInterval(timer);
          clearTimeout(stop);
        };
      }, [repairPending, root, slug, t]);

      const nodes = useMemo(() => (blueprint && blueprint.block && Array.isArray(blueprint.block.nodes) ? blueprint.block.nodes : []), [blueprint]);
      const edges = useMemo(() => (blueprint && blueprint.block && Array.isArray(blueprint.block.edges) ? blueprint.block.edges : []), [blueprint]);
      const canRender = useMemo(() => {
        if (!blueprint || !blueprint.circuit || !Array.isArray(blueprint.circuit.components)) return true;
        return blueprint.circuit.components.every((comp) => KNOWN_SYMBOLS.has(String(comp.type || '')));
      }, [blueprint]);
      const overlayNodes = useMemo(() => {
        if (!layout || !layout.nodes || !blueprint || !blueprint.block) return [];
        return nodes.filter((node) => layout.nodes[node.id]);
      }, [layout, blueprint, nodes]);

      useEffect(() => {
        if (nodes.length === 0) { setNodeId(''); return; }
        if (!nodes.some((node) => node.id === nodeId)) setNodeId(nodes[0].id);
      }, [nodes, nodeId]);

      useEffect(() => {
        if (edges.length === 0) { setEdgeId(''); return; }
        if (!edges.some((edge) => edge.id === edgeId)) setEdgeId(edges[0].id);
      }, [edges, edgeId]);

      useEffect(() => {
        const node = nodes.find((item) => item.id === nodeId);
        if (!node) return;
        setLabel(node.label || '');
        setCol(node.col === undefined ? '' : String(node.col));
        setRow(node.row === undefined ? '' : String(node.row));
        setNodeShape(node.shape || (node.kind === 'decision' ? 'diamond' : (node.kind === 'start' || node.kind === 'end' ? 'rounded' : 'rect')));
        setNodeFont(node.fontSize === undefined ? '' : String(node.fontSize));
      }, [nodeId, nodes]);

      useEffect(() => {
        const edge = edges.find((item) => item.id === edgeId);
        if (!edge) return;
        setEdgeArrow(edge.arrow || 'end');
        setEdgeStyle(edge.style || 'solid');
        setEdgeLabel(edge.label || '');
      }, [edgeId, edges]);

      useEffect(() => {
        if (!blueprint) return;
        const meta = blueprint.meta || {};
        const block = blueprint.block || {};
        const style = meta.style || {};
        setGlobalLayout(block.layout || 'grid');
        setGlobalColumns(Array.isArray(block.columns) ? block.columns.join(', ') : '');
        setGlobalRows(Array.isArray(block.rows) ? block.rows.join(', ') : '');
        setGapX(block.gapX === undefined ? '' : String(block.gapX));
        setGapY(block.gapY === undefined ? '' : String(block.gapY));
        const margin = block.margin || {};
        setMarginTop(margin.top === undefined ? '' : String(margin.top));
        setMarginRight(margin.right === undefined ? '' : String(margin.right));
        setMarginBottom(margin.bottom === undefined ? '' : String(margin.bottom));
        setMarginLeft(margin.left === undefined ? '' : String(margin.left));
        setProfile(meta.profile || 'textbook');
        setGlobalFont(style.fontSize === undefined ? '34' : String(style.fontSize));
        setGlobalStroke(style.strokeWidth === undefined ? '2' : String(style.strokeWidth));
        setGlobalEdge(style.edgeWidth === undefined ? '2' : String(style.edgeWidth));
        const canvas = meta.canvas || {};
        const ratio = Number(canvas.width || 1600) / Number(canvas.height || 900);
        setCanvasPreset(ratio >= 1.6 ? '16:9' : ratio >= 1.2 ? '4:3' : '3:4');
      }, [blueprint]);

      useEffect(() => {
        setImgError(false);
      }, [slug, version, files.png]);

      useEffect(() => {
        if (!lightboxOpen) return undefined;
        const onKey = (event) => { if (event.key === 'Escape') setLightboxOpen(false); };
        window.addEventListener('keydown', onKey);
        return () => window.removeEventListener('keydown', onKey);
      }, [lightboxOpen]);

      useEffect(() => {
        setLightboxOpen(false);
      }, [slug]);

      const current = diagrams.find((item) => item.slug === slug) || null;
      const pngName = files.png || (current && current.png) || '';
      const png = imgError ? '' : pngName;
      const previewSrc = png && root && slug
        ? `${API}/file?root=${encodeURIComponent(root)}&slug=${encodeURIComponent(slug)}&name=${encodeURIComponent(png)}&v=${version}`
        : '';
      const fileHref = (name) => name && root && slug
        ? `${API}/file?root=${encodeURIComponent(root)}&slug=${encodeURIComponent(slug)}&name=${encodeURIComponent(name)}&v=${version}`
        : '';
      const lightboxSrc = pngName ? fileHref(pngName) : '';

      async function patch(body) {
        if (!root || !slug) return false;
        const before = blueprint;
        setBusy(true);
        setError('');
        setToast('');
        try {
          const data = await api('patch', {}, {
            method: 'POST',
            headers: { 'content-type': 'application/json' },
            body: JSON.stringify({ root, slug, ...body }),
          });
          if (before) setHistory((prev) => [...prev.slice(-19), before]);
          setChangelog(data.changelog || '');
          setFiles(data.files || files);
          setVersion(data.version || Date.now());
          setToast(t('saved'));
          await loadBlueprint(slug, false);
          return true;
        } catch (err) {
          setError(String(err && err.message ? err.message : err));
          return false;
        } finally {
          setBusy(false);
        }
      }

      async function rerender() {
        if (!root || !slug) return;
        setBusy(true);
        setError('');
        setToast('');
        try {
          const data = await api('render', {}, {
            method: 'POST',
            headers: { 'content-type': 'application/json' },
            body: JSON.stringify({ root, slug }),
          });
          setChangelog(data.changelog || '');
          setFiles(data.files || files);
          setVersion(data.version || Date.now());
          setToast(t('saved'));
        } catch (err) {
          setError(String(err && err.message ? err.message : err));
        } finally {
          setBusy(false);
        }
      }

      async function undo() {
        if (!root || !slug || history.length === 0) return;
        const prev = history[history.length - 1];
        setBusy(true);
        setError('');
        setToast('');
        try {
          const data = await api('replace', {}, {
            method: 'POST',
            headers: { 'content-type': 'application/json' },
            body: JSON.stringify({ root, slug, blueprint: prev, message: t('undo') }),
          });
          setHistory((items) => items.slice(0, -1));
          setChangelog(data.changelog || '');
          setFiles(data.files || files);
          setVersion(data.version || Date.now());
          setToast(t('undo'));
          await loadBlueprint(slug, false);
        } catch (err) {
          setError(String(err && err.message ? err.message : err));
        } finally {
          setBusy(false);
        }
      }

      const applyLabel = () => {
        if (!nodeId) { setError(t('noNode')); return; }
        patch({ op: 'set_label', id: nodeId, value: label });
      };
      const applyMove = () => {
        if (!nodeId) { setError(t('noNode')); return; }
        patch({ op: 'move_node', id: nodeId, col: col === '' ? undefined : Number(col), row: row === '' ? undefined : Number(row) });
      };
      const applyStyle = () => {
        if (!nodeId) { setError(t('noNode')); return; }
        const style = { shape: nodeShape };
        if (nodeFont !== '') style.fontSize = Number(nodeFont);
        patch({ op: 'set_style', target: `node:${nodeId}`, style });
      };
      const applyEdge = () => {
        if (!edgeId) { setError(t('noEdge')); return; }
        patch({ op: 'set_edge', id: edgeId, arrow: edgeArrow, style: edgeStyle, label: edgeLabel });
      };

      const applyGlobal = () => {
        const canvases = {
          '16:9': { width: 1600, height: 900 },
          '4:3': { width: 1440, height: 1080 },
          '3:4': { width: 1200, height: 1600 },
        };
        const columns = numberList(globalColumns);
        const rows = numberList(globalRows);
        if (globalLayout === 'grid' && (columns.length === 0 || rows.length === 0)) {
          setError(t('gridNeedsSizes'));
          return;
        }
        const style = {};
        if (globalFont !== '' && Number.isFinite(Number(globalFont))) style.fontSize = Number(globalFont);
        if (globalStroke !== '' && Number.isFinite(Number(globalStroke))) style.strokeWidth = Number(globalStroke);
        if (globalEdge !== '' && Number.isFinite(Number(globalEdge))) style.edgeWidth = Number(globalEdge);
        const global = {
          canvas: canvases[canvasPreset] || canvases['16:9'],
          layout: globalLayout,
          profile,
          style,
        };
        if (globalLayout === 'grid') {
          global.columns = columns;
          global.rows = rows;
        }
        for (const key of ['gapX', 'gapY']) {
          const raw = key === 'gapX' ? gapX : gapY;
          if (raw !== '' && Number.isFinite(Number(raw))) global[key] = Number(raw);
        }
        const margin = {};
        for (const [key, raw] of [['top', marginTop], ['right', marginRight], ['bottom', marginBottom], ['left', marginLeft]]) {
          if (raw !== '' && Number.isFinite(Number(raw))) margin[key] = Number(raw);
        }
        if (Object.keys(margin).length > 0) global.margin = margin;
        patch({ op: 'set_global', global });
      };

      async function deleteDiagram() {
        if (!root || !slug || busy) return;
        const message = t('deleteConfirm').replace('{slug}', slug);
        if (typeof window === 'undefined' || typeof window.confirm !== 'function' || !window.confirm(message)) return;
        setBusy(true);
        setError('');
        setToast('');
        try {
          await api('delete', {}, {
            method: 'POST',
            headers: { 'content-type': 'application/json' },
            body: JSON.stringify({ root, slug, confirm: true }),
          });
          await loadList(false);
          setToast(t('deleteDone'));
        } catch (err) {
          setError(String(err && err.message ? err.message : err));
        } finally {
          setBusy(false);
        }
      }

      async function generateDiagram() {
        if (busy || pendingSlug) return;
        if (!root) {
          setError(t('noRoot'));
          return;
        }
        const text = generateText.trim();
        if (!text) {
          setError(t('generateEmpty'));
          return;
        }
        setBusy(true);
        setError('');
        setToast('');
        try {
          const data = await api('generate', {}, {
            method: 'POST',
            headers: { 'content-type': 'application/json' },
            body: JSON.stringify({ root, sessionId, text }),
          });
          setPendingSlug(data.slug);
          setPendingKind('generate');
          setToast(t('generateSent'));
          setGenerateText('');
          if (data.sessionId) openSession(data.sessionId);
        } catch (err) {
          setError(String(err && err.message ? err.message : err));
        } finally {
          setBusy(false);
        }
      }

      async function uploadReference(file) {
        if (!file) return;
        if (!/^image\/(png|jpeg|webp|gif)$/i.test(file.type || '')) {
          setError(t('referenceNeedsImage'));
          return;
        }
        if (file.size > 10 * 1024 * 1024) {
          setError(t('referenceTooLarge'));
          return;
        }
        if (!root) {
          setError(t('noRoot'));
          return;
        }
        setBusy(true);
        setError('');
        setToast('');
        try {
          const dataUrl = await new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.onload = () => resolve(String(reader.result || ''));
            reader.onerror = () => reject(new Error('read image failed'));
            reader.readAsDataURL(file);
          });
          const data = await api('reference', {}, {
            method: 'POST',
            headers: { 'content-type': 'application/json' },
            body: JSON.stringify({ root, sessionId, name: file.name, dataUrl }),
          });
          setPendingSlug(data.slug);
          setPendingKind('reference');
          setToast(t('referenceSent'));
        } catch (err) {
          setError(String(err && err.message ? err.message : err));
        } finally {
          setBusy(false);
          setDragging(false);
        }
      }

      const spec = (doctor && !doctor.specMissing ? doctor.spec : null) || (blueprint && blueprint.spec) || null;

      function localSpec() {
        const meta = (blueprint && blueprint.meta) || {};
        const block = (blueprint && blueprint.block) || {};
        return {
          intent: String(meta.title || (current && current.title) || ''),
          diagramType: String(meta.diagram || (blueprint && blueprint.block ? 'block' : 'timing')),
          mustNodes: nodes.map((node) => String(node.id)),
          mustEdges: edges.map((edge) => ({ from: String(edge.from), to: String(edge.to) })),
          groups: (block.groups || []).map((group, index) => ({
            id: String(group.id || `group-${index}`),
            label: String(group.label || ''),
            members: (group.nodes || []).map(String),
          })),
          constraints: {
            direction: String(block.direction || 'left-right'),
            maxNodes: Math.max(12, nodes.length),
            maxEdgeCrossings: 0,
            requireEdgeLabels: false,
          },
        };
      }

      function openSpecEditor() {
        setError('');
        const raw = JSON.parse(JSON.stringify(spec || localSpec()));
        setSpecDraft({
          ...raw,
          intent: String(raw.intent || ''),
          mustNodes: Array.isArray(raw.mustNodes) ? raw.mustNodes.map(String) : [],
          mustEdges: Array.isArray(raw.mustEdges)
            ? raw.mustEdges.filter((edge) => edge && edge.from && edge.to).map((edge) => ({ from: String(edge.from), to: String(edge.to) }))
            : [],
          groups: Array.isArray(raw.groups) ? raw.groups : [],
          constraints: {
            direction: 'left-right',
            maxNodes: Math.max(12, nodes.length),
            maxEdgeCrossings: 0,
            requireEdgeLabels: false,
            ...(raw.constraints && typeof raw.constraints === 'object' ? raw.constraints : {}),
          },
        });
        setSpecOpen(true);
      }

      async function refreshDoctor() {
        if (!root || !slug) return;
        setDoctorLoading(true);
        try {
          const doc = await api('doctor', { root, slug });
          setDoctor(doc || null);
        } catch (err) {
          setError(String(err && err.message ? err.message : err));
        } finally {
          setDoctorLoading(false);
        }
      }

      async function saveSpec() {
        if (!specDraft) return;
        const ok = await patch({ op: 'set_spec', spec: specDraft });
        if (ok) setSpecOpen(false);
      }

      function updateSpecField(key, value) {
        setSpecDraft((prev) => (prev ? { ...prev, [key]: value } : prev));
      }

      function updateSpecConstraint(key, value) {
        setSpecDraft((prev) => (prev ? { ...prev, constraints: { ...(prev.constraints || {}), [key]: value } } : prev));
      }

      function describeOperation(op) {
        if (!op || typeof op !== 'object') return '—';
        if (op.op === 'set_label') return `${t('opSetLabel')} ${op.id} → ${op.value}`;
        if (op.op === 'move_node') return `${t('opMove')} ${op.id} · ${t('col')} ${op.col ?? '—'} / ${t('row')} ${op.row ?? '—'}`;
        if (op.op === 'set_edge') return `${t('opEdge')} ${op.id}${op.label ? ` · ${op.label}` : ''}`;
        if (op.op === 'set_style') return `${t('opStyle')} ${op.target || ''}`;
        if (op.op === 'set_global') return t('opGlobal');
        if (op.op === 'set_spec') return t('opSpec');
        if (op.op === 'add_group') return `${t('opAddGroup')} ${(op.group && op.group.id) || op.id || ''}`;
        if (op.op === 'remove_group') return `${t('opRemoveGroup')} ${op.id || ''}`;
        return op.op || '—';
      }

      function jumpIssue(issue) {
        const target = (issue && issue.target) || {};
        if (target.type === 'edge') {
          setEdgeId(String(target.id || ''));
          setPanelTab('edge');
        } else if (target.type === 'node') {
          setNodeId(String(target.id || ''));
          setPanelTab('node');
        }
      }

      async function requestPlan() {
        if (!root || !slug) return;
        if (!repairText.trim()) {
          setRepairError(t('repairEmpty'));
          return;
        }
        setRepairPending(true);
        setRepairPlan(null);
        setRepairSelected([]);
        setRepairError('');
        try {
          await api('repair', {}, {
            method: 'POST',
            headers: { 'content-type': 'application/json' },
            body: JSON.stringify({ root, slug, sessionId, text: repairText, scope: repairScope }),
          });
          setToast(t('repairSent'));
        } catch (err) {
          setRepairPending(false);
          setRepairError(String(err && err.message ? err.message : err));
        }
      }

      async function applyRepair() {
        if (!repairPlan || !Array.isArray(repairPlan.operations)) return;
        const operations = repairPlan.operations.filter((_, index) => repairSelected.includes(index));
        if (operations.length === 0) {
          setRepairError(t('planEmpty'));
          return;
        }
        setBusy(true);
        setRepairError('');
        try {
          await api('apply-plan', {}, {
            method: 'POST',
            headers: { 'content-type': 'application/json' },
            body: JSON.stringify({ root, slug, operations }),
          });
          setRepairOpen(false);
          setRepairPlan(null);
          setToast(t('saved'));
          await loadBlueprint(slug, false);
        } catch (err) {
          setRepairError(String(err && err.message ? err.message : err));
        } finally {
          setBusy(false);
        }
      }

      const canEditBlock = !!(blueprint && blueprint.block);
      const referencePending = !!(pendingSlug && pendingKind === 'reference');

      const nodeForm = h('div', { className: 'dgs-form' },
        h('div', { className: 'dgs-section-title' },
          h('span', null, t('nodeSection')),
          h('span', { className: 'dgs-muted' }, String(nodes.length)),
        ),
        nodes.length
          ? h('div', { className: 'dgs-node-list' },
              nodes.map((node) => h('button', {
                key: node.id,
                type: 'button',
                className: `dgs-node-item${node.id === nodeId ? ' is-active' : ''}`,
                onClick: () => { setNodeId(node.id); setPanelTab('node'); },
                title: node.label || node.id,
              },
                h('span', { className: 'dgs-node-dot' }),
                h('span', { className: 'dgs-node-label' }, node.label || node.id),
                h('span', { className: 'dgs-node-id' }, node.id),
              )),
            )
          : h('div', { className: 'dgs-empty' }, t('noNode')),
        h('label', { className: 'dgs-label' }, t('label')),
        h('input', {
          className: 'dgs-input',
          value: label,
          disabled: busy || !nodeId,
          placeholder: t('label'),
          onChange: (event) => setLabel(event.target.value),
          onKeyDown: (event) => { if (event.key === 'Enter') applyLabel(); },
        }),
        h('button', { className: 'dgs-btn dgs-primary dgs-wide', onClick: applyLabel, disabled: busy || !nodeId },
          h(Glyph, { name: 'check', size: 12 }), t('applyText')),
        h('div', { className: 'dgs-subhead' }, t('position')),
        h('div', { className: 'dgs-grid2' },
          h('div', null,
            h('label', { className: 'dgs-label' }, t('col')),
            h('input', { className: 'dgs-input', type: 'number', min: 1, value: col, disabled: busy, onChange: (event) => setCol(event.target.value) }),
          ),
          h('div', null,
            h('label', { className: 'dgs-label' }, t('row')),
            h('input', { className: 'dgs-input', type: 'number', min: 1, value: row, disabled: busy, onChange: (event) => setRow(event.target.value) }),
          ),
        ),
        h('button', { className: 'dgs-btn dgs-wide', onClick: applyMove, disabled: busy || !nodeId },
          h(Glyph, { name: 'node', size: 13 }), t('applyMove')),
        h('div', { className: 'dgs-subhead' }, t('styleSection')),
        h('div', { className: 'dgs-grid2' },
          h('div', null,
            h('label', { className: 'dgs-label' }, t('shape')),
            h('select', { className: 'dgs-select', value: nodeShape, disabled: busy, onChange: (event) => setNodeShape(event.target.value) },
              h('option', { value: 'rect' }, t('rect')),
              h('option', { value: 'rounded' }, t('rounded')),
              h('option', { value: 'diamond' }, t('diamond')),
            ),
          ),
          h('div', null,
            h('label', { className: 'dgs-label' }, t('fontSize')),
            h('input', { className: 'dgs-input', type: 'number', min: 12, max: 80, value: nodeFont, disabled: busy, onChange: (event) => setNodeFont(event.target.value) }),
          ),
        ),
        h('button', { className: 'dgs-btn dgs-wide', onClick: applyStyle, disabled: busy || !nodeId },
          h(Glyph, { name: 'spark', size: 13 }), t('applyStyle')),
      );

      const nodeLabel = (id) => {
        const node = nodes.find((item) => String(item.id) === String(id));
        return node ? (node.label || node.id) : String(id);
      };
      const arrowSymbol = (arrow) => ({ both: '↔', start: '←', end: '→', none: '—' }[arrow || 'end'] || '→');

      const edgeForm = h('div', { className: 'dgs-form' },
        h('div', { className: 'dgs-section-title' },
          h('span', null, t('edgeSection')),
          h('span', { className: 'dgs-muted' }, String(edges.length)),
        ),
        edges.length
          ? h('div', { className: 'dgs-node-list' },
              edges.map((edge) => h('button', {
                key: edge.id,
                type: 'button',
                className: `dgs-node-item${edge.id === edgeId ? ' is-active' : ''}`,
                onClick: () => { setEdgeId(edge.id); setPanelTab('edge'); },
                title: `${edge.id}: ${nodeLabel(edge.from)} ${arrowSymbol(edge.arrow)} ${nodeLabel(edge.to)}${edge.label ? ` · ${edge.label}` : ''}`,
              },
                h('span', { className: 'dgs-edge-main' },
                  h('span', { className: 'dgs-edge-arrow' }, arrowSymbol(edge.arrow)),
                  h('span', { className: 'dgs-node-label' }, `${nodeLabel(edge.from)} ${arrowSymbol(edge.arrow)} ${nodeLabel(edge.to)}`),
                ),
                edge.label
                  ? h('span', { className: 'dgs-edge-tag', title: edge.label }, edge.label)
                  : null,
                h('span', { className: 'dgs-node-id' }, edge.id),
              )),
            )
          : h('div', { className: 'dgs-empty' }, t('noEdge')),
        h('div', { className: 'dgs-grid2' },
          h('div', null,
            h('label', { className: 'dgs-label' }, t('arrow')),
            h('select', { className: 'dgs-select', value: edgeArrow, disabled: busy, onChange: (event) => setEdgeArrow(event.target.value) },
              h('option', { value: 'none' }, t('none')),
              h('option', { value: 'start' }, t('start')),
              h('option', { value: 'end' }, t('end')),
              h('option', { value: 'both' }, t('both')),
            ),
          ),
          h('div', null,
            h('label', { className: 'dgs-label' }, t('edgeStyle')),
            h('div', { className: 'dgs-segmented' },
              ['solid', 'dashed'].map((value) => h('button', {
                key: value,
                type: 'button',
                className: `dgs-seg${edgeStyle === value ? ' is-active' : ''}`,
                onClick: () => setEdgeStyle(value),
              }, t(value))),
            ),
          ),
        ),
        h('label', { className: 'dgs-label' }, t('edgeLabelName')),
        h('input', { className: 'dgs-input', value: edgeLabel, disabled: busy || !edgeId, placeholder: t('edgeLabelName'), onChange: (event) => setEdgeLabel(event.target.value) }),
        h('button', { className: 'dgs-btn dgs-primary dgs-wide', onClick: applyEdge, disabled: busy || !edgeId },
          h(Glyph, { name: 'check', size: 12 }), t('applyEdge')),
      );

      const globalForm = h('div', { className: 'dgs-form' },
        h('div', { className: 'dgs-subhead' }, t('canvas')),
        h('div', { className: 'dgs-grid2' },
          h('div', null,
            h('label', { className: 'dgs-label' }, t('canvas')),
            h('select', { className: 'dgs-select', value: canvasPreset, disabled: busy, onChange: (event) => setCanvasPreset(event.target.value) },
              h('option', { value: '16:9' }, '16:9 · 1600×900'),
              h('option', { value: '4:3' }, '4:3 · 1440×1080'),
              h('option', { value: '3:4' }, '3:4 · 1200×1600'),
            ),
          ),
          h('div', null,
            h('label', { className: 'dgs-label' }, t('profile')),
            h('select', { className: 'dgs-select', value: profile, disabled: busy, onChange: (event) => setProfile(event.target.value) },
              h('option', { value: 'textbook' }, t('profileTextbook')),
              h('option', { value: 'compact' }, t('profileCompact')),
            ),
          ),
        ),
        h('div', { className: 'dgs-subhead' }, t('layoutMode')),
        h('div', { className: 'dgs-segmented' },
          ['grid', 'auto'].map((value) => h('button', {
            key: value,
            type: 'button',
            className: `dgs-seg${globalLayout === value ? ' is-active' : ''}`,
            onClick: () => setGlobalLayout(value),
          }, t(value))),
        ),
        h('div', { className: 'dgs-grid2' },
          h('div', null,
            h('label', { className: 'dgs-label' }, t('columns')),
            h('input', { className: 'dgs-input', value: globalColumns, disabled: busy || globalLayout !== 'grid', placeholder: '280, 280, 360', onChange: (event) => setGlobalColumns(event.target.value) }),
          ),
          h('div', null,
            h('label', { className: 'dgs-label' }, t('rows')),
            h('input', { className: 'dgs-input', value: globalRows, disabled: busy || globalLayout !== 'grid', placeholder: '160, 160', onChange: (event) => setGlobalRows(event.target.value) }),
          ),
        ),
        h('div', { className: 'dgs-grid2' },
          h('div', null,
            h('label', { className: 'dgs-label' }, t('gapX')),
            h('input', { className: 'dgs-input', type: 'number', min: 0, value: gapX, disabled: busy, onChange: (event) => setGapX(event.target.value) }),
          ),
          h('div', null,
            h('label', { className: 'dgs-label' }, t('gapY')),
            h('input', { className: 'dgs-input', type: 'number', min: 0, value: gapY, disabled: busy, onChange: (event) => setGapY(event.target.value) }),
          ),
        ),
        h('div', { className: 'dgs-subhead' }, t('margin')),
        h('div', { className: 'dgs-grid2' },
          h('div', null,
            h('label', { className: 'dgs-label' }, t('top')),
            h('input', { className: 'dgs-input', type: 'number', min: 0, value: marginTop, disabled: busy, onChange: (event) => setMarginTop(event.target.value) }),
          ),
          h('div', null,
            h('label', { className: 'dgs-label' }, t('right')),
            h('input', { className: 'dgs-input', type: 'number', min: 0, value: marginRight, disabled: busy, onChange: (event) => setMarginRight(event.target.value) }),
          ),
          h('div', null,
            h('label', { className: 'dgs-label' }, t('bottom')),
            h('input', { className: 'dgs-input', type: 'number', min: 0, value: marginBottom, disabled: busy, onChange: (event) => setMarginBottom(event.target.value) }),
          ),
          h('div', null,
            h('label', { className: 'dgs-label' }, t('left')),
            h('input', { className: 'dgs-input', type: 'number', min: 0, value: marginLeft, disabled: busy, onChange: (event) => setMarginLeft(event.target.value) }),
          ),
        ),
        h('div', { className: 'dgs-grid2' },
          h('div', null,
            h('label', { className: 'dgs-label' }, t('fontSize')),
            h('input', { className: 'dgs-input', type: 'number', min: 12, max: 80, value: globalFont, disabled: busy, onChange: (event) => setGlobalFont(event.target.value) }),
          ),
          h('div', null,
            h('label', { className: 'dgs-label' }, t('lineWidth')),
            h('input', { className: 'dgs-input', type: 'number', min: 1, max: 8, step: 0.5, value: globalStroke, disabled: busy, onChange: (event) => setGlobalStroke(event.target.value) }),
          ),
        ),
        h('div', null,
          h('label', { className: 'dgs-label' }, t('edgeWidth')),
          h('input', { className: 'dgs-input', type: 'number', min: 1, max: 8, step: 0.5, value: globalEdge, disabled: busy, onChange: (event) => setGlobalEdge(event.target.value) }),
        ),
        h('button', { className: 'dgs-btn dgs-primary dgs-wide', onClick: applyGlobal, disabled: busy },
          h(Glyph, { name: 'check', size: 12 }), t('applyGlobal')),
      );

      const specConstraints = (spec && spec.constraints) || {};
      const directionText = specConstraints.direction === 'top-down' ? t('directionTopDown') : t('directionLeftRight');
      const specCard = h('div', { className: 'dgs-card dgs-spec-card' },
        h('div', { className: 'dgs-card-head' },
          h('div', { className: 'dgs-card-title' },
            h(Glyph, { name: 'check', size: 13 }),
            h('span', null, t('spec')),
          ),
          h('div', { className: 'dgs-card-actions' },
            h('button', { className: 'dgs-btn dgs-btn-sm', onClick: openSpecEditor },
              h(Glyph, { name: 'spark', size: 12 }), spec ? t('specEdit') : t('specGenerate')),
          ),
        ),
        spec
          ? h('div', { className: 'dgs-spec-body' },
              h('div', { className: 'dgs-spec-intent' }, spec.intent || '—'),
              h('div', { className: 'dgs-spec-chips' },
                h('span', { className: 'dgs-chip' }, `${(spec.mustNodes || []).length} ${t('mustNodes')}`),
                h('span', { className: 'dgs-chip' }, `${(spec.mustEdges || []).length} ${t('mustEdges')}`),
                h('span', { className: 'dgs-chip' }, directionText),
                h('span', { className: 'dgs-chip' }, `≤ ${specConstraints.maxNodes || '—'} ${t('maxNodes')}`),
              ),
            )
          : h('div', { className: 'dgs-spec-empty' },
              h('div', { className: 'dgs-spec-empty-title' }, t('specMissing')),
              h('div', { className: 'dgs-spec-empty-hint' }, t('specMissingHint')),
              h('button', { className: 'dgs-btn dgs-btn-sm', onClick: openSpecEditor }, t('specGenerate')),
            ),
      );

      const doctorIssues = doctor && Array.isArray(doctor.issues) ? doctor.issues : [];
      const visibleIssues = doctorExpanded ? doctorIssues : doctorIssues.slice(0, 4);
      const doctorSummary = (doctor && doctor.summary) || { error: 0, warn: 0, info: 0, total: 0 };
      const doctorCard = h('div', { className: 'dgs-card dgs-doctor-card' },
        h('div', { className: 'dgs-card-head' },
          h('div', { className: 'dgs-card-title' },
            h(Glyph, { name: 'warn', size: 13 }),
            h('span', null, t('doctor')),
          ),
          h('div', { className: 'dgs-card-actions' },
            doctor
              ? h('span', {
                  className: `dgs-doctor-count${doctorSummary.error ? ' is-error' : doctorSummary.warn ? ' is-warn' : ' is-ok'}`,
                }, doctorSummary.total ? `${doctorSummary.total} ${t('doctorIssues')}` : t('doctorPass'))
              : null,
            h('button', { className: 'dgs-btn dgs-btn-sm', onClick: () => { setError(''); setRepairError(''); setRepairOpen(true); } },
              h(Glyph, { name: 'spark', size: 12 }), t('repairButton')),
          ),
        ),
        doctorLoading
          ? h('div', { className: 'dgs-busy' }, h('span', { className: 'dgs-spinner' }), '…')
          : doctor
            ? (doctorIssues.length
                ? h('div', { className: 'dgs-issue-list' },
                    visibleIssues.map((issue) => h('button', {
                      key: issue.id,
                      type: 'button',
                      className: `dgs-issue is-${issue.severity}`,
                      onClick: () => jumpIssue(issue),
                      title: issue.hint || issue.message,
                    },
                      h('span', { className: 'dgs-issue-dot' }),
                      h('span', { className: 'dgs-issue-text' }, issue.message),
                    )),
                  )
                : h('div', { className: 'dgs-doctor-pass' },
                    h(Glyph, { name: 'check', size: 14 }),
                    h('span', null, t('doctorPass')),
                  ))
            : h('div', { className: 'dgs-muted' }, '—'),
        doctorIssues.length > 4
          ? h('button', {
              className: 'dgs-link-btn',
              type: 'button',
              onClick: () => setDoctorExpanded((value) => !value),
            }, doctorExpanded ? t('doctorLess') : t('doctorMore'))
          : null,
        h('div', { className: 'dgs-doctor-actions' },
          h('button', { className: 'dgs-link-btn', type: 'button', onClick: refreshDoctor, disabled: doctorLoading },
            h(Glyph, { name: 'refresh', size: 11 }), t('doctorRefresh')),
        ),
      );

      const specSheet = specOpen && specDraft ? h('div', {
        className: 'dgs-sheet',
        role: 'dialog',
        'aria-modal': 'true',
        'aria-label': t('spec'),
        onClick: () => setSpecOpen(false),
      },
        h('div', { className: 'dgs-sheet-panel', onClick: (event) => event.stopPropagation() },
          h('div', { className: 'dgs-sheet-head' },
            h('div', { className: 'dgs-sheet-title' }, t('spec')),
            h('button', { className: 'dgs-icon-btn', onClick: () => setSpecOpen(false), title: t('close') }, '×'),
          ),
          h('div', { className: 'dgs-sheet-body' },
            h('label', { className: 'dgs-label' }, t('specIntent')),
            h('textarea', {
              className: 'dgs-input dgs-textarea',
              rows: 3,
              value: specDraft.intent || '',
              disabled: busy,
              onChange: (event) => updateSpecField('intent', event.target.value),
            }),
            h('div', { className: 'dgs-grid2' },
              h('div', null,
                h('label', { className: 'dgs-label' }, t('direction')),
                h('select', {
                  className: 'dgs-select',
                  value: (specDraft.constraints || {}).direction || 'left-right',
                  disabled: busy,
                  onChange: (event) => updateSpecConstraint('direction', event.target.value),
                },
                  h('option', { value: 'left-right' }, t('directionLeftRight')),
                  h('option', { value: 'top-down' }, t('directionTopDown')),
                ),
              ),
              h('div', null,
                h('label', { className: 'dgs-label' }, t('maxNodes')),
                h('input', {
                  className: 'dgs-input',
                  type: 'number',
                  min: 1,
                  value: (specDraft.constraints || {}).maxNodes || '',
                  disabled: busy,
                  onChange: (event) => updateSpecConstraint('maxNodes', Number(event.target.value)),
                }),
              ),
            ),
            h('div', { className: 'dgs-grid2' },
              h('div', null,
                h('label', { className: 'dgs-label' }, t('maxCrossings')),
                h('input', {
                  className: 'dgs-input',
                  type: 'number',
                  min: 0,
                  value: (specDraft.constraints || {}).maxEdgeCrossings || 0,
                  disabled: busy,
                  onChange: (event) => updateSpecConstraint('maxEdgeCrossings', Number(event.target.value)),
                }),
              ),
              h('label', { className: 'dgs-check' },
                h('input', {
                  type: 'checkbox',
                  checked: Boolean((specDraft.constraints || {}).requireEdgeLabels),
                  disabled: busy,
                  onChange: (event) => updateSpecConstraint('requireEdgeLabels', event.target.checked),
                }),
                h('span', null, t('requireEdgeLabels')),
              ),
            ),
            h('label', { className: 'dgs-label' }, `${t('mustNodes')} · ${t('mustNodesHint')}`),
            h('textarea', {
              className: 'dgs-input dgs-textarea dgs-mono',
              rows: 3,
              value: (specDraft.mustNodes || []).join('\n'),
              disabled: busy,
              onChange: (event) => updateSpecField('mustNodes', event.target.value.split(/\n|,|\s+/).map((item) => item.trim()).filter(Boolean)),
            }),
            h('label', { className: 'dgs-label' }, `${t('mustEdges')} · ${t('mustEdgesHint')}`),
            h('textarea', {
              className: 'dgs-input dgs-textarea dgs-mono',
              rows: 4,
              value: (specDraft.mustEdges || []).map((edge) => `${edge.from} -> ${edge.to}`).join('\n'),
              disabled: busy,
              onChange: (event) => updateSpecField('mustEdges', parseEdgeLines(event.target.value)),
            }),
            error ? h('div', { className: 'dgs-error' }, error) : null,
          ),
          h('div', { className: 'dgs-sheet-foot' },
            h('button', { className: 'dgs-btn', onClick: () => setSpecOpen(false), disabled: busy }, t('close')),
            h('button', { className: 'dgs-btn dgs-primary', onClick: saveSpec, disabled: busy },
              h(Glyph, { name: 'check', size: 12 }), t('saveSpec')),
          ),
        ),
      ) : null;

      const repairSheet = repairOpen ? h('div', {
        className: 'dgs-sheet',
        role: 'dialog',
        'aria-modal': 'true',
        'aria-label': t('repairTitle'),
        onClick: () => { setRepairOpen(false); setRepairPending(false); },
      },
        h('div', { className: 'dgs-sheet-panel dgs-repair-panel', onClick: (event) => event.stopPropagation() },
          h('div', { className: 'dgs-sheet-head' },
            h('div', { className: 'dgs-sheet-title' }, t('repairTitle')),
            h('button', {
              className: 'dgs-icon-btn',
              onClick: () => { setRepairOpen(false); setRepairPending(false); },
              title: t('close'),
            }, '×'),
          ),
          h('div', { className: 'dgs-sheet-body' },
            !repairPlan
              ? h('div', { className: 'dgs-form' },
                  h('div', { className: 'dgs-subhead' }, t('repairScope')),
                  h('div', { className: 'dgs-segmented' },
                    [['layout', t('scopeLayout')], ['structure', t('scopeStructure')], ['style', t('scopeStyle')]].map(([value, label]) => h('button', {
                      key: value,
                      type: 'button',
                      className: `dgs-seg${repairScope === value ? ' is-active' : ''}`,
                      onClick: () => setRepairScope(value),
                      disabled: repairPending,
                    }, label)),
                  ),
                  h('label', { className: 'dgs-label' }, t('repairTitle')),
                  h('textarea', {
                    className: 'dgs-input dgs-textarea',
                    rows: 5,
                    value: repairText,
                    disabled: repairPending,
                    placeholder: t('repairPlaceholder'),
                    onChange: (event) => setRepairText(event.target.value),
                  }),
                  h('div', { className: 'dgs-muted' }, t('repairHint')),
                  repairError ? h('div', { className: 'dgs-error' }, repairError) : null,
                  repairPending
                    ? h('div', { className: 'dgs-busy' }, h('span', { className: 'dgs-spinner' }), t('planWaiting'))
                    : h('button', { className: 'dgs-btn dgs-primary dgs-wide', onClick: requestPlan },
                        h(Glyph, { name: 'spark', size: 13 }), t('generatePlan')),
                )
              : h('div', { className: 'dgs-form' },
                  h('div', { className: 'dgs-plan-summary' }, String(repairPlan.summary || t('planSummary'))),
                  Array.isArray(repairPlan.risks) && repairPlan.risks.length
                    ? h('div', { className: 'dgs-plan-risks' }, repairPlan.risks.map((risk, index) => h('div', { key: index }, `⚠ ${String(risk)}`)))
                    : null,
                  Array.isArray(repairPlan.questions) && repairPlan.questions.length
                    ? h('div', { className: 'dgs-plan-questions' },
                        h('div', { className: 'dgs-subhead' }, t('planQuestions')),
                        repairPlan.questions.map((question, index) => h('div', { key: index, className: 'dgs-plan-question' }, String(question))),
                      )
                    : null,
                  Array.isArray(repairPlan.operations) && repairPlan.operations.length
                    ? h('div', { className: 'dgs-plan-list' },
                        repairPlan.operations.map((operation, index) => h('label', { key: index, className: 'dgs-plan-op' },
                          h('input', {
                            type: 'checkbox',
                            checked: repairSelected.includes(index),
                            onChange: (event) => {
                              setRepairSelected((prev) => event.target.checked
                                ? (prev.includes(index) ? prev : [...prev, index])
                                : prev.filter((item) => item !== index));
                            },
                          }),
                          h('span', { className: 'dgs-plan-op-text' }, describeOperation(operation)),
                        )),
                      )
                    : h('div', { className: 'dgs-muted' }, t('planEmpty')),
                  repairError ? h('div', { className: 'dgs-error' }, repairError) : null,
                  h('div', { className: 'dgs-actions' },
                    h('button', { className: 'dgs-btn', onClick: () => { setRepairPlan(null); setRepairError(''); } }, '← ' + t('repairTitle')),
                    h('button', {
                      className: 'dgs-btn dgs-primary',
                      onClick: applyRepair,
                      disabled: busy || repairSelected.length === 0,
                    }, t('applySelected')),
                  ),
                ),
          ),
          h('div', { className: 'dgs-sheet-foot' },
            h('span', { className: 'dgs-muted' }, repairPlan && Array.isArray(repairPlan.operations)
              ? `${repairSelected.length}/${repairPlan.operations.length} ${t('selectedCount')}`
              : ''),
          ),
        ),
      ) : null;

      return h('div', {
        className: `dgs-root${full ? ' dgs-full' : ''}`,
        'aria-busy': busy ? 'true' : 'false',
      },
        h('style', null, STYLE),
        h('div', { className: 'dgs-head' },
          h('div', { className: 'dgs-head-icon' }, h(Glyph, { name: 'diagram', size: full ? 26 : 20 })),
          h('div', { className: 'dgs-head-text' },
            h('div', { className: 'dgs-title' }, t('studioTitle')),
            h('div', { className: 'dgs-sub' }, t('subtitle')),
            h('div', { className: 'dgs-head-badges' },
              h('span', { className: 'dgs-head-badge is-local' }, h('i', { className: 'dot' }), t('localBadge')),
              h('span', { className: 'dgs-head-badge is-new' }, h('i', { className: 'dot' }), t('newChatBadge')),
            ),
          ),
          h('div', { className: 'dgs-head-actions' },
            h('button', {
              className: 'dgs-icon-btn',
              onClick: undo,
              disabled: busy || history.length === 0,
              title: `${t('undo')}${history.length ? ` (${history.length})` : ''}`,
              'aria-label': t('undo'),
            }, h(Glyph, { name: 'undo', size: 15 })),
            h('button', {
              className: 'dgs-icon-btn',
              onClick: () => loadList(true),
              disabled: busy,
              title: t('refresh'),
              'aria-label': t('refresh'),
            }, h(Glyph, { name: 'refresh', size: 15 })),
          ),
        ),
        !root ? h('div', { className: 'dgs-empty-card' },
          h('div', { className: 'dgs-empty-icon' }, h(Glyph, { name: 'diagram', size: 24 })),
          h('div', { className: 'dgs-empty-title' }, t('noRoot')),
        ) : null,
        error ? h('div', { className: 'dgs-error' }, error) : null,
        toast ? h('div', { className: 'dgs-ok' }, toast) : null,
        root ? h('div', { className: 'dgs-deck' },
          h('div', { className: 'dgs-compose' },
            h('div', { className: 'dgs-compose-head' },
              h('div', { className: 'dgs-compose-icon' }, h(Glyph, { name: 'spark', size: 15 })),
              h('div', null,
                h('div', { className: 'dgs-compose-title' }, t('generateTitle')),
                h('div', { className: 'dgs-compose-hint' }, t('generateHint')),
              ),
            ),
            h('textarea', {
              value: generateText,
              rows: 3,
              maxLength: 4000,
              disabled: busy || !!pendingSlug,
              placeholder: t('generatePlaceholder'),
              'aria-label': t('generateTitle'),
              onChange: (event) => setGenerateText(event.target.value),
              onKeyDown: (event) => {
                if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') {
                  event.preventDefault();
                  generateDiagram();
                }
              },
            }),
            pendingSlug && pendingKind === 'generate'
              ? h('div', { className: 'dgs-compose-pending' },
                  h(Glyph, { name: 'spark', size: 12 }),
                  h('span', null, `${t('generatePendingLabel')}: diagrams/${pendingSlug}`),
                )
              : null,
            h('div', { className: 'dgs-compose-actions' },
              h('span', { className: 'dgs-compose-tip' },
                `${t('generateTip')} · ${generateText.length}/4000`,
              ),
              h('button', {
                className: 'dgs-btn dgs-primary',
                onClick: generateDiagram,
                disabled: busy || !!pendingSlug || !generateText.trim(),
              }, h(Glyph, { name: 'spark', size: 12 }), t('generateButton')),
            ),
          ),
          h('div', { className: 'dgs-card dgs-current-card' },
            h('div', { className: 'dgs-current-head' },
              h('div', { className: 'dgs-current-title' },
                h(Glyph, { name: 'diagram', size: 13 }),
                h('span', null, t('currentDiagram')),
              ),
              h('span', { className: `dgs-current-status${diagrams.length ? ' is-ready' : ''}` },
                diagrams.length ? t('workspaceReady') : t('workspaceEmpty'),
              ),
            ),
            h('select', {
              className: 'dgs-select',
              value: slug,
              disabled: busy || diagrams.length === 0,
              onChange: (event) => setSlug(event.target.value),
              'aria-label': t('selectDiagram'),
            },
              diagrams.length === 0
                ? h('option', { value: '' }, t('noDiagramOption'))
                : diagrams.map((item) => h('option', { key: item.slug, value: item.slug },
                  `${item.figureNo ? `${item.figureNo} · ` : ''}${item.title}`)),
            ),
            h('div', { className: 'dgs-current-actions' },
              h('button', {
                className: 'dgs-btn dgs-btn-sm dgs-danger',
                onClick: deleteDiagram,
                disabled: busy || !slug,
                title: t('deleteTitle'),
                'aria-label': t('deleteTitle'),
              }, h(Glyph, { name: 'trash', size: 12 }), t('deleteDiagram')),
              h('button', { className: 'dgs-btn dgs-btn-sm', onClick: () => loadList(true), disabled: busy },
                h(Glyph, { name: 'refresh', size: 12 }), t('refresh')),
            ),
            h('div', {
              className: `dgs-dropzone${dragging ? ' is-dragging' : ''}`,
              role: 'button',
              tabIndex: 0,
              'aria-label': t('referenceTitle'),
              onClick: () => { if (!busy) fileInputRef.current?.click(); },
              onKeyDown: (event) => {
                if (!busy && (event.key === 'Enter' || event.key === ' ')) {
                  event.preventDefault();
                  fileInputRef.current?.click();
                }
              },
              onDragOver: (event) => { event.preventDefault(); setDragging(true); },
              onDragLeave: () => setDragging(false),
              onDrop: (event) => {
                event.preventDefault();
                setDragging(false);
                uploadReference(event.dataTransfer && event.dataTransfer.files ? event.dataTransfer.files[0] : null);
              },
            },
              h('input', {
                ref: fileInputRef,
                type: 'file',
                accept: 'image/png,image/jpeg,image/webp,image/gif',
                style: { display: 'none' },
                onChange: (event) => {
                  uploadReference(event.target.files && event.target.files[0]);
                  event.target.value = '';
                },
              }),
              h('div', { className: 'dgs-dropzone-icon' }, h(Glyph, { name: 'image', size: 18 })),
              h('div', { className: 'dgs-dropzone-copy' },
                h('div', { className: 'dgs-dropzone-title' }, referencePending ? t('referenceSent') : t('referenceCardTitle')),
                h('div', { className: 'dgs-dropzone-hint' }, t('referenceCardHint')),
              ),
              referencePending ? h('div', { className: 'dgs-dropzone-status' }, `diagrams/${pendingSlug}`) : null,
            ),
          ),
        ) : null,
        root && diagrams.length === 0 ? h('div', { className: 'dgs-empty-card' },
          h('div', { className: 'dgs-empty-icon' }, h(Glyph, { name: 'diagram', size: 26 })),
          h('div', { className: 'dgs-empty-title' }, t('emptyTitle')),
          h('div', { className: 'dgs-empty-hint' }, t('emptyHint')),
          h('button', { className: 'dgs-btn dgs-primary', onClick: () => loadList(true), disabled: busy },
            h(Glyph, { name: 'refresh', size: 12 }), t('refresh')),
        ) : null,
        current ? h('div', { className: 'dgs-workspace' },
          h('div', { className: 'dgs-column' },
            specCard,
            h('div', { className: 'dgs-card dgs-preview-card' },
              h('div', { className: 'dgs-preview-head' },
                h('div', { className: 'dgs-card-title' },
                  h(Glyph, { name: 'preview', size: 13 }),
                  h('span', null, t('preview')),
                ),
                h('div', { className: 'dgs-card-actions' },
                  pngName
                    ? h('button', {
                        className: 'dgs-btn dgs-btn-sm',
                        onClick: () => setLightboxOpen(true),
                      }, h(Glyph, { name: 'preview', size: 12 }), t('viewPng'))
                    : null,
                  h('button', {
                    className: 'dgs-btn dgs-btn-sm',
                    onClick: rerender,
                    disabled: busy || !canRender,
                  }, h(Glyph, { name: 'spark', size: 12 }), t('rerender')),
                ),
              ),
              h('div', { className: 'dgs-preview-stage' },
                previewSrc
                  ? h('div', { className: 'dgs-preview-relative' },
                      h('img', { src: previewSrc, alt: current.title, onError: () => setImgError(true) }),
                      overlayNodes.map((node) => {
                        const box = layout.nodes[node.id];
                        const canvas = layout.canvas || { width: 1600, height: 900 };
                        return h('button', {
                          key: node.id,
                          type: 'button',
                          className: `dgs-hit${node.id === nodeId ? ' is-selected' : ''}`,
                          style: {
                            left: `${(box.x / canvas.width) * 100}%`,
                            top: `${(box.y / canvas.height) * 100}%`,
                            width: `${(box.w / canvas.width) * 100}%`,
                            height: `${(box.h / canvas.height) * 100}%`,
                          },
                          title: node.label || node.id,
                          'aria-label': node.label || node.id,
                          onClick: () => { setNodeId(node.id); setPanelTab('node'); },
                        });
                      }),
                    )
                  : h('div', { className: 'dgs-preview-empty' }, t('noPng')),
              ),
              h('div', { className: 'dgs-preview-foot' },
                h('div', { className: 'dgs-chips' },
                  h('span', { className: 'dgs-chip' }, current.figureNo || current.id),
                  h('span', { className: 'dgs-chip' }, current.diagram),
                  h('span', { className: 'dgs-chip' }, `${nodes.length} ${t('nodes')}`),
                  h('span', { className: 'dgs-chip' }, `${edges.length} ${t('edges')}`),
                ),
                h('span', { className: 'dgs-path', title: root }, root),
              ),
            ),
            doctorCard,
            !canRender ? h('div', { className: 'dgs-card dgs-muted' }, t('readOnly')) : null,
            h('details', { className: 'dgs-card dgs-details' },
              h('summary', null, t('changelog')),
              h('div', { className: 'dgs-log-wrap' }, renderChangelog(changelog || t('noChangelog'))),
            ),
          ),
          h('div', { className: 'dgs-column dgs-column-controls' },
            canEditBlock
              ? h('div', { className: 'dgs-card' },
                  h('div', { className: 'dgs-card-head' },
                    h('div', { className: 'dgs-card-title' }, t('controls')),
                    h('span', { className: 'dgs-muted' }, `${nodes.length} ${t('nodes')} · ${edges.length} ${t('edges')}`),
                  ),
                  h('div', { className: 'dgs-tabs dgs-tabs-3' },
                    h('button', {
                      type: 'button',
                      className: `dgs-tab${panelTab === 'node' ? ' is-active' : ''}`,
                      onClick: () => setPanelTab('node'),
                    }, h(Glyph, { name: 'node', size: 13 }), `${t('nodeSection')} ${nodes.length}`),
                    h('button', {
                      type: 'button',
                      className: `dgs-tab${panelTab === 'edge' ? ' is-active' : ''}`,
                      onClick: () => setPanelTab('edge'),
                    }, h(Glyph, { name: 'edge', size: 13 }), `${t('edgeSection')} ${edges.length}`),
                    h('button', {
                      type: 'button',
                      className: `dgs-tab${panelTab === 'global' ? ' is-active' : ''}`,
                      onClick: () => setPanelTab('global'),
                    }, h(Glyph, { name: 'spark', size: 13 }), t('globalSection')),
                  ),
                  panelTab === 'node' ? nodeForm : panelTab === 'edge' ? edgeForm : globalForm,
                )
              : h('div', { className: 'dgs-card dgs-muted' }, t('blockOnly')),
          ),
        ) : null,
        specSheet,
        repairSheet,
        lightboxOpen && lightboxSrc ? h('div', {
          className: 'dgs-lightbox',
          role: 'dialog',
          'aria-modal': 'true',
          'aria-label': current ? current.title : t('preview'),
          onClick: () => setLightboxOpen(false),
        },
          h('div', { className: 'dgs-lightbox-panel', onClick: (event) => event.stopPropagation() },
            h('div', { className: 'dgs-lightbox-head' },
              h('div', { className: 'dgs-lightbox-title' }, current ? current.title : t('preview')),
              h('div', { className: 'dgs-lightbox-actions' },
                h('a', {
                  className: 'dgs-btn dgs-btn-sm',
                  href: lightboxSrc,
                  download: pngName,
                  target: '_blank',
                  rel: 'noreferrer',
                }, h(Glyph, { name: 'open', size: 12 }), t('downloadPng')),
                h('button', {
                  className: 'dgs-icon-btn',
                  onClick: () => setLightboxOpen(false),
                  title: t('close'),
                  'aria-label': t('close'),
                }, '×'),
              ),
            ),
            h('div', { className: 'dgs-lightbox-body' },
              h('img', { src: lightboxSrc, alt: current ? current.title : t('preview') }),
            ),
            h('div', { className: 'dgs-lightbox-foot' }, t('zoomHint')),
          ),
        ) : null,
        busy ? h('div', { className: 'dgs-busy' },
          h('span', { className: 'dgs-spinner' }), t('busy')) : null,
      );
    }

    function apply(ctx) {
      let t = (key) => ZH[key] || key;
      try {
        ctx.effect(() => ctx.locale.register(NS, { zh: ZH, en: EN }), 'diagram-studio: locale');
        t = ctx.locale.bind(NS);
      } catch {
        // Keep the Chinese fallback if the locale service is unavailable.
      }
      const readCwd = (sessionId) => getCwd(ctx, sessionId);
      const openSession = (sessionId) => {
        if (!sessionId || !ctx.uiWorkspace || typeof ctx.uiWorkspace.openSession !== 'function') return;
        ctx.uiWorkspace.openSession(sessionId);
      };
      ctx.effect(() => {
        const dispose = ctx.inject(['sidebarRightTabs'], (scope) => {
          const tabs = scope.sidebarRightTabs;
          if (!tabs || typeof tabs.register !== 'function') return undefined;
          const out = [];
          out.push(tabs.register({
            id: NS,
            kind: NS,
            title: () => t('title'),
            guide: [{ order: 28, title: () => t('title'), description: () => t('guide'), icon: Icon }],
          }));
          out.push(scope.slots.inject('sidebar.right.pane.tab', () => scope.slots.register({
            name: 'sidebar.right.pane.tab',
            key: NS,
          }, (props) => h(Studio, { ...props, getCwd: readCwd, t, openSession }))));
          out.push(scope.slots.inject('sidebar.right.pane.tab.title', () => scope.slots.register({
            name: 'sidebar.right.pane.tab.title',
            key: NS,
          }, () => h('span', { className: 'dgs-tab-title', style: { fontSize: '11px', whiteSpace: 'nowrap' } }, t('title')))));
          out.push(scope.slots.inject('main', () => scope.slots.register({
            name: 'main',
            key: NS,
            locale: NS,
          }, (props) => h(Studio, { ...props, getCwd: readCwd, t, full: true, openSession }))));
          out.push(scope.slots.inject('sidebar.panellist', () => scope.slots.register({
            name: 'sidebar.panellist',
            id: NS,
            order: 30,
            label: () => t('title'),
            locale: NS,
          }, (props) => h('span', {
            style: { display: 'flex', alignItems: 'center', justifyContent: 'center' },
          }, h(Icon, { size: props && typeof props.size === 'number' ? props.size : 18 })))));
          return () => {
            for (const disposeEffect of out) {
              try { disposeEffect && disposeEffect(); } catch { /* ignore */ }
            }
          };
        });
        return () => {
          try { dispose && dispose.dispose && dispose.dispose(); } catch { /* ignore */ }
        };
      }, 'diagram-studio: sidebar tab');
    }

    return { name: 'dsh-diagram-studio', inject: ['slots', 'locale', 'uiWorkspace'], apply };
  },
});
