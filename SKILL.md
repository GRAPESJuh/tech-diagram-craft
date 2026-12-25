---
name: tech-diagram-craft
description: >-
  Craft high-density, human-readable technical diagrams for design docs, code
  walkthroughs, review materials, RFCs, system architectures, and protocol specs
  by combining draw.io MCP (.drawio + .svg), Mermaid, visual checks, and
  light-background SVG normalization. Use when illustrating layered software
  architectures, byte-level memory/wire layouts, pointer/bitmap data structures,
  state machines, control flows, or multi-module timelines. Do NOT use when the
  user wants a standalone interactive HTML explainer page (use archify instead).
---

# Tech Diagram Craft（技术文档高信息密度绘图指南）

将纯文字难以一次讲透的系统架构、内存布局、指针关系与并发时序，拆解为**静态高精度 draw.io 矢量图**与**紧贴代码走读的 Mermaid 动态图**，并通过视觉核验 与浅色白底门禁保证开箱即用的可读性。

---

## 一、工具选型矩阵（draw.io MCP vs Mermaid）

同一篇文档内按信息表达优势分工，绝不为凑数画低信息量的 3 节点空框图：

| 图表介质 | 最擅长的表达场景 | 产出形式与存放约定 |
| :--- | :--- | :--- |
| **draw.io MCP** | 1. **分层架构与多主线数据流全景**（标出模块/文件编号与颜色图例）<br/>2. **字节级内存/协议布局与分区**（共享偏移标尺对照不同消息/帧）<br/>3. **数据结构与指针关系**（内联槽、溢出链表、空闲链、状态变换对照）<br/>4. **时间轴与双路方案对比**（耗时边界剥离、竞态防线对比） | 同级 `assets/<nn>-<slug>.drawio` + `<nn>-<slug>.svg`（保留可编辑源文件，文档嵌入 `.svg`） |
| **Mermaid** | 1. **有限状态机**（`stateDiagram-v2`）：清晰标注迁移条件与副作用<br/>2. **主干/单函数控制流**（`flowchart TD`）：聚焦多分支判定、并发/缓存与降级出口（采用无长回边 DAG、短菱形与语义配色，详见 [drawio-patterns.md](references/drawio-patterns.md) 第四节）<br/>3. **跨模块调用时序**（`sequenceDiagram` + `autonumber`）：还原并发时序 | 直接内嵌于对应小节的 Markdown 代码块中，紧贴源码或设计正文走读 |

---

## 二、五步标准工作流

### Step 1：证据提取与拆图规划
1. **先核对事实，再动笔绘图**：从源码、Git diff 或协议头文件中核实准确的文件编号、字节偏移、结构大小、锁顺序与调用链，禁止凭记忆编造字段或虚构模块。
2. **明确每张图的唯一教学目标**：每张图只聚焦 **1–2 个最核心的工程难点**，避免把整份代码抄进方框。
3. **规划资产目录**：优先沿用项目指定目录，未指定时在目标文档同级创建 `assets/`，按阅读顺序编号命名（如 `01-architecture-map.drawio` / `.svg`）。

