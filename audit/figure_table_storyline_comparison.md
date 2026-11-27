# 三篇 CMAME 标杆论文的图—表—证据链对比：逐项逐句拆解

生成时间：2026-11-27  
分析对象：当前稿件 `parts/*.md`、`paper_v2.md`、`Latex/manuscript.pdf`  
对标论文：

| 代号 | 论文 | 体裁 | 图 / 表（正文，既有审计口径） |
|---|---|---|---|
| 118526 | *Towards robust surrogate models: benchmarking machine learning approaches to expediting phase field simulations of brittle fracture* | benchmark / dataset | 13–17 图 / 5–6 表 |
| 118159 | *A comparative study of calibration techniques for finite strain elastoplasticity: Numerically-exact sensitivities for FEMU and VFM* | comparative | 17 图 / 7 表 |
| 118449 | *Nine circles of elastic brittle fracture: A series of challenge problems to assess fracture models* | challenge / criteria | 23–26 图 / 3 表 |

一手抽取位置：

- `audit/_pdf_extract/118526/full.md`
- `audit/_pdf_extract/118159/full.md`
- `audit/_pdf_extract/118449/full.md`

> 本文只做诊断与方案，不修改稿件。核心判断：我们当前 **6 图 / 8 表** 的结构，仍把大量“形状证据”塞进表格和正文；与三篇标杆相比，图不是少一两页的问题，而是**证据类型缺层**：缺概念图、机制图、汇总图和负面结果图。

---

## 0. 总判定

### 0.1 标杆共同做法

1. **图负责“看见”**：概念图开题，机制图解释，曲线图给趋势，汇总图收束。
2. **表负责“查数”**：表放置设置参数与精确数值；正文不复述整张表。
3. **图注自包含**：图注至少回答四件事——对象是什么、比较什么、坐标/编码是什么、结论是什么。
4. **结果段是呈堂顺序**：主题句 → 图指 → 观察 → 解释/边界 → 回扣主张。
5. **阴性结果写在证据里**：不是藏在附录，也不是一句“limitation”带过，而是在图注或正文直接写“none failed / fails / not viable”。

### 0.2 我们当前的问题

| 问题 | 证据 | 后果 |
|---|---|---|
| 图数量不足且类型单一 | 6 图全部是数据曲线；无概念图、机制图、汇总图 | 读者看不到“为什么这个比较是决定性的” |
| 表承担形状功能 | Table 3/4/6/7/8 都在报趋势性数值 | 正文被迫解释表格，证据链变慢 |
| 图文表重复 | Fig 2 ↔ Table 3/4；Fig 3 ↔ Table 8；Table 6 ↔ §4.9；Table 7 ↔ §4.10 | 同一数字多次出现，读者无法判断唯一权威位置 |
| 图注缺“结论句” | Fig 1/2/3 图注多为 setup + encoding | 自包含但无 verdict，不能仅凭图注知道该相信什么 |
| 阴性结果分散 | MAD 过覆盖、U-Net MAD 仅 2/5 交叉、Darcy 2k 不可分辨、两实现差 2.6 pp 散落各处 | 严谨性没有转化为证据链优势 |

### 0.3 建议目标

- **主文图：10–11 张**；主文表：**3 张**；补充材料表：**5 张**。
- 每张主文图承担一个不可替代的叙事动作；每张主文表只承担定义、主结果快照或报告规则。
- 每个 Results 段首句必须是可检验的结论句，段内只引用一个主图。

---

## 1. 图注逐句拆解：标杆怎么做

### 1.1 118526 Figure 7：阴性结果直接写进图注

原文（`full.md:644`）：

> Figure 7: Figure showing: a) The initial condition and the resulting FEA simulation under the Bi-axial tensile loading and b) The results of training the PINN model (12 separate models) with three energy decomposition methods across four different seeds. We note that the individual PINN models are converging to different crack patterns. Though some of these models show plausible results, none were able to predict the correct crack pattern.

逐句功能：

