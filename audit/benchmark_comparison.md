# 与三篇 CMAME 代表作的量化比对（benchmark-critic）

对象：`paper_draft.md`（§1–§4，正文 2,708 词（快照：16:41 读取，行号未变），§5/§6 为 TODO）
标杆：118526（benchmark 型）/ 118159（comparative 型）/ 118449（challenge 型）
脚本：`audit/sentence_stats.py`（语句层）、`audit/arch_stats.py`（架构层）、`audit/parse_sections.py`（章节切分启发式；最终切分以 `arch_stats.py` 中人工校核的标题表为准）
口径：正文字数只计"散文行"（≥6 个词的行），已剔除图轴标签、页眉、公式碎片与参考文献，四篇同口径。

> **最终稿的对标见 `audit/v2_conformance.md`**（`paper_v2.md`，§1–§6 完整，7,548 词）。本文件是"过程审计"，记录了与第三篇标杆逐段比对的方法与中间结论；投稿前只需看 v2 那份。两者冲突时以 v2 为准，因为它是终稿的实测。本文件中已关闭的条目在 §5 表中标注"已关闭"。

**审计对象与当前状态**：§1–§3 的结论针对 `paper_draft.md`（16:41 快照，2,708 词，行号未变）。§4 已由 results-fixer 重写为 `parts/results_fixed.md`，本报告中关于 §4 的 A3（0 图 7 表）、A4（§4.1 复述协议）、A5（成本节孤立）、B5 后半（6e-4 非网格点）、B8（integral 术语）**在该文件中已关闭**。**§0 第 1 条（引用为零）亦已关闭**：`parts/intro_discussion.md` 与 `parts/methods_rewritten.md` 现共 30 处引用事件、30 篇不同文献，§1 密度 6.55/千词，见 §3.3。凡与"现行 parts 版"冲突的条目，以 §3.3 与 §5 的批注为准，勿按 `paper_draft.md` 旧快照派单。

---

# 0. 结论摘要

1. **引用层（旧稿为零，现行稿已达标，无需再补密度）**：`paper_draft.md` 的 §1–§4 每千词引用标记 0.00；`parts/` 现行版已是 30 处事件 / 30 篇文献，§1 6.55/千词（118526 §1 约 6.0、118159 §1 约 2.7），整体 3.66/千词落在 118159（3.45）与 118449（3.98）之间。仍缺的是**三处技术性归属**（simultaneous 覆盖、Šidák 联合界、Rasmussen GP），不是密度。
2. **图缺失、表过密**：全稿 0 处图引用，正文 7 张表；标杆每 385–807 词一张图、每 1,228–3,337 词一张表，我们把比例完全倒过来了。
3. **小节被切成提纲**：§2/§3 十一小节平均 80 词（标杆 470–753），§3 六小节平均 58 词，读起来是 checklist 不是论证。
4. **标题越界**：标题断言"覆盖不可传导"，但四行结果里三行是过覆盖（−8.7/−9.9/−9.4），且 §4.6 自陈单调轴上两定义逐行相等——主张需降级为"符号由泛函决定"。
5. **"peak load" 指称错误（摘要已修，正文未修）**：摘要定稿改为 "the peak of ψ"，但 §2.1 L52、§3.1 L99、§4.1 表 L134 三处仍写 "psi and reaction force, m = 13"。若两者是两条序列，字段维数应为 26 而非 13；若只有 psi 进结果，须删 "and reaction force"。

---

# 1. 架构层对照

## 1.1 一级章节与篇幅占比

| | 118526 | 118159 | 118449 | 我们（§1–§4） |
|---|---|---|---|---|
| 一级章节数（正文） | 5 | 6 | 6 | 4（+2 TODO） |
| 二级小节数 | 16 | 11 | 9 | 11 |
| 正文散文词数 | 10,485 | 8,595 | 10,012 | 2,708 |
| §1 引言论占比 | 12.5% | 15.8% | 10.1% | **20.4%** |
| 方法/问题设定占比 | 50.3%（§2） | 28.7%（§2+§3） | 交错于 §2–§5 | 33.0%（§2+§3） |
| 结果占比 | 32.1%（§3） | 49.9%（§4） | 84.8%（§2–§5，实验即结果） | 46.6%（§4） |
| 讨论/收尾占比 | 3.7%（§4）+1.3% | 3.7%+1.8% | 5.1%（§6） | 0（TODO） |
| 方法∶结果 | 1.57 | 0.58 | 交错（估 ≈0.6） | 0.71 |
| 平均小节词数 | 540 | 470 | 753 | **80** |
| 图 / 表（正文） | 13–17 / 5–6 | 17 / 7 | 23–26 / 3 | **0 / 7** |
| 每图词数 | 807 | 505 | 385 | — |
| 每表词数 | 1,748 | 1,228 | 3,337 | **380** |

## 1.2 图表在各章的分布

| | 118526 | 118159 | 118449 | 我们 |
|---|---|---|---|---|
| §1 引言 | F1 T0 | F1 T0 | F0 T3 | **F0 T0** |
| 方法/设定章 | F6 T4 | F2 T0 | 交错 | F0 T1 |
| 结果章 | F6 T2 | F14 T7 | F22 T0 | **F0 T6** |
| 讨论/结论 | F0 T0 | F0 T0 | F1 T0 | F0 T0 |

