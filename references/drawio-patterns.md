# draw.io 技术绘图模式库与避坑清单

> 本文件作为 `tech-diagram-craft` 的详细设计参考，包含可直接复用的浅色语义色板、4 类高频技术图布局骨架，以及子代理视觉 QA Prompt 模板。

---

## 一、统一浅色语义色板（`<mxStyle>` 模板）

同一套文档的所有配图保持同一套色板与层级语言，禁止单图随机配色：

```xml
<!-- 容器与标题（大容器务必显式设绝对小圆角 absoluteArcSize=1;arcSize=10;，防宽度放大后相对圆角内缩挤压子框） -->
<mxStyle name="panel" value="rounded=1;absoluteArcSize=1;arcSize=10;fillColor=#f8fafc;strokeColor=#cbd5e1;verticalAlign=top;align=left;spacingLeft=10;spacingTop=5;fontSize=11;fontStyle=1;fontColor=#334155;"/>
<mxStyle name="hdr" value="rounded=1;fillColor=#e2e8f0;strokeColor=#475569;fontColor=#0f172a;fontSize=10;fontStyle=1;"/>

<!-- 语义模块色（按特性主线/状态分工） -->
<mxStyle name="modBlue" value="rounded=1;fillColor=#eff6ff;strokeColor=#2563eb;fontColor=#1e3a8a;fontSize=10;"/>
<mxStyle name="modGreen" value="rounded=1;fillColor=#ecfdf5;strokeColor=#059669;fontColor=#064e3b;fontSize=10;"/>
<mxStyle name="modOrange" value="rounded=1;fillColor=#fff7ed;strokeColor=#ea580c;fontColor=#7c2d12;fontSize=10;"/>
<mxStyle name="modPurple" value="rounded=1;fillColor=#f5f3ff;strokeColor=#8b5cf6;fontColor=#4c1d95;fontSize=10;"/>
<mxStyle name="modRed" value="rounded=1;fillColor=#fee2e2;strokeColor=#dc2626;fontColor=#7f1d1d;fontSize=10;"/>
<mxStyle name="hwGray" value="rounded=1;fillColor=#f1f5f9;strokeColor=#475569;fontColor=#0f172a;fontSize=10;"/>
<mxStyle name="unusedSlot" value="fillColor=#f1f5f9;strokeColor=#cbd5e1;fontColor=#64748b;fontSize=9;dashed=1;"/>

<!-- 连线（统一白色标签底色，避免文字与线重叠难读） -->
<mxStyle name="eBlue" value="edgeStyle=orthogonalEdgeStyle;strokeColor=#2563eb;strokeWidth=1.6;fontSize=9;fontColor=#1d4ed8;labelBackgroundColor=#ffffff;"/>
<mxStyle name="eGreen" value="edgeStyle=orthogonalEdgeStyle;strokeColor=#059669;strokeWidth=1.6;fontSize=9;fontColor=#047857;labelBackgroundColor=#ffffff;"/>
<mxStyle name="eOrange" value="edgeStyle=orthogonalEdgeStyle;strokeColor=#ea580c;strokeWidth=1.6;fontSize=9;fontColor=#c2410c;labelBackgroundColor=#ffffff;"/>
```

---

## 二、4 类高频技术图布局骨架与高频踩坑

### 模式 1：分层架构与多主线数据流全景图
- **适用**：代码串讲首页、系统架构概览、跨层调用路径展示（建议标出文件序号如 `[01]`–`[11]`）。
- **布局骨架**：
  - 顶部：`主标题 (w<=430)` + `右侧色标图例框 (w>=340)`，**图例框宽度必须保证 3–4 个短语单行不折行**；
  - 中部：自顶向下摆放 3–5 个横向全宽层容器（`w: 740`，`x: 20`），层与层之间预留 **`28–36 px`** 纵向通道容纳连线标签；
  - 右侧外绕通道：需要跨越多层的垂直连线（例如 L2 → L4 中断层），让所有层容器右边界留出画布右侧 **`>= 40 px`** 的净空区（如容器到 `x=760`，跨层线走 `x=776` 绕行），防止标签压在中间层容器右框线上；
  - 同域异构分框与按列对齐：底层物理域同时存在管理/控制面与数据/计算面时，必须拆为独立子框并按列与上游模块居中对齐，避免异构通道箭头汇聚到同一含糊宽框；
  - 底部多连线防交叉：同一个模块底部有进有出时，左右错开连线端口（例如左侧框连入底边 `exitX=0.25`，底部右侧硬件连出用 `exitX=0.7`）。