| 句 | 原文动作 | 功能 |
|---|---|---|
| S1 | `Figure showing: a) ... and b) ...` | 交代面板与设置：12 模型、3 种分解、4 seeds |
| S2 | `We note that ... different crack patterns` | 读图结论：种子间发散 |
| S3 | `Though some ... none were able ...` | **阴性裁决**：即使局部看似合理，也没有一个预测正确 |

对我们的启示：我们的 Fig 2 图注写了曲线、band、crossing 编码，但没有写“哪条线通过、哪条线不通过、意味着什么”。应补一句：

> The loading-step curve crosses the 90% target only after substantial tightening, whereas the spatial curve remains above the target over the entire field-level grid.

这不是重复正文；这是让读者仅凭图注得到 verdict。

### 1.2 118159 Figure 5：一句话完成“结论 + 范围 + 比较对象”

原文（`full.md:423`）：

> A comparison of computation times for different inverse methods in calibrating material parameters demonstrates that VFM outperforms FEMU in computational efficiency for both identifying plasticity parameters alone and identifying elastic-plastic parameters.

逐句功能：

| 成分 | 文本 | 功能 |
|---|---|---|
| 主语 | `A comparison of computation times ...` | 对象与度量 |
| 谓语 | `demonstrates that ...` | 直接给结论 |
| 范围 | `for both identifying plasticity parameters alone and ... elastic-plastic parameters` | 限定结论适用范围 |

启示：我们的 Fig 4 图注接近这个标准，但 Fig 3 还停留在“这是 m_eff 曲线”。应补 verdict：

> The exponent stays within the 1.3 range-ratio criterion across the six non-saturated levels, and the crossing value lies inside that band.

### 1.3 118449 Figure 2：系统—比较—局部证据三段式

原文（`full.md:174`）：

> Uniaxial tension test of a soda-lime glass rod. Comparisons between the exact result (5)1 for the stress-strain response of the rod and the predictions by (a) the AT1 and (b) the phase-field models for three different values of the regularization length ε in these models. (c) Contour plots of the phase field v over the undeformed configuration of the rod right after fracture nucleation, as predicted by the AT1 and phase-field models for ε = 0.16 mm.

逐句功能：

| 句 | 功能 |
|---|---|
| S1 | 锁定物理系统与试件 |
| S2 | 说明比较对象、方程编号、模型、参数网格 |
| S3 | 说明面板 (c) 的空间证据与具体 ε |

启示：我们的图注普遍缺第一层“这个证据为什么存在”。例如 Fig 1 应在首句加：

> Before attributing a gap to propagation, we check that the field quantile itself is calibrated.

---

## 2. 表的分工：标杆不拿表讲故事

### 2.1 118526：设置表与结果表分离

- Table 1–3（材料参数、模拟设置、baseline 训练方案）全部在方法侧，功能是**可复现**。
- Table 4（MSE）与 Table 5（Dice）才进入结果侧，功能是**精确查数**。
- 没有一张表承担“趋势叙事”；趋势由 Fig 7–12 承担。

### 2.2 118159：结果表紧跟图，但只报精确值

Table 1 紧跟 Fig 5：图报 computation time 的对比，表报每个方法的参数估计与误差。正文用一句话提炼：

> `We observe a stark contrast ... FEMU-FD ... ≈ 20× larger ...`

它没有把表中 5 个参数 × 6 个方法逐项读一遍。

### 2.3 118449：几乎不用结果表

Table 1–3 分别是九个 challenge、两类材料常数。九个挑战的所有证据都在 Fig 1–23；最终由 Fig 23 做 pictorial summary。对我们最直接的启发：**“报告规则/判据”类贡献适合用汇总图，而不是再用一张表。**

---

## 3. 我们当前图表的重复矩阵