- 118526 结果章 6 图对 6 小节，即"每小节 1 图"是硬节奏；118159 §4.4 一节内 6 图、§4.7 一节内 2 图 + 2 表。
- 我们 §4.3–§4.6 四个核心小节全部以表格开场（L157/L176/L188/L201），四节零图；Appendix B 规划了 6 张图（L259–267）但正文一次都没引用。
- 结论：**读者在全稿里看不到任何形状**。标杆用图承担"观察"，用表承担"数值"；我们用表格同时承担两者，导致正文反复解释表格（§4.3 L166 的 note、§4.5 L197），字数被表格注释吃掉。

## 1.3 结构偏差（按严重度）

| # | 偏差 | 数字 | 后果 |
|---|---|---|---|
| A1 | 引言论超长 | 20.4% vs 10.1–15.8%（均值 12.8%），超出 1.6× | 背景铺陈挤占了"缺口—主张"的篇幅；§1 六个段落平均 91 词，约为标杆的一半（118159 §1 约 151 词/段、118449 §1 约 201 词/段） |
| A2 | 小节粒度碎片化 | 80 词/小节 vs 470–753；§3 六小节 58 词/节 | §3 读起来是参数清单；118159 同级小节（§4.2，664 词）能完成"目的→范围→设置→路线图"四件事 |
| A3 | 图表比例倒置 | 每表 380 词 vs 1,228–3,337；每图 ∞ | 表格密度是标杆的 3.2–8.8×，图密度为 0 |
| A4 | 结果章前 20% 无结果 | §4.1（245 词 / 占 §4 的 20%）复述 §3.1–3.4 的协议 | 主线在进入第一个数字前停滞一次 |
| A5 | 成本小节孤立 | §4.7（72 词 + 表）与全文主张无因果 | 118526 把同一信息压成 §3.5 里一句带引用的句子（L1530-1532），不单列小节 |
| A6 | 讨论缺失 | 0 词 vs 154–391 词 | §4.6 的收束句（L208）被迫承担讨论职能，位置偏早 |

---

# 2. 段落层对照（7 组实例）

标尺：标杆段落均值 4–6 句；我们 2.4 句（47 段中 26 段 ≤2 句，仅 1 段 ≥8 句）。下表每组的"功能序列"按段内句子顺序标注。

## G1 单实验小节的开法：目的句 → 选择理由（带引用）→ 设置 → 图指 → 观察

- **标杆** 118526 §3.1（L899-910），2 段：
  - P1 = 目的（"To investigate the ability of PINNs…"）→ 选择理由 + 引用（"Consistent with previous studies [45, 53], we found…"）→ 设置（12 个模型、4 seeds、三种分解）→ **图指收尾**（"In Fig. 7a … are shown."）
  - P2 = 观察（"The results … are shown in Fig. 7b. As can be seen … none of the models converged"）→ 与原文对照（"In the original paper … there was a crack coalescence test"）
- **我们** §4.2（L146 + L153），2 段，**表开场**：
  - P1 = 结论（"coverage tracks the nominal value to within 0.23 pp"）→ 表 → 无设置句、无读表指引
  - P2 = 排除三条解释 → 收束（"What remains is the functional."）
- **应改成**：P1 首句补目的句（"A gap measured against a mis-calibrated field level would be an artefact, so the field level is checked first."）；表后补一句读表指引（"The worst cell is 0.9223 at nominal 0.92, 0.23 pp high."）；把该表降为图 2（对角线图），正文只留最差偏差一个数。

## G2 自证不是伪影：先立"为什么必须排除"，再列排除项

- **标杆** 118526 §3.6（L1556-1600），4 段：一般性问题（MSE 偏低频）→ 文献（[124, 122]）→ 为什么本文数据更严重（裂纹像素≈2%）→ 本文采用的定义（Dice，含公式）→ **该定义自身的局限**（"While Dice score provides a useful measure … It does not penalize the discontinuous crack paths … in Fig. 10b"）
- **我们** §4.2 P2（L153）：结论句在前（"Three explanations … are therefore excluded by construction"）→ 三条排除（quantile / leakage / under-trained）→ 收束
- **应改成**：功能序列本身合格（这是全稿最接近标杆的一段），缺两点：(a) 段首没有"为什么这三条是竞争解释"的一句铺垫；(b) 三条排除各自没有引用（分位数错配、泄漏、欠训练都是文献里被报道过的失败模式）。补一句 + 三个引用即可，不必改结构。

## G3 读数型小节：目的 → 范围 → 设置 → 路线图（表指）

- **标杆** 118159 §4.2（L1076-1100），4 段：
  - P1 = 目的 + 两个指标各自的含义（accuracy / computation time）
  - P2 = 范围（两种情形 × 两个比较层次）+ 数据来源（"We consider noiseless synthetic data"）
  - P3 = 设置（初值 pp/pep、上下界 plo/phi）
  - P4 = **路线图**（"The results … are given in Table 1. First … Next …"）
- **我们** §4.4（L176-180），1 段 + 3 个 bullet：结论（"crosses 0.90 between…"）→ 三个 bullet（alpha* / kappa / 5.4×）→ 无范围句、无路线图句
- **应改成**：拆成两段。P1 给范围与判据（"On this axis coverage decreases monotonically, so a crossing either exists or does not; we locate it first and convert it second."）；P2 保留三个 bullet，并在 bullet 前加一句"Read in this order: crossing → effective count → required field level."。现状是三个数字并列，读者不知道该先信哪个。