### 模式 2：字节级内存 / 协议布局与分区图
- **适用**：共享内存槽复用对比、数据包/消息头格式、静态环形数组分区。
- **布局骨架**：
  - 上半区：顶部一条字节偏移标尺（`+0, +4, +8, ... +63`），下方 2–3 条同起止 X 坐标的横向字段条带；
  - 下半区：左右分栏摆放补充结构（如 20B 协议头位域展开 + 环形缓冲区单/双组分区）。
- **核心避坑**：
  - **竖线与标尺数学对齐**：所有行中共用同一个偏移刻度的竖线，其 `x` 坐标必须严格一致；若某行存在特殊字节边界（如 `+18..+47`），**必须按比例调整该格宽度并用文字标明真实边界**，不要借用错位的 `+20/+40` 分界线；
  - **有效长度文案一致**：如果某结构实际有效只占前 12B，前 4 格的右边界必须严丝合缝落在 `+12` 刻度上，而不是错占到 `+16`。

### 模式 3：数据结构、指针链与状态变换图
- **适用**：表项 + 溢出链表、空闲池哨兵、位图、移除/提拔/GC 前后状态变化。
- **布局骨架**：
  - 左侧：主表结构展开（用绿色/蓝色高亮内联字段，底部一行加粗标注**核心不变量**）；
  - 中部：静态池/溢出链节点（显式标出哨兵槽 `slot[0]` 与空闲链 `free_list`）；
  - 右侧：3 步状态变换迷你流程（① 摘除 → ② Promote 补位 → ③ 归还资源），突出改动后的不变约束；
  - 下方：模块级全局状态（如每组位图、锁层次说明框）。
- **核心避坑**：
  - **容器标题单行防盖子框**：中间较窄的列容器如果标题折成两行，极易被内部第一个子框遮挡半行——给足标题宽度或调小 1pt 字号，并让首个子框 `y >= 34`；
  - **指针折线通道宽度**：两列之间凡是要放带文字标签的指针折线（如 `指向槽 5`），两列外框水平间距至少 **`65–75 px`**，且 `<Array as="points">` 的中间垂直线 X 坐标取通道正中，防止标签压在右列左边框线上。

### 模式 4：时间轴与双方案对比图
- **适用**：采样打点区间（剥离排队延迟）、前后方案对比、竞态防线拆解。
- **布局骨架**：
  - 上半区：5 个横向推进卡片（`① → ② → [硬件执行] → ③ --→ ④`），底部横跨一条解释框给出精确计算公式与边界行为；
  - 下半区：顶部一条红色背景的“改前缺陷”横条 + 中排 4 个生命周期阶段框 + 底部白色蓝框“关键竞态防线”3 条拆解。
- **核心避坑**：
  - **末盒宽度均衡**：横向放 5 个步骤盒时容易把第 5 个盒子挤压得过窄，导致 4 行文案折成 6 行贴边；优先略微压窄左侧宽余卡片，让第 5 个盒子宽度保持在 `>= 125 px`；
  - **虚线延迟标注对齐**：标明某两个阶段之间被剔除延迟的文字（如 `含 Worker 排队延迟(已剔除)`），其中心 X 坐标必须对齐虚线箭头正中，不要错落在右边盒子的正下方。

---

## 三、飞书文档/画板导入防遮挡间距红线与圆角规范

飞书画板导入器会将形状矩形内文字强制固定为 `14px`（原 `10px` 卡片约膨胀 `40%`），连线与容器间距须留足余量；入飞书时的自动缩放与容器标题拆分由 `lark` 导入层处理，绘图阶段仍保持合理本地比例。设计图纸阶段按以下硬性间距预留净空：