| 当前项 | 与谁重复 | 重复程度 | 处理建议 |
|---|---|---|---|
| Fig 2 coverage vs α | Table 3（α=.05 四行）、Table 4（外部 α=.05）、§4.3 正文 | 高 | Fig 2 只保留“曲线形状 + crossing”；Table 3 保留主结果快照；Table 4 移到补充材料并改为 Fig 8 |
| Fig 3 m_eff | Table 8 阈值敏感性、§4.4 正文 | 高 | Table 8 移补充；Fig 3 图注承担“identifiability verdict” |
| Table 6 mechanism | §4.9 正文逐项复述 q_pool / max q_j / local coverage | 高 | 改成机制图（Fig 4）；精确数值进补充表 |
| Table 7 controls | §4.10 正文逐项复述 adaptive / U-Net / Darcy 数字 | 高 | 改成多面板图（Fig 9）；正文只讲修复与失败模式 |
| Table 4 external cases | §4.7 正文六行几乎逐项复述 | 高 | 改成双面板图（Fig 8）；正文只讲符号翻转 |
| Table 2 fixed settings | §3 协议段 | 中 | 移补充表 |
| Table 1 criteria | 方法定义段 | 低 | 保留主文，作为唯一定义表 |
| Table 5 checklist | 无图重复 | 低 | 保留主文；它本身就是最终交付物 |

**结论**：现在不是“图和表内容不能重复”的局部问题，而是主文需要重新分工——图讲证据，表讲定义与审计值。

---

## 4. 建议的图—表重排（主文 10–11 图 / 3 表）

| 编号 | 类型 | 承担的唯一叙事动作 | 数据来源 | 是否新增 |
|---|---|---|---|---|
| Fig 1 | 概念图 | 展示 field interval → propagated QoI vs direct QoI 两条路线，说明保证附着对象不同 | 新绘 | **新增** |
| Fig 2 | 校验图 | 证明 field quantile 本身准，排除校准伪影 | 现有 Fig 1 | 保留 |
| Fig 3 | 主结果图 | 两条轴的 coverage vs α，显示一个 crossing、一个无 crossing | 现有 Fig 2 | 改造 |
| Fig 4 | 机制图 | 用 pooled scale vs governing-site scale 解释符号相反 | Table 6 数据 | **新增** |
| Fig 5 | 宽度代价图 | coverage–width frontier，显示“窄=不安全” | 现有 Fig 4 + §4.5 | 改造 |
| Fig 6 | 判据冲突图 | 同一预测下 propagated QoI 与 simultaneous coverage 相差两阶 | 现有 Fig 5 | 保留 |
| Fig 7 | κ 可辨识图 | m_eff 平台 + crossing 落入带内 | 现有 Fig 3 | 保留 |
| Fig 8 | 外部符号翻转图 | Darcy 与 loading protocols 的双面板 crossing | Table 4 + §4.7 | **新增** |
| Fig 9 | 修复与失败模式图 | pooled/RMS/MAD × MLP/U-Net，显示修复与过覆盖、2/5 crossing | §4.10 + adaptive results | **新增** |
| Fig 10 | 不确定性图 | bootstrap CI forest plot：gap 与 crossing 的区间 | bootstrap results | **新增** |
| Fig 11 | 两实现图 | 55.3 vs 57.9，说明实现差小于 gap | 现有 Fig 6 | 保留 |
| Fig 12（可选） | 汇总图 | 三分支决策图，把 Table 5 变成可视图 | Table 5 | **新增** |

主文表：

| 编号 | 内容 | 来源 |
|---|---|---|
| Table 1 | 四种 coverage 定义 | 现 Table 1 |
| Table 2 | 主结果快照：四种 functional 在 α=.05 的 prop/direct/gap | 现 Table 3 |
| Table 3 | coverage claim reporting checklist | 现 Table 5 |

补充材料表：固定设置、外部精确值、机制诊断、controls、κ 阈值敏感性（现 Table 2/4/6/7/8）。

---

## 5. Results 段落逐句重建：把证据一件件呈堂

建议把 §4 改成 9 个 exhibit，每段只做一件事。下列主题句可直接替换现有段首。