## G4 竞争性结果的裁决：逐方法 verdict → 归因（带引用）→ 回扣论文目的

- **标杆** 118526 §3.5（L1527-1553），3 段：
  - P1 = 单方法 verdict（PINN "only work on the 1D settings … Moreover, the computational cost … is extremely high"）
  - P2 = 两方法对照（FNO 平滑 vs UNet 锐利）→ **机制归因并引用**（"This spectral bias is a well known limitation of the FNO architecture [115]"）→ 数字（Dice 0.6804 / 0.7333 / 18%）→ 意义（"This highlights the potential of ensembling…"）
  - P3 = 未来方向（First/Second/Lastly）→ **回扣目的句**（"The purpose of this paper is to showcase a challenging problem…"）
- **我们** §4.3（L168 → L170 → L172），3 段：
  - P1 = 两个观察（"Two features of Table 2 carry the argument. First … Second …"）
  - P2 = 机制（"The sign is predictable from the shape of the error distribution…"）
  - P3 = 反直觉收束（"Narrower is not safer…"）
- **应改成**：这是全稿最强的一段，只需两处手术：(a) P2 的机制陈述在文献里已有对应（重尾/联合覆盖），必须挂引用，否则读者视为作者臆断；(b) P3 末尾缺回扣句，应补一句把"窄"与"错"绑定到论文主张（"the width ordering is the opposite of the coverage ordering, which is why coverage alone cannot rank these settings"——已出现在 §4.5 L197，重复了，改为交叉引用）。

## G5 讨论章：一段一结论，局限放最后，并给出"这一选择换来了什么"

- **标杆** 118159 §5（L2511-2539），4 段：
  - P1 = 做法回顾 → 结论 1（理想条件下两者都能反演真参数）
  - P2 = 结论 2（VFM 更受本构误设影响；分辨率差异无显著影响）
  - P3 = 一个 highlight（FEMU 在平面应力失效时可用的独特性）
  - P4 = 局限 → **交换条件**（"A notable limitation … is its restriction to numerical results with synthetic data. This choice, however, allowed us to compare inversion results against a ground truth in a controlled manner"）
- **我们** §5 = TODO（L226，规划 1,100 词四问）
- **应改成**：不要按"四问"分四段，按"四结论"分四段；每段首句必须是结论句（可检验），末段用 118159 的 `A notable limitation is …; this choice, however, allowed …` 句式（FACTS 规则 4 已指定，但 TODO 里没写"一段一结论"这个约束）。四问中的 (ii) 分工问题应并入第 3 段，不单列。

## G6 收尾：把主张收回标题承诺，用对偶句锁定适用范围

- **标杆** 118449 §6（L1522-1571），5 段：为何重要 → **主张句**（"the nine challenge problems presented in this paper aim at establishing a minimum standard … that any computational model of fracture ought to pass"）→ **对偶锁定**（"Not passing one test makes a model not viable. Passing all nine tests makes a model viable, but not necessarily foolproof."）→ 例证（Fig. 23）→ 可得性（GitHub）
- **我们**：最接近的一句在 §4.6（L208）"A bare statement such as 'our surrogate attains 90% coverage' therefore carries no information…"，但它在 Results 中段，§6 尚不存在
- **应改成**：把这句升格为 §6 主句，并用对偶句收尾，例如 "A field-level guarantee is necessary for a quantity-of-interest guarantee but not sufficient, and where it fails the deficit is signed by the functional at the level being asked about."（"necessary but not sufficient" 是 118449 的收尾句式，challenge 型与我们的"受控测量"型可以直接移植；"at the level being asked about" 不可省，理由见 §4.4 的逐档表）。

## G7 引言的段落动作：每段一个动作，段间靠转折词推进

- **标杆** 118159 §1（L38-83，约 9 段）：背景（参数标定是模型有效性的关键，[1]）→ 传统单轴法及其局限（"Although these assumptions simplify … they can be impractical"）→ 全场测量上台（[3,4]）→ 两大方法并置 + **统一句**（"Although both methods aim to correlate experimental observations with model predictions, they differ significantly in their formulation, numerical implementation, and computational demands"）→ FEMU 细节 + 局限 → VFM 细节 + 优势 → 对比缺口
- **我们** §1：P1 背景 / P2 方法现状 / P3 缺口 / P4 我们做什么 / P5 主要发现（6 个数字）/ P6 贡献 (i)–(iv)
- **应改成**：三处硬伤。(a) **P5 是结果预告**：一段里塞 55.3 / 98.7 / 5.4× / 1.8–7.7 / 3.0–14.7 / 40% 六个数字，摘要（L7）已说过一遍，§4.3–§4.5 再说一遍，同一组数字出现 3 次（55.3 全文 6 次、0.60 4 次、99.1 4 次、5.4-fold 4 次）。标杆的引言最多给一个定性主张 + 一个数字。(b) **P6 编号贡献清单是体裁错配**：118526/118159/118449 三篇 **0/3** 使用 (i)–(iv) 式清单，118449 用"the objective of this paper is to introduce …"叙述式。(c) 段间缺转折：§1 的 3 处句首连接词全部是段内枚举（First / Second / Third），P1→P2→P3 三处真正的段落转折一个标记都没有；§2/§3 共 31 句零句首连接词（详见 §3.2）。三篇标杆的引言在同一位置都用 "However / Although / While" 转（118159 §1 有 7 处，其中 4 处在段首转折）。

