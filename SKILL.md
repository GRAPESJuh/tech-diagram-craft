---
name: tech-diagram-craft
description: >-
  Craft high-density, human-readable technical diagrams for design docs, code
  walkthroughs, review materials, RFCs, system architectures, and protocol specs
  by combining draw.io MCP (.drawio + .svg), Mermaid, subagent visual QA, and
  light-background SVG normalization. Use when illustrating layered software
  architectures, byte-level memory/wire layouts, pointer/bitmap data structures,
  state machines, control flows, or multi-module timelines. Do NOT use when the
  user wants a standalone interactive HTML explainer page (use archify instead).
---

# Tech Diagram Craft（技术文档高信息密度绘图指南）

将纯文字难以一次讲透的系统架构、内存布局、指针关系与并发时序，拆解为**静态高精度 draw.io 矢量图**与**紧贴代码走读的 Mermaid 动态图**，并通过子代理视觉 QA 与浅色白底门禁保证开箱即用的可读性。

---

## 一、工具选型矩阵（draw.io MCP vs Mermaid）

同一篇文档内按信息表达优势分工，绝不为凑数画低信息量的 3 节点空框图：

| 图表介质 | 最擅长的表达场景 | 产出形式与存放约定 |
| :--- | :--- | :--- |
| **draw.io MCP** | 1. **分层架构与多主线数据流全景**（标出模块/文件编号与颜色图例）<br/>2. **字节级内存/协议布局与分区**（共享偏移标尺对照不同消息/帧）<br/>3. **数据结构与指针关系**（内联槽、溢出链表、空闲链、状态变换对照）<br/>4. **时间轴与双路方案对比**（耗时边界剥离、竞态防线对比） | 同级 `assets/<nn>-<slug>.drawio` + `<nn>-<slug>.svg`（保留可编辑源文件，文档嵌入 `.svg`） |
| **Mermaid** | 1. **有限状态机**（`stateDiagram-v2`）：清晰标注迁移条件与副作用<br/>2. **单函数控制流**（`flowchart TD`）：分支条件与防竞态/防死锁节点<br/>3. **跨模块调用时序**（`sequenceDiagram` + `autonumber`）：还原并发时序 | 直接内嵌于对应小节的 Markdown 代码块中，紧贴源码逐段走读 |

---

## 二、五步标准工作流

### Step 1：证据提取与拆图规划
1. **先核对事实，再动笔绘图**：从源码、Git diff 或协议头文件中核实准确的文件编号、字节偏移、结构大小、锁顺序与调用链，禁止凭记忆编造字段或虚构模块。
2. **明确每张图的唯一教学目标**：每张图只聚焦 **1–2 个最核心的工程难点**，避免把整份代码抄进方框。
3. **规划资产目录**：在目标文档同级创建 `assets/`，按阅读顺序编号命名（如 `01-architecture-map.drawio` / `.svg`）。

### Step 2：启动 draw.io MCP 会话并构图
1. 调用 `drawio` MCP 的 `start_session` 获取实时预览与绘图指南。
2. 遵循 [drawio-patterns.md](references/drawio-patterns.md) 的语义色板、`<mxStyle>` 复用、四大布局规范与**飞书防遮挡间距红线**绘制单页图：
   - 画布按架构域/模块数量自适应放大（常规单域 `800×600`～`960×640`，多域分层部署或密集交互架构用 `1040×540`～`1240×800`，Markdown 侧保持 `width="760" style="max-width:100%;height:auto;"` 缩放展示）；
   - 大跨度域框与层容器必须显式指定小圆角（如 `arcSize=3`～`5`），严禁默认大圆角内缩挤压子模块；
   - 模块间距按飞书导入字体/内边距膨胀 15%～20% 预留冗余：有标签连线纵向间隙 `>= 56px`、横向间隙 `>= 84px`，无标签连线纵向 `>= 40px`、横向 `>= 48px`，同层兄弟盒子间距 `>= 20px`，单/双走线内侧净空通道分别 `>= 48px` / `>= 88px`；
   - 图中只放核心节点名、关键协议/接口与短标签（每框控制在 2～4 短行以内），不在框内堆砌长句；
   - 共用字节标尺的多行字段，竖线坐标与文字长度标注必须严格对齐；
   - 物理域内连线不得穿出域边界或穿过无关中间盒背面，多条连线显式错开入口/出口端口。
3. 对包含多条折线或密集字段的复杂图，在 `create_new_diagram` / `edit_diagram` 中传入 `screenshot: true`。

### Step 3：子代理视觉 QA 与精准精修（1–2 轮收敛）
1. **将截图外包给轻量只读子代理（`research` + `flash`）**：把 `screenshot` 保存的 `.png` 路径与 [drawio-patterns.md](references/drawio-patterns.md#四子代理视觉-qa-标准-prompt-模板) 的检查模板发给子代理，要求其**仅返回纯文本像素级问题清单与调整坐标**——既确保发现重叠/截断/压线/对齐偏差，又避免把多张位图加载进主会话造成 TTFT 骤增。
2. 根据子代理给出的具体像素建议微调坐标（1–2 轮内收敛），随后调用 `export_diagram` 分别导出同名 `.drawio` 与 `.svg` 到 `assets/`（`transparent` 保持默认 `false`）。

### Step 4：浅色白底 SVG 规范化门禁
draw.io 导出偶尔带入 `color-scheme: light dark` 或 `light-dark(...)`，在深色主题阅读器下会导致文字或线条对比度失效。导出后必须执行本技能内置脚本：

```bash
python3 scripts/normalize_doc_svg.py --check <path/to/assets/*.svg>
# 若提示 FAIL，执行修复并复查：
python3 scripts/normalize_doc_svg.py --fix <path/to/assets/*.svg>
python3 scripts/normalize_doc_svg.py --check <path/to/assets/*.svg>
```

直到所有 `.svg` 均返回 `OK` 才算通过。

### Step 5：嵌入文档与联动验收
1. 使用相对路径将 `.svg` 嵌入对应分析段落（``![图题](assets/01-xxx.svg)``），并在图表旁给出简明导读，不重复复述图中所有文字。
2. 检查所有 Mermaid 块节点引用与括号闭合，检查所有 `.svg` 与 `.drawio` 文件均存在且无遗漏。

---

## 三、禁止事项（Anti-patterns）

- **禁止**绕过 `drawio` MCP 手写原始 `.drawio` XML 文件。
- **禁止**只导出一张 PNG 截图而不保存可二次编辑的 `.drawio` 源文件。
- **禁止**在主会话连续加载多张截图做视觉审查（应交由 `flash` 只读子代理返回文本结果）。
- **禁止**把包含 `light-dark(...)` 或透明画布的未经 `--check` 校验的 `.svg` 提交进文档。
- **禁止**为了迁就小画布而把模块间距压缩到飞书防遮挡红线以下，导致连线箭头/线体被盒子或边框掩盖。
- **禁止**让连线穿越中间模块背面、紧贴外框走线或跨出所属物理域外框。