### Step 2：启动 draw.io MCP 会话并构图
1. 调用 `drawio` MCP 的 `start_session` 获取实时预览与绘图指南。
2. 遵循 [drawio-patterns.md](references/drawio-patterns.md) 的语义色板、`<mxStyle>` 复用、四大布局规范与**飞书防遮挡间距红线**绘制单页图：
   - 画布按架构域/模块数量自适应放大（常规单域 `800×600`～`960×640`，多域分层部署或密集交互架构用 `1040×540`～`1240×800`，Markdown 侧保持 `width="760" style="max-width:100%;height:auto;"` 缩放展示）；
   - 大跨度域框与层容器必须显式指定小圆角（如 `arcSize=3`～`5`），严禁默认大圆角内缩挤压子模块；
   - 模块间距按飞书导入实测约束预留冗余（飞书画板导入器会将形状矩形内文字强制固定为 `14px`，原 `10px` 卡片约膨胀 `40%`；入飞书时的自动缩放与容器标题拆分由 `lark` 导入层处理，绘图阶段仍保持合理本地比例）：有标签连线纵向间隙 `>= 56px`、横向间隙 `>= 84px`，无标签连线纵向 `>= 40px`、横向 `>= 48px`，同层兄弟盒子间距 `>= 20px`，单/双走线内侧净空通道分别 `>= 48px` / `>= 88px`；
   - 卡片最小高度按 `行数 × (fontSize × 1.5) + 20px` 保底（如 `fontSize=10` 的 3 行卡片至少 `65px`，禁止硬塞进 `48px` 等过扁框，确保本地 SVG 与飞书等比缩放双端均不贴边）；
   - 图中只放核心节点名、关键协议/接口与短标签（每框控制在 2～4 短行以内），不在框内堆砌长句；
   - **同域异构通道分框**：同一物理域内若承载不同协议或职责面（如控制/管理面 vs 计算/数据面），必须拆为独立子框并与上游按列对齐，禁止将异构目标合并进同一宽框导致连线语义歧义；
   - **正交直连像素对齐与标题避让**：上下不同宽盒子做 `exitX=0.5 → entryX=0.5` 垂直直连时，保证绝对中心 X 严格相等（`absX1 + w1/2 == absX2 + w2/2`）；多个小盒水平连向同侧大盒时，按小盒绝对中心 Y 反算大盒 `entryY = (smallAbsCenterY - bigAbsY) / bigH`；所有跨层垂线（含非中轴的左侧垂线）均须错开容器左上角标题文字的水平区间，避免从源头发生穿字；
   - 共用字节标尺的多行字段，竖线坐标与文字长度标注必须严格对齐；
   - 物理域内连线不得穿出域边界或穿过无关中间盒背面，多条连线显式错开入口/出口端口。
3. 对包含多条折线或密集字段的复杂图，在 `create_new_diagram` / `edit_diagram` 中传入 `screenshot: true`。

### Step 3：视觉核验与导出

检查文字、布局、对齐、线条、遮挡和裁切，按实际渲染结果修正。需要独立复核且获准时，可参考[视觉检查示例](references/drawio-patterns.md)。
通过 draw.io MCP 导出同名 `.drawio` 和不透明的 `.svg` 到项目指定的资源目录，未指定时使用 `assets/`。若用户直接在磁盘编辑了 `.drawio` 或浏览器预览页后台休眠导致 MCP 导出无响应，可用本机官方 CLI 兜底重导 SVG，且**必须关闭字体内嵌**以防单张 SVG 从 ~30KB 暴涨至 ~900KB：

```bash
drawio -x -f svg --border 20 --theme light --embed-svg-fonts false -o <out.svg> <in.drawio>
```

导出后均须按后续步骤执行浅色白底校验并检查最终引用文件。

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
2. 检查所有 Mermaid 块节点引用、双引号与括号闭合，确认 `flowchart TD` 满足无跨图长回边（单轮 DAG）、菱形文案简短（`<= 12` 字）及语义配色分层；检查所有 `.svg` 与 `.drawio` 文件均存在且无遗漏。

---

## 三、禁止事项（Anti-patterns）

- **禁止**绕过 `drawio` MCP 手写原始 `.drawio` XML 文件。
- **禁止**只导出一张 PNG 截图而不保存可二次编辑的 `.drawio` 源文件。
- 检查最终引用的 SVG 在浅色和深色阅读环境中的实际效果。
- **禁止**把包含 `light-dark(...)` 或透明画布的未经 `--check` 校验的 `.svg` 提交进文档。
- **禁止**为了迁就小画布而把模块间距压缩到飞书防遮挡红线以下，导致连线箭头/线体被盒子或边框掩盖。
- **禁止**把异构协议/职责面混进同一目标大框导致连线指向歧义，或放任几像素中心偏移造成直连线出现微小“Z”字折角。
- **禁止**使用默认内嵌字体的 `drawio -x -f svg` 导出数百 KB 级臃肿 SVG（CLI 导出必加 `--embed-svg-fonts false`）。
- **禁止**让连线穿越中间模块背面、紧贴外框走线或跨出所属物理域外框。
- **禁止**在 Mermaid `flowchart` 中画嵌套循环或跨整图长回边（把 `for`/`while` 从底绕回顶会迫使 Dagre 将首尾节点拉歪成“长勺”），循环类后台流程应改为刻画“触发 → 单轮完整处理 → 等待下轮”的无环主干（DAG）。
- **禁止**将长句塞入 Mermaid 判断菱形（`{...}`）撑出巨型菱形破坏纵横比，或让复杂流程图通篇裸用单一灰白色、缺乏成功/降级路径视觉层次。