---

# 3. 语句层统计

脚本 `audit/sentence_stats.py` 可复现下表（`D:/install/anaconda/envs/uqbench/python.exe sentence_stats.py`）。四行同口径：剔除图表标签与参考文献后按 `[.!?]` 切句，丢弃 <4 词的残句。

| 文本 | 词数 | 句数 | 平均句长 | 句长 s.d. | >40 词句占比 | 被动句占比 | we/our 每千词 | 引用标记 每千词 | 句首连接词占比 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 118526 (benchmark) | 10,012 | 386 | 25.9 | 12.6 | 9.6% | 29.5% | 17.2 | 14.58 | 12.2% |
| 118159 (comparative) | 8,406 | 320 | 26.2 | 16.0 | 12.2% | 31.6% | 17.6 | 3.45 | 12.8% |
| 118449 (challenge) | 9,789 | 301 | 32.5 | 21.1 | 27.9% | 32.2% | 4.3 | 3.98 | 7.6% |
| **我们（§1–§4）** | 2,708 | 102 | 26.5 | 17.8 | 16.7% | 31.4% | 5.9 | **0.00** | **4.9%** |

方法局限（须写进稿件或至少自知）：被动率用 `be + (…ed|…en|不规则表)` 粗匹配，会把状态形容词（"is restricted to"）计入，四篇同法可比但绝对值偏高约 3–5 个百分点；引用计数对数字制用 `[n]`、对作者年制用 `(Author, Year)`/`Author et al. (Year)`，故 118526/118159（数字制）与我们（拟用数字制）可比，118449（作者年制）仅作参考。

## 3.1 目标区间与最大偏离

| 指标 | 标杆区间 | 我们 | 判定 | 目标 |
|---|---|---|---|---|
| 平均句长 | 25.9–32.5 | 26.5 | 合格 | 26–29 |
| 句长 s.d. | 12.6–21.1 | 17.8 | 合格 | 15–20 |
| >40 词句占比 | 9.6–27.9% | 16.7% | 合格 | 12–18% |
| 被动句占比 | 29.5–32.2% | 31.4% | 合格（但违反 FACTS 规则 7 的"主动为主"） | 26–30% |
| we/our 每千词 | 4.3–17.6 | 5.9 | 区间内但偏向低端 | 12–18（与 118526/118159 同制） |
| **引用标记每千词** | 3.45–14.58 | 旧稿 **0.00**；现行 parts 版 **3.66**（§1 6.55 / §2+§3 4.29 / §4 0） | 已达标，见 §3.3 | 不再按密度配额，只补三处技术归属 |
| **句首连接词占比** | 7.6–12.8% | **4.9%** | 聚合值有误导，见 §3.2（§1 已 23.1%，§2/§3 为 0） | 按章设配额，不设全篇配额 |

## 3.2 连接词的分布（聚合值掩盖了倒挂，修订 §3.1 的读法）

把"句首连接词占比"按章拆开，四篇的差别不在总量，而在位置。我们的 4.9% 是引言高、技术章为零的平均数。

| 章节 | 我们 | 118526 | 118159 | 118449 | 判定 |
|---|---:|---:|---:|---:|---|
| §1 引言 | **23.1%**（3/13） | 20.5%（8/39） | 13.5%（7/52） | 17.2%（5/29） | 已高于全部标杆，**不应再加** |
| §2/§3 方法与设定 | **0.0%**（0/31） | 9.0%（18/201） | 9.1%（8/88） | — | 缺 9 个百分点 |
| §4 结果 | 1.0%（1/99，新稿）/ 5.4%（37 句，旧稿） | 14.7%（17/116） | 11.8%（20/169） | 6.5%（17/262） | 缺 6–13 个百分点 |

- 结论修正：不是"全篇连接词不足"，而是**引言过密、技术章空缺**。真正需要补的是 §2.5（可识别性诊断的转折）、§4.3–§4.6（每个新主张的段首），而不是引言。
- 可执行配额（按句数折算，非拍脑袋）：§1 加 0 处；§2 加 2 处（"a single kappa is meaningful only if" 前、"where either fails" 前）；§3 加 1–2 处；§4 加 6–8 处，只放在段首主张句，不放进枚举。
- 附带发现：旧稿的 §2、§3 共 31 句**零**句首连接词，与"小节平均 58–90 词"是同一个症状（定义罗列而非论证推进）。

## 3.3 引用密度（现行 parts 版复核，替代 §3.1 的旧值）

计数语法为 `{cite:...}`，一处花括号记一次事件，组内每个 key 记一次使用。正文词数同口径（散文行）。

| 文件 / 章 | 事件 | key 使用 | 不同文献 | 词数 | 每千词 | 每百词 |
|---|---:|---:|---:|---:|---:|---:|
| `intro_discussion.md`（§1、§5、§6、可得性） | 21 | 37 | 23 | 3,205 | 6.55 | 0.66 |
| `methods_rewritten.md`（§2、§3） | 9 | 12 | 11 | 2,099 | 4.29 | 0.43 |
| `results_fixed.md`（§4） | 0 | 0 | 0 | 2,890 | 0.00 | 0.00 |
| **正文合计** | **30** | **49** | **30** | **8,194** | **3.66** | **0.37** |