| 几何元素 | 最小安全值 | 推荐值 | 设计要点 |
|---|---|---|---|
| **自适应画布尺寸** | 800×600 | 1040×540 ～ 1240×800 | 宁可放大画布再在 Markdown 设 `width="760"`，不压缩盒距 |
| **大域框/层容器圆角** | `absoluteArcSize=1;arcSize=10` | 固定 `rx=ry=10px` | 禁用默认相对圆角（大宽框会退化成 `19px+` 大圆弧），顶/底内边距 `>= 38px` |
| **`edgeLabel` 对齐** | `align=center;verticalAlign=middle` | 显式居中 + 白色底罩 | 必带 `align=center;verticalAlign=middle;` 防止默认左上锚点把标签拉偏压框 |
| **有标签连线通道** | 纵 `56px` / 横 `84px` | 纵 `64px` / 横 `96px` | 保证标签上下/左右两侧各裸露一段可见线体与完整箭头 |
| **无标签短连线通道** | 纵 `40px` / 横 `48px` | 纵 `48px` / 横 `60px` | 避免仅剩一个箭头尖甚至被边框完全吞没 |
| **同层兄弟盒子间距** | `20px` | `22px`～`28px` | 防止同排并列卡片紧贴或文字外扩后互相覆盖 |
| **域内左侧/右侧走线槽** | 单线 `48px` / 双线 `88px` | 单线 `56px` / 双线 `100px` | 多条跨层连线分道并显式锚定端口，禁止贴着容器外框走线 |
| **直连中心与端口对齐** | 中心偏移 `0px` | 垂直 `absX1+w1/2 == absX2+w2/2`；水平按 `entryY=(smallAbsCenterY-bigAbsY)/bigH` 反算 | 消除不同宽盒子直连时的 `5~10px` 微小“Z”字折角；所有跨层垂线（含非中轴的左侧垂线）均须错开容器左上角标题文字的水平区间 |
| **卡片最小高度保底** | `行数 × (fontSize × 1.5) + 20px` | `fontSize=10` 的 3 行卡片至少 `65px` | 禁止把 3 行硬塞进 `48px` 等过扁框，确保本地 SVG 与飞书等比缩放双端均不贴边 |
| **单框文本控制** | <= 4 短行 | 2～3 短行 | 仅写模块角色、关键机制与接口名，长解释放正文或脚注 |

---

## 四、Mermaid 选型与高颜值流程图规范

- **状态机**：用 `stateDiagram-v2`，状态名使用源码真实枚举名，迁移边标明触发函数与前置/副作用。
- **跨模块时序**：用 `sequenceDiagram` + `autonumber`，participant 命名附上文件或模块角色（如 `调度器 [08]`），并用 `Note over` 标明关键不变量或锁边界。
- **主干/控制流（`flowchart TD`）高颜值准则**：
  1. **消灭跨整图长回边（单轮 DAG）**：Mermaid 默认 Dagre 布局遇到跨多层或嵌套回环边（把外层 `while` / 内层 `for` 从底部拉回顶部）会把起止节点挤向一侧导致整图严重歪斜。循环/守护类流程应改为刻画**“单次触发 → 单轮完整分支处理 → 等待下轮/结束”**的有向无环图，起止节点使用胶囊形 `(["..."])`。
  2. **短文案小菱形与节点预算**：菱形 `{...}` 会按文字宽度等比撑高，判断条件必须控制在 **5～12 字内**（长说明前置到动作框或放边标签）；单图控制在 **8～15 个节点**、**4～8 层**，合并无分支的相邻线性步骤，严禁为简单顺序代码画逐行流程图。
  3. **语法防错**：所有包含括号、斜杠、冒号、比较符的节点和边标签一律使用双引号包裹（`id["文案"]`、`-- "条件" -->`），禁止在标签中使用 `<br/>` 等 HTML 标签，节点 ID 避开 `end`、`subgraph` 等保留字。
  4. **统一浅色语义 `classDef` 分层**：与上文 draw.io 浅色色板保持一致，区分起止、处理、条件判断、成功/正常出口、降级/失败出口，避免整图单一灰白（以下 5 行可直接复用）：

```mermaid
classDef io fill:#eff6ff,stroke:#3b82f6,color:#1e3a8a
classDef proc fill:#f8fafc,stroke:#64748b,color:#0f172a
classDef cond fill:#fffbeb,stroke:#d97706,color:#78350f
classDef ok fill:#f0fdf4,stroke:#16a34a,color:#14532d
classDef err fill:#fef2f2,stroke:#dc2626,color:#7f1d1d
```

---

## 五、子代理视觉 QA 标准 Prompt 模板

已获准独立复核时，可用下列示例说明截图检查要求。最终以交付文件的渲染为准。

```text
请只用纯文本详细检查以下截图中的 draw.io 图表质量：<PNG 绝对路径>
请逐项检查：
1. 是否有形状（含容器标题与子框）互相重叠或遮挡文字？
2. 是否有连线穿过非起止点的矩形盒子、紧贴外框走线、跨出物理域，或两条正交连线发生交叉？
3. 是否有文字被截断、溢出边框、因盒子过窄被迫折成过多行紧贴边框，或大容器圆角内缩挤压子框？
4. 连线标签是否压在框线上或与其他文字重叠？标尺刻度与下方边界是否对齐？
5. 模块间距与箭头裸露长度是否充足（按飞书导入后文字/内边距膨胀 15%～20% 评估）：有标签连线间隙是否明显宽裕、箭头两端是否清晰可见而非几乎被盒子吞掉？
如有问题，请给出具体元素名称与像素级调整建议；若全部正常，请明确回复“无重叠/无截断/无压线/间距充裕”。
```