| Exhibit | 段首主题句（英文） | 首图 | 段落终点 |
|---|---|---|---|
| A | `Before attributing any gap to propagation, we verify that the field quantile itself is calibrated.` | Fig 2 | 排除 calibration artefact |
| B | `Changing only the calibration target reverses the sign of the coverage error inside one fitted model.` | Fig 3 + Table 2 | 主发现 |
| C | `The governing event is the residual at the predicted maximiser, not joint coverage of all entries.` | Fig 4 | 机制 |
| D | `The deficit is paid for in width: the failing interval is also the narrowest one at the working level.` | Fig 5 | 宽度代价 |
| E | `On identical predictions the two coverage definitions require field levels two orders of magnitude apart.` | Fig 6 | 定义冲突 |
| F | `Where the coverage curve crosses the target, the required field level is identifiable; where it does not, no threshold is fitted.` | Fig 7 | κ 边界 |
| G | `The sign changes with the equation and the loading protocol, so the axis alone is not an explanation.` | Fig 8 | 外部复现 |
| H | `The deficit is a property of the pooled constant-width score, not of conformal prediction in general.` | Fig 9 + Fig 10 | 控制与反证 |
| I | `The decision rule follows from the layer, the level and the width, and a claim missing any of them is not auditable.` | Table 3 / Fig 12 | 回扣主张 |

### 与标杆逐句对照

- **118526 §3.1** 的段首是 `To investigate the ability of PINNs ...` → 目的句；我们的 Exhibit A 也是目的句。
- **118159 §4.2** 先说明两个指标的含义，再给范围 → 我们的 Exhibit B 应先定义“calibration target”两次变化，再给图。
- **118526 §3.5** 负面裁决是 `none were able to predict the correct crack pattern` → 我们的 Exhibit H 必须写 `MAD over-covers on MLP; RMS over-covers on U-Net; U-Net MAD crosses in only two of five seeds`。
- **118449 §6** 收尾用 `necessary but not sufficient` → 我们的 Exhibit I 应用 `field-level coverage is necessary for auditability but not sufficient for QoI coverage`，不要引入新数字。

---

## 6. 统计规范与阴性结果

### 6.1 不使用 p 值，但必须使用效应量与区间

本研究不是假设检验，而是受控测量。因此不引入人为 p 值；每个关键结论必须同时给出：

- 效应量：coverage gap（pp）、width ratio、crossing α*；
- 分辨率：n=10,000 时 90% 率的 ±0.6 pp 半宽；
- 不确定性：seed range/s.d.、paired bootstrap CI、two-proportion CI；
- 工程意义：gap 是否大于分辨率、width ratio 是否小于 1、crossing 是否落在已测 grid 内。

建议新增 Fig 10（bootstrap forest plot），把 `[31.82, 32.97]`、`[-0.43,-0.19]`、ψ crossing `[0.00931,0.01022]`、Darcy crossing `[0.04288,0.05824]` 放到同一张图里，正文不再逐个数复述。

### 6.2 阴性/异常结果必须可视化

以下结果不得只留在正文句子里：

1. MLP 上 MAD 过覆盖、U-Net 上 RMS 过覆盖；
2. U-Net MAD 仅 2/5 seeds crossing；
3. Darcy 2k test 在 α=.05 的 gap 仅 −0.30 pp，落在 ±1.3 pp 分辨率内；
4. spatial axis 无 crossing，κ not identifiable；
5. 两实现 55.3% vs 57.9%，差约 3 pp，但 gap 差远大于此。

这些不是“缺陷”，而是把标题主张限定到 pooled constant-width rule 的证据。

### 6.3 主观形容词检查

已对 `parts/*.md` 全文检索 `surprisingly / obviously / notably / remarkably / interestingly / clearly / strikingly`：**0 命中**。重排时保持这一状态。

---

## 7. 执行顺序（建议）

1. 先画 Fig 1（概念图）和 Fig 4（机制图），因为它们决定读者如何理解后面所有曲线。
2. 再把 Table 6/7/8 降级为补充材料，同时生成 Fig 4/9 和新 Fig 10。
3. 把 Fig 2/3/5/6 的图注补成“对象—编码—verdict”三段式。
4. 按第 5 节 9 个 exhibit 重写 §4 段首句；每段只保留一个关键数值。
5. 最后把 Table 4 改为 Fig 8，Table 2 移补充，主文只留 3 张表。
6. 重建 `paper_v2.md` 与 LaTeX，核查图/表交叉引用和所有数字口径。

以上顺序保证“先有图，再删表，最后改文字”，避免边改文字边找图导致二次重复。