- 与标杆对照：118526 14.58 / 118159 3.45 / 118449 3.98（每千词）。**我们 3.66 落在两支中间**，与两篇非 118526 的稿子几乎相等。
- 118526 之所以高（14.58），是它把引用铺进了结果章（每个方法对比都挂文献）；我们的 §4 按"数字句不挂引用"的规则是零，这是**设计选择**而非缺陷。把两篇不同规则的文章按同一密度指标比，是度量的错配，我原先给的"≥8/千词"目标据此撤回。
- 仍缺的三处属**技术归属**（不是密度）：§2.2 用两种同时覆盖的定义却无出处；§2.4 的 `(1−α)^m ≥ 1−α_Q` 无出处；§4.7 的 GP 无出处。补这三处即可，不必为凑密度在 §1 加引。
- 结构观察：30 篇里 16 篇只用一次，复用最高的是 `stent2026conformal`、`chin2026conformal`、`tangsali2026predictive`、`tan2026threshold`、`lejeune2020mechanical` 各 3 次。引用集中于"最近同题工作"，经典方法学文献（Vovk、Lei、Šidák）各只出现一次，属正常但值得确认经典文献是否都在正文而非仅综述句。
---

# 4. 引用与主线

## 4.1 归因他人观点的三种手法（各 3 条原文）

### 118526：并置式归因 + 转折收束
1. "A wide range of architectures have been proposed to introduce inductive biases relevant to the underlying structure of physical problems. For instance, convolutional neural networks (CNNs) have been applied to structured grids [7] while graph neural networks (GNNs) have been applied to problems defined on unstructured meshes … [8, 9]."（L53-56）—— 一句给出"谱系 + 代表 + 引用"，不做评价。
2. "PINNs have been applied to a broad range of problems [11, 12, 13, 14, 15], **but** face scalability challenges as they typically need to be retrained for every change in initial or boundary condition."（L59-60）—— 归因后立刻用 but 收成一条共同缺陷。
3. "**Consistent with previous studies [45, 53]**, we found that using the strong form of the PDE only produces meaningful phase field fracture results in the 1D setting."（L900-901）—— 用自己的结果给文献背书，反向归因（先有本文结果，再说与文献一致）。

### 118159：两两并置 + "相同目的、不同实现"统一句
1. "Within the experimental mechanics community, two key approaches have emerged for calibrating model parameters using full-field digital image correlation data: Finite Element Model Updating (FEMU) and the Virtual Fields Method (VFM) [5]."（L55-57）—— 用一个引用把两个方法同时挂上，建立"二人转"框架。
2. "**Although both methods aim to** correlate experimental observations with model predictions, **they differ significantly in** their formulation, numerical implementation, and computational demands."（L58-61）—— 全篇的枢轴句：先给共同点，再列三个差异维度，后面每一节都对应一个维度。
3. "Existing reviews and comparisons in the literature employ finite difference schemes to approximate objective function gradients. **However**, both methods can leverage forward and adjoint sensitivities … **To our knowledge, for the first time**, we developed forward and adjoint local sensitivity analyses…"（L2546-2553）—— 先给"既有做法"，再用 However 指出不足，再给"首次"主张。三步紧凑，且"首次"有明确范围（forward/adjoint local sensitivity in VFM）。

### 118449：长引用串 + 一句总判
1. 引言首段连续 20 余个 `Author (Year)`，句末收："**Consciously or not, the majority of such models focus on describing a particular aspect of the problem, while ignoring others.**"（L37-38）—— 引用串不承担论证，只承担覆盖面；论证由一句总判承担。
2. "in the best of cases, such models turn out to be descriptive of actual fracture only under limited conditions, **while they may predict grossly incorrect and even non-physical behaviors in general**; see, e.g., the recent review by Lopez-Pamies et al. (2025)…"（L39-41）—— 分级判断（best case / in general），把批评写成"条件失效"而不是"全错"，可防守。
3. 脚注 5："Despite the fact that it was the study of uniaxial tensile strength that … started research into fracture over almost two centuries ago, the precise and complete definition of strength … was only introduced a few years ago (Kumar and Lopez-Pamies, 2020; Kumar et al., 2020)."（L243 脚注）—— 把"文献缺口"放进脚注，正文保持流畅。**这是我们可以直接借用的一招**：主线的批评留在正文，史学性的"谁先谁后"放脚注。

### 我们的问题
- §1 P2（L27）"it is now applied routinely to regression surrogates in mechanics"、§1 P3（L30）"has been questioned for particular estimators and particular physics"、"the literature does not agree on what field-level coverage should mean"—— 三处都是对文献状态的断言，**零引用**。审稿人只要问一句"which literature?"，整段就塌。
- 缺 118159 式的"二人转"枢轴句：我们真正的对手不是"某方法"，而是"传播 vs 直接标定"这一对构造，但全文没有一句把它们并置定义（最接近的是 §2.3 L67-71，被拆成两个加粗小标题，失去了对照张力）。

## 4.2 主线收束：三篇各自在第几节、用什么句式回到标题

| | 位置 | 原句 | 句式机制 |
|---|---|---|---|
| 118526 | §4 Conclusion P1 末 + P2 末（L1602-1627） | "We have published the dataset and open sourced the code to reproduce the dataset and the benchmark models to enable other research groups to build up on them to exceed the baseline performance." + "…suggests that our dataset can serve as a challenging benchmark for evaluating the robustness of different modeling approaches." | 用 `enable others to …` / `serve as a …` 把"我们做了什么"翻译成"别人能拿它做什么"，标题里的 "benchmark" 在末段以名词重现 |
| 118159 | §6 Conclusion P2 末（L2555-2557） | "…we have also shown that the computational cost of FEMU is considerably higher than that of VFM. Therefore, it is up to the engineer to decide if the generally greater accuracy of FEMU warrants the considerably more time-consuming inversion process for their particular calibration problem." | 用 `it is up to the engineer to decide` 把对比结果交还给使用者，标题里的 "comparative study" 落地为"选择权" |
| 118449 | §6 P3（L1550-1553） | "Not passing one test makes a model not viable. Passing all nine tests makes a model viable, but not necessarily foolproof. … passing the nine challenge problems is a necessary but not sufficient condition…" | 对偶句 + `necessary but not sufficient`，一句话锁定主张的适用范围 |

共同点：**三篇都在最后 150 词内用一句"可判定"的话把标题承诺变成判据**（"serve as a challenging benchmark" / "up to the engineer to decide" / "necessary but not sufficient"），且都不引入新数字。

## 4.3 我们稿件的主线断裂与重复

| # | 位置 | 现状 | 性质 |
|---|---|---|---|
| B1 | 标题 L1 vs 表 L161-164 | 标题 "Conformal coverage **does not transfer** from fields to quantities of interest"；四行结果中三行为负 gap（−8.7/−9.9/−9.4），即过覆盖；§4.6 L210 又自陈单调轴上"两定义逐行相等（0.553 in both, every seed）" | **主张越界**：绝对否定与实际"符号随泛函改变"冲突。审稿人第一条意见必然是"your own Table 2 refutes your title" |
| B2 | 摘要 L7、亮点 L13 vs 表 L161、数据说明 L99 | 摘要/亮点称 "peak **load** 55.3%"；表内为 "max over 13 loading steps (**psi**)"；L99 明确 psi 与 reaction force 是**两个**序列 | **指称错误**：`max psi` 不是峰值载荷。要么在 §3.1 定义 psi 是什么物理量，要么全文改称 "peak of the scalar response psi"。"load" 一词只能给 reaction force |
| B3 | §1 P5 L36 | 一段六个数字（55.3/98.7/5.4×/1.8–7.7/3.0–14.7/40%），摘要已给过，§4.3–4.5 再给 | **三次重复**：55.3 全文 6 次、8.7 5 次、0.60 4 次、99.1 4 次、5.4-fold 4 次。引言应只留一个数字 |
| B4 | §2.2 L59、L63 | 定义 `C_sample` 并声明 "C_entry ≡ C_sample identically; we state this because the two are sometimes reported as different quantities"，此后全文再未使用 `C_sample` | **悬空定义 + 无引用断言**："sometimes reported as different quantities" 需要引用，否则删掉整句 |
| B5 | §3.5 L115 vs §4.1 L137 vs §4.6 L206 | §3.5 列出 6 档（0.08/0.05/0.01/1e-3/5e-4/1e-4）；§4.1 表称 "grid over 7 levels"；§4.6 用的 α=6e-4 **不在**任何一档 | **内部矛盾**：两套网格混称同一套；6e-4 是插值值却写成网格点 |
| B6 | §4.1 L127-129 | 用 200 词复述 §3.1–3.4（架构、划分、标定规则） | **主线停滞**：进入第一个数字前重复一次方法章 |
| B7 | §4.7 L212-220 | 成本表与全文主张无因果，GP 基线在别处从未出现 | **孤立小节**：118526 用一句带引用的句子处理同一信息（L1530-1532） |
| B8 | Appendix L248-249 vs 正文 L163-164 | 正文 "mean over 13 steps / mean over 784 sites"，附录 "psi \| integral / dispY \| integral" | **术语漂移**：mean 与 integral 混用，附录是作图数据源，改一处即可 |
| B9 | §4.6 L208 | "It also explains why field-level calibration, however accurate, cannot by itself certify a derived quantity." 是全稿唯一真正回到标题的句子，却埋在 Results 第五小节 | **主线收束错位**：该句应升格为 §6 的主句 |
| B10 | §2.1 L52、§3.1 L99、§4.1 表 L134 | 三处写 "psi **and reaction force**, m = 13"，但全部结果表与 CSV 只有 psi 与 dispY 两列，reaction force 从未进入任何数字 | **维数自相矛盾**：并置两条 13 步序列则 m 应为 26，声明 m = 13 就等于说只用了 psi。这是 "peak load" 误称的根源（摘要据此把 psi 的峰值读成载荷）。三处须同时改，只改摘要不解决 |

## 4.4 符号对水平的依赖（B1 的量化依据）

按 `w6_seed{0..4}.csv` 逐档复算 ψ|max 的 gap（5 种子均值，括号内为种子 s.d.）：

| α | 0.08 | 0.06 | 0.05 | 0.01 | 1e-3 | 5e-4 | 1e-4 |
|---|---:|---:|---:|---:|---:|---:|---:|
| gap (pp) | +52.50 | +41.39 | +34.86 | +0.93 | −8.70 | −9.26 | −9.70 |
| s.d. | 2.59 | 2.13 | 1.82 | 0.34 | 0.22 | 0.19 | 0.25 |

- 因为 `gap = 100·(C_direct − C_prop)` 且 `C_direct ≈ 90%`，gap 过零点按定义就是 α* = 9.3e-3。**符号既随泛函变，也随水平变**，两者都不是缺陷，而是同一个交点的两面。
- 因此任何"符号由泛函决定"的表述必须带水平（α = 0.05）才有真值；摘要与 Highlight 目前只报"两轴符号相反、水平与规则固定"，是唯一无条件为真的写法，**不要改成 "with the functional"**。
- α = 0.01 的 +0.93 虽 5/5 种子为正（+0.60 到 +1.49），但低于 1 pp 的解释阈值，不得用作"正号已分辨"的证据。
- 若要让 B1 的标题问题彻底闭合，标题宜写成"符号与幅度由（泛函，水平）共同决定"，而不是"不可传导"。

**修订后的读法（替代初版"偏离最大项"的两段）**

- 五项句法指标（句长 26.5、s.d. 17.8、>40 词 16.7%、被动 31.4%、引用 3.66/千词）全部落在标杆区间内，**不再有"严重偏离"项**。
- 真正的偏离移到了分布形态上，两处：§3.2 的句首连接词倒挂（§1 23.1% 高于标杆、§2/§3 为 0），§1.3 A2 的小节粒度（80 词 vs 470–753）。前者是句法问题，后者是结构问题，都靠"改分布"而非"加量"解决。

---

# 5. 改写清单（按优先级）

| P | 位置 | 现状 | 应改为 | 理由 |
|---|---|---|---|---|
| P0 | 全文 §1–§4 | 引用标记 0 个 | 每个"文献状态"断言挂 1–3 个引用，总量 ≥8/千词（约 22 条正文引用）；优先补：保形预测在力学中的既有应用、场层覆盖的四种定义各自出处、联合/同时覆盖的经典结果、TACR 与 NVIDIA 两条最近工作 | 引用密度 0.00 vs 3.45–14.58 是唯一"零值"偏离，单独构成拒稿理由 |
| P0 | 标题 L1 | "does not transfer" 绝对否定 | 降级为可防守的双向主张，例："Conformal coverage transfers to quantities of interest with a sign set by the functional" | 表 2 三行过覆盖、§4.6 又自陈单调轴相等，标题与自家数据冲突 |
| P0 | §2.1 L52、§3.1 L99、§4.1 表 L134 | "psi and reaction force, m = 13"（摘要已改为 "the peak of ψ"，正文三处未改） | 三处统一删 "and reaction force"，改为 "psi over 13 loading steps, m = 13"；如确实用过 reaction force，则 m 改 26 并补该组结果 | 两条序列并置则 m 应为 26；审稿人一算就发现维数与声明不符，这比措辞错误严重 |
| P1 | §1 P5 L36 | 六个数字的结果预告 | 只留 1 个数字 + 1 个定性主张（符号由泛函决定），其余移到 §4 | 55.3 全文 6 次、0.60 4 次；引言复述结果会稀释 §4 的发现感 |
| P1 | §1 P6 L39 | (i)–(iv) 编号贡献清单 | 改叙述式一段（118449 式）"The objective of this paper is to …"，最多三个动作 | 3 篇标杆 0/3 使用编号清单；CMAME 正文罕见此体裁 |
| P1 | §3 全章 L95-119 | 六小节共 349 词，平均 58 词/节 | 合并为 3 节（Data and split / Surrogate / Calibration rules and level grid），每节 150–200 词，每节补一句"为什么这样设" | 小节 80 词 vs 标杆 470–753，读者得到参数得不到理由 |
| P1 | §4 全章 | 7 表 0 图；四节以表开场 | 按 Appendix B 计划实装 4 张图并**在正文引用**：图 3（覆盖 vs α + 5 种子带）进 §4.3/§4.4，图 5（宽度比）进 §4.5，图 6（两定义对照）进 §4.6；压缩 3 张表进附录 | 每图词数标杆 385–807，我们 ∞；表密度 380 vs 1,228–3,337 |
| P1 | §4.1 L127-142 | 200 词复述协议 + 8 行设置表 | 删表、压到 60 词，只留"唯一变量是标定对象"与 ±0.6 pp 分辨率两条 | 与 §3 重复，主线停滞一次 |
| P2 | §4.3 L170 | 机制段无引用 | 挂 2 条引用（重尾/联合覆盖、函数泛函的传播界），并把"the sign is predictable"降为"the sign is consistent with"（除非有定理） | 断言强度超过证据：现文只有 4 行经验结果支撑一个一般性机制判断 |
| P2 | §4.6 L210 | "Where the two definitions coincide" 作为附注 | 前移为 §4.6 的第二段主句，并明确"传导在单调轴上恒等、在非单调场上失效"，与标题呼应 | 这句是全文最关键的限定，埋在段末等于自我拆台 |
| P2 | §4.7 L212-220 | 独立成本小节 | 并入 §3.3 末尾一句（含引用式表述"as a feasible lower bound"），删表 | 与主张无因果，占 72 词 + 1 表 |
| P2 | §5 L226 TODO | 按"四问"分四段 | 按"四结论"分四段，一段一结论；末段用 "A notable limitation is …; this choice, however, allowed …"；把 §4.6 L208 那句话取上来做第一段首句 | 118159 §5 的段落单位是结论不是问题 |
| — | 图号（已关闭 17:19） | 曾出现 §4 引 Fig. 1–5 而文件名/规格为 Fig. 2–6 的错位 | 已按 (b) 方案解决：示意图删除、图包重命名为 `fig1_calibration`…`fig5_two_definitions`，`figure_specs.md` 同步为 Fig. 1–5，§4 五处引用逐行对上（Fig. 1→4.2、2→4.3/4.4、3→4.4、4→4.5、5→4.6）。审计不再保留该条 | 代价是失去问题示意图：三篇标杆的首图都是示意（118526 数据集与工况、118449 单轴拉伸装置），若日后加回须整体回 6 图并重排 §4 五处引用，属结构决策 |
| P2 | `paper_draft.md` Appendix B | 旧稿附录仍列 6 图（Fig. 1 = 问题示意、…、Fig. 6 = 两定义），与 `figure_specs.md` 明写的 "Figure 1 to Figure 5 of paper_v2.md" 冲突 | 旧 Appendix B 整表待删，以 `parts/figure_specs.md` 的 5 图为唯一编号源 | 正文、规格、文件名三处已一致指向 1–5，只剩这一处旧编号；留着会让读者去找不存在的 Fig. 6 |
| — | §4.4 vs Fig. 3 图注（已关闭） | 正文写"六档非饱和水平"，图注曾写"低于 1e-3 省略"，图上可能只有五点 | 已由 figure-maker 把 Fig. 3 改为绘六档（补 α=5e-4），正文与图注数目一致，无需再改措辞 | 数一致比加解释便宜，且第六点（m_eff 10.42）正是极差 1.09 的依赖点 |
| P2 | §4 全节（现行 parts/results_fixed.md） | 单种子值与五种子均值在句内混排是本稿的高频错误源（旧句 "from 0.553 to 1.000" 即前端五种子均值、后端单种子值，1.000 仅 seed 0 成立）。自检后另发现一例已修：§4.4 曾用五种子 κ = 11.3 去对照 seed 0 的 m_eff 区间 [10.38, 11.36]，已改为该种子自身的 10.95（`w6_final.csv` 的 kappa_hat_final = 10.9507） | 投稿前做一次口径自检，每个含小数的句子确认两端同源；确需混排时（如 §4.2 的 0.23 pp @ref seed 与 0.278 pp @5 seeds）必须在同句标注 | 一个 0.9999 被写成 1.000 不会毁掉论文，但"同一句两种口径"会让审稿人怀疑其余数字的构造 |
| P2 | parts/results_fixed.md:45 末句 | "The axis supplies the dependence structure, and the dependence structure decides the sign." | 改为 "The dependence structure, which differs between the two axes, decides the sign." | 同段上文已承认两轴由两个网络、跨轴不可分离，末句又把符号归给轴，属段内不一致；§5 已改用"场的性质而非方法的性质"的表述，两处须对齐 |
| P3 | §2.2 L63 | C_sample 悬空定义 + 无引用断言 | 删该句，或改为一句带引用的注（"the two are sometimes reported separately [refs]"） | 悬空定义会被问"你算了没有" |
| P3 | §3.5 L115 / §4.1 L137 / §4.6 L206 | 6 档 / "7 levels" / 6e-4 三处不一致 | 明确两套网格各自的用途（7 档用于标定核查、6 档用于覆盖扫描），6e-4 标注为"插值" | 内部数字矛盾是审稿人最容易核实的一类错误 |
| P3 | 摘要 L7 | "one fit/calibrate/test split (20,000 and 10,000 points)" 漏掉拟合集 | 改为 "40,000 / 20,000 / 10,000" 三个数 | 摘要的划分数字与 §3.2 不一致，读者会以为 fit=20k；三个数同字数不增加负担 |
| P3 | Appendix L248-249 | "integral" | 统一为 "mean" | 术语漂移，制图脚本按名取值会出错 |
| P3 | 全稿句法 | 句首连接词聚合 4.9%，但 §2/§3 为 **0/31 句**，§1 已达 23.1%（高于三篇标杆的 13.5–20.5%） | 按 §3.2 的配额分配：§1 加 0、§2 加 2、§3 加 1–2、§4 加 6–8，只放段首主张句；目标 §2 约 9%、§4 约 11–14% | 缺的不是总量而是分布；在已过密的 §1 继续加词会把引言推得更冗 |
| P3 | §1 全段 | 段落 91 词/段（标杆约 151–201） | 六段并为五段，P2+P3 合并（方法现状与缺口本是同一动作） | 段落过短导致每段只做半件事，读者读到的是一串断言 |

---

## 附：可复现命令

```
D:/install/anaconda/envs/uqbench/python.exe audit/sentence_stats.py    # 表 3
D:/install/anaconda/envs/uqbench/python.exe audit/arch_stats.py        # 表 1
```

中间产物：`audit/_sections.json`、`audit/_arch.json`、`audit/_sentstats.json`。
