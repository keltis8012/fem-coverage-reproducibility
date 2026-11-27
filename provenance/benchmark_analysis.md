# 标杆论文结构与句法拆解（仿写图纸）

> 分析对象：118526 / 118449 / 118159 / 118089 四篇 CMAME 2025 预印本全文（`D:/Paper/FEM/data-fem/_dump_*.txt`）。
> 对照对象：`results_and_abstract.md`（v1，205 words 摘要 + 4.1–4.7 结果节）。
> 数字口径：一律以 `02_direction/FINAL_TOPIC.md` 与任务书给定清单为准；本文件**不新增任何数字**，只搬运与比对。
> 引用格式：`[118526 §3.2]` = 论文 ID + 章节；括注 `[§A-3]` = 本文件第 2 节动作库编号。
> 性质标注：**[实测]** = 本机统计；**[原文]** = 逐字引文；**[推断]** = 我的判断。

---

## 0. 使用说明与口径登记

1. 本文件只做结构与句法，不评价研究本身的价值。
2. 所有"标杆怎么做"的判断都给了可回查定位；四篇中**没有**的做法，明确写"未能定位"，不拿别处的惯例冒充。
3. **词数占比**以正文（标题→参考文献前）为分母，用 `pdftotext` 文本切片统计，含图表标题、不含参考文献与附录（118526 的附录另计）。四篇均为预印本排版，与期刊版面不同，故只用于**相对比例**比较。
4. 三处数字口径冲突（已按任务书取值，但请 team-lead 裁决，见 §6）：
   - 功效：任务书 "90 vs 91 需 13,500/组"，`FINAL_TOPIC §2.1z` 写 12,800/组 → 本文件用 **13,500**。
   - κ：任务书 "10.9"，`FINAL_TOPIC §2.1v` 写 10.95 → 本文件用 **10.9**（正文首次出现按 §2.1w 写定义式）。
   - 场层边际档数：任务书称"七档"但列出 6 个值；`FINAL_TOPIC §2.1y` 说明 α 网格扩至 7 点（含 0.06）而表只报 6 点 → 本文件写 **六档（网格七点）**。

---

## 1. 骨架对照表

### 1.1 汇总：四篇的"体型"

| 指标 | 118526（ML benchmark） | 118449（9 个 challenge problems） | 118159（FEMU vs VFM） | 118089（ICKAN vs EUCLID） |
|---|---|---|---|---|
| 正文词数 [实测] | 12,657 | 12,079 | 11,926 | 9,352 |
| 图 / 表 [实测] | 17 / 5 | 23 / 3 | 15 / 7 | 13 / 1 |
| 参考文献 [实测] | 134 | 86 | 58 | 73 |
| 章节数（一级） | 4 + 附录 | 6 + 2 附录 | 6 + 附录 | 5 + 6 附录 |
| 摘要词数 [实测] | 261（11 句） | **285（10 句，超 CMAME 250 上限）** | 191（10 句） | 144（7 句） |
| 摘要含结果数字？ | 否（只有规模数字 6,000 / 100） | 否 | 否 | 否 |
| 独立 Limitations 节？ | 无（散在 §3.1–3.6） | 无（§6 + 脚注） | 无（§5 末段一段） | 无（§4.2 行内小标题） |
| 独立 Data/Code 节？ | 有（§5 Additional Information） | 无（§1 内一句 + 脚注链接） | 无（§6 后一段） | 无（致谢后一段） |

**一句话结论**：CMAME 这类对比/基准论文的通用体型是 **Intro 10–17% + 方法/协议 25–50% + 结果 33–52% + 结论 3–5%**，**摘要一律不写结果数字**，**局限一律不单独成节**。

### 1.2 118526 —— Benchmarking ML for phase-field fracture

| 节 | 原文标题 | 词数 | 占比 | 图表落点 | 写法要点 |
|---|---|---|---|---|---|
| Abstract | — | 261 | — | — | 背景 4 句(88w) → 缺口 1 句(22w) → 做法 1 句(23w) → **规模 2 句(36w)** → 基线 1 句(32w) → 目标 1 句(30w) → 意义 1 句(30w)。**零结果数字** |
| 1 | Introduction | 1,421 | 11.2% | Fig 1（已有 benchmark vs 本文 benchmark 对比图） | 6 段：数据驱动大势 → 架构谱系（CNN/GNN/PINN/算子） → "However, despite these advances…"四大痛点 → 为什么选断裂+PFM → "In this work our primary goal…"+三条目标 → 路线图 |
| 2 | Methods | 6,352 | **50.2%** | Fig 2–6；Tab 1（材料参数）、Tab 2（仿真规格）、Tab 3（基线模型与训练方案） | 2.1 相场理论（2.1.1 建模 / 2.1.2 能量分解三法 / **2.1.3 基准验证算例**）→ 2.2 数据集规格 → 2.3 基线模型（2.3.1 PINN / 2.3.2 FNO / 2.3.3 UNet）→ 2.4 集成方法 |
| 3 | Results and Discussion | 4,146 | 32.8% | Fig 7–12；Tab 4（MSE）、Tab 5（Dice/集成） | 3.1 PINN / 3.2 FNO / 3.3 UNet / 3.4 Ensemble / **3.5 横向比较** / **3.6 A Note on Performance Metrics**（指标本身被论证） |
| 4 | Conclusion | 407 | 3.2% | — | 两段：①"In this work, we implemented…Our results indicate that…"复述做了什么+三条结论+"We have published…"；②敏感性/未来方向 |
| 5–7 | Additional Information / Competing interest / Acknowledgments | 331 | 2.6% | — | 数据与代码可得性放这里，**不占摘要** |
| App. | mesh study、FNO 补充结果 | 未计 | — | Fig 13–17 | 网格无关性 + 多余图全部下沉附录 |

**可抄的三点**：① 方法节占一半，因为"数据集论文"的贡献就是协议本身；② 3.6 单独一节论证"为什么用这个指标"——这正是我们要论证"为什么报 coverage 之外还要报 width"的同构位置；③ 图 1 是"旧 benchmark vs 新 benchmark"的对照图，我们可用"三层评估（case/field/QoI）"示意图替代。

### 1.3 118449 —— Nine circles of elastic brittle fracture

| 节 | 原文标题 | 词数 | 占比 | 图表落点 | 写法要点 |
|---|---|---|---|---|---|
| Abstract | — | 285 | — | — | 现状(47w) → 病灶 1 句(21w) → 后果 1 句(35w) → 做法 1 句(41w) → 范围 1 句(20w) → **选例标准 i/ii/iii 一句 61w** → 演示 1 句(58w)。**零数字** |
| 1 | Introduction | 1,248 | 10.3% | **Tab 1（9 问题 × 4 类断裂现象 的矩阵表，放引言）**；Tab 2/3（两种材料常数） | 5 段：领域现状+批评 → "In this context, the objective of this paper is to introduce…" → 用两套模型/两套代码演示+"已经放到 GitHub" → 两种材料 → 路线图 |
| 2 | Fracture nucleation governed by strength | 4,092 | **33.9%** | Fig 1–8 | 2.1/2.2/2.3 三个试验，**每个试验内部模板固定**（见 §1.6） |
| 3 | …governed by Griffith energy competition | 1,338 | 11.1% | Fig 9–10 | 同上，一个问题 |
| 4 | …mediation between strength and Griffith | 2,537 | 21.0% | Fig 11–17 | 三个问题 |
| 5 | Fracture propagation | 2,293 | 19.0% | Fig 18–22 | 两个问题（Mode I / Mode III） |
| 6 | Final comments | 571 | 4.7% | Fig 23（九宫格总结图） | 4 段：重要性 → **"必要非充分"** → 结论性要求 → 可得性与 2D 替代方案 |

**每个 challenge problem 的内部骨架（7 步，可直接搬）**：
1. 定位句："The first challenge problem, shown schematically in Fig. 1(a), is that of a circular rod, of initial length L = 15 mm and radius A = 2 mm, that is subjected to uniaxial tension…"（[118449 §2.1]）
2. 实验/解析已知事实（判据来源）
3. **及格线句**："For a computational model of fracture to be viable, it must be able to deliver predictions that agree with these results, as well as with the orientation of the nucleated crack being orthogonal to the direction of the applied displacement."（[118449 §2.1]）
4. **"as announced in the Introduction"** —— 协议在引言已声明，此处只复述：[118449 §2.1]
5. 数值分辨率正当性："The mesh is unstructured and of uniform element size h = 0.03 mm, which is sufficiently small to lead to converged solutions."
6. 结果陈述 + 编号观察："There are two main observations from Figs. 2 and 3. First, … Second, …"
7. 判定句 + 反直觉收尾："Thus, the AT1 model can deliver predictions … provided that … contrary to a widespread misplaced belief in the literature — this is a mere fitting exercise…"

### 1.4 118159 —— FEMU vs VFM

| 节 | 原文标题 | 词数 | 占比 | 图表落点 | 写法要点 |
|---|---|---|---|---|---|
| Abstract | — | 191 | — | — | **零数字**：背景 2 句 → 方法定义 3 句 → 对比现状 1 句 → **缺口 1 句 "However, comparisons between the two methods usually involve approximations…"** → 做法 1 句 "Hence, in this study, we rigorously compare…" → 范围 2 句 |
| 1 | Introduction | 1,402 | 11.8% | Fig 1–2 | 8 段；**贡献段用 E1–E6 枚举实验**（"We perform the the following six experiments (E1 …"），并在引言就交底"用合成数据" |
| 2 | Variational problem | 1,720 | 14.4% | — | 弱形式推导，几乎无散文 |
| 3 | Inverse formulations | 1,779 | 14.9% | — | 3.1 FEMU 目标函数 / 3.2 VFM 目标函数与梯度 / 3.2.1 前向敏度 / 3.2.2 伴随敏度 |
| 4 | Numerical comparisons between FEMU and VFM | 6,150 | **51.6%** | Fig 3–14；**Tab 1–6，一个实验一张表** | **4.1 Assumptions and gradient verification**（先协议、先验证，再比数字）→ 4.2 E1 … 4.7 E6 |
| 5 | Discussion | 335 | 2.8% | — | 五段：方法差异总结 → 结论清单 → 灵敏度差异 → 适用范围 → **末段"a notable limitation of our study is…"** |
| 6 | Conclusion | 540 | 4.5% | — | "In this article, we have compared two widely used inverse methods … to explore their accuracy, sensitivity, and viability…" + 交给工程师的判据 |

**最值得抄的一处**：**4.1 先做"假设与梯度验证"，把 E1 才放数字**。这就是我们要的"结果节先给协议，再给数字"的**已发表范本**，而且它把"协议"包装成"验证"（gradient check），不是一个干巴巴的参数表。

### 1.5 118089 —— ICKAN vs EUCLID

| 节 | 原文标题 | 词数 | 占比 | 图表落点 | 写法要点 |
|---|---|---|---|---|---|
| Abstract | — | 144 | — | — | 7 句：**权衡式缺口**（传统模型可解释但表达弱 ↔ NN 表达强但不可解释）→ "To balance these trade-offs, we present…" → 机制 2 句 → 性质 1 句 → 结果 1 句（定性）→ 验证 1 句（定性）。**零数字** |
| 1 | Introduction | 1,600 | 17.1% | — | 长引言：按"模型无关 / 稀疏符号回归 / GP+NN"三分法铺文献 → KAN 是什么 → **"In this paper, we first address the question of how KANs can be adapted…"**（问句体，呼应标题）→ **正面对撞同期工作**（Abdolazizi et al. 2025 不是 input-convex）→ 无监督训练挑战 → NN-EUCLID 传承 → "without them, the method fails" |
| 2 | Modeling hyperelasticity using ICKANs | 2,075 | 22.2% | Fig 1 | 2.1 预备（**要点用 bullet list 列三条物理要求**）→ 2.2 模型 ansatz → 2.3 ICKAN 架构 |
| 3 | Unsupervised training of ICKANs | 1,171 | 12.5% | Fig 2 | 损失函数与训练流程 |
| 4 | Results | 4,057 | **43.4%** | Fig 3–13；Tab 1 | 4.1 Numerical benchmarks（**协议节：6 个真值模型、两档噪声、训练/验证试件**）→ 4.2 Accuracy and generalizability → 4.3 Interpretability |
| 5 | Conclusion | 449 | 4.8% | — | 三段：做了什么 → 数值证据 → 局限已被克服 + 未来工作 |

**最值得抄的两处**：
1. **4.1 只放协议，不放成绩**（"For benchmarking purposes, the ICKAN-based model is trained to approximate these material laws using the NN-EUCLID loss described in (32)."）——与我们 4.1 同构。
2. **行内小标题承载局限**："Limitations of symbolic interpretation: Expectedly, in a few cases, the symbolic models show a deterioration…"（[118089 §4.2]）——不另起节、不打断阅读，且带 "Expectedly" 降低防御性。这正是我们"we do not report κ on the spatial axis"该用的形态。

### 1.6 摘要逐句功能表（最重要的一张表）

> 功能码：**B** 背景 / **G** 缺口 / **A** 做法 / **S** 规模或协议 / **R** 结果 / **I** 意义 / **V** 可得性

| 篇 | 句序 | 功能 | 词数 | 句子起头（原文） |
|---|---|---|---|---|
| **118526**（261w） | 1–2 | B | 16+36 | "Data-driven approaches have the potential… / For example, computational modeling of fracture is a core challenge…" |
| | 3 | B（收窄到对象） | 24 | "Currently, phase field modeling (PFM) of fracture is one such approach…" |
| | 4 | B（现状） | 12 | "To date, machine learning techniques have shown promise in approximating PFM simulations." |
| | **5** | **G** | **22** | "While standard fracture benchmarks represent realistic scenarios frequently observed in practice, they typically do not provide sufficiently challenging tests for data-driven methods." |
| | **6** | **A** | **23** | "**To address this gap, we introduce** a challenging dataset based on PFM simulations…" |
| | 7–8 | S（规模硬数字） | 22+14 | "This dataset includes three energy decomposition methods, two boundary conditions, and 1,000 random initial crack configurations for a total of 6,000 simulations. / Each sample contains 100 time steps…" |
| | 9 | A（第二动作：基线） | 32 | "Alongside this dataset, we also implement and evaluate … as baselines…" |
| | 10 | I（目标） | 30 | "With this combination … we aim to provide a standardized and challenging benchmark…" |
| | 11 | I（意义） | 30 | "Our results highlight both the promise and limitations of popular current models…" |
| **118449**（285w） | 1 | B（领域史） | 47 | "Since the turn of the millennium … a slew of computational models have been proposed…" |
| | **2** | **G（病灶）** | **21** | "By and large, each new proposal focuses on a particular aspect of the problem, while ignoring others that have been well-established." |
| | **3** | **G（后果）** | **35** | "This approach has resulted in a plethora of models that are, at best, descriptors of fracture only under a restricted set of conditions, while they may predict grossly incorrect and even non-physical behaviors in general." |
| | **4** | **A** | **41** | "**In an attempt to address this predicament, this paper introduces** a vetting process in the form of nine challenge problems…" |
| | 5–6 | S（范围+选例标准） | 20+61 | "The focus is on the most basic of settings… / The challenge problems have been carefully selected so that: i) … ii) … iii) …" |
| | 7–8 | A/S（演示协议） | 58 | "For demonstration purposes … each challenge problem is solved with two phase-field models…" |
| **118159**（191w） | 1–2 | B | 13+31 | "Accurate identification of material parameters is crucial… / The two primary approaches … are known as FEMU and VFM." |
| | 3–5 | B（方法定义） | 17+19+12 | "In VFM, the objective function is… / In FEMU, … / It is minimized by…" |
| | 6 | B（现状对比） | 21 | "While FEMU is seen as more flexible, VFM is commonly used instead of FEMU due to its considerably greater computational expense." |
| | **7** | **G** | **22** | "**However, comparisons between the two methods usually involve** approximations of gradients or sensitivities with finite difference schemes, thereby making direct assessments difficult." |
| | **8** | **A** | **28** | "**Hence, in this study, we rigorously compare** VFM and FEMU in the context of numerically-exact sensitivities…" |
| | 9–10 | S（范围） | 13+15 | "To this end, both methods are tested on a finite strain elastoplasticity model. / We conduct a series of test cases…" |
| **118089**（144w） | **1** | **G（权衡式，兼背景）** | **26** | "Traditional constitutive models rely on hand-crafted parametric forms with limited expressivity and generalizability, **while** neural network-based models can capture complex material behavior **but often lack interpretability**." |
| | **2** | **A** | **17** | "**To balance these trade-offs, we present** monotonic Input-Convex Kolmogorov-Arnold Networks (ICKANs)…" |
| | 3–4 | A（机制） | 19+19 | "ICKANs leverage the Kolmogorov-Arnold representation… / We introduce trainable monotonic input-convex splines…" |
| | 5 | A（性质） | 22 | "The resulting models are both compact and interpretable…" |
| | 6 | R（定性，无数字） | 22 | "Through unsupervised training … ICKANs accurately capture nonlinear stress–strain behavior…" |
| | 7 | R（验证，定性） | 19 | "Finite element simulations of unseen geometries … confirm the framework's robustness and generalization capability." |

**四条可直接套用的摘要规律 [推断，基于 4/4 一致]**：
- **第 2–4 句必须有显式缺口**，且带转折词（While / However / By and large / at best）。
- **做法句以固定句式开头**：`To address this gap, we introduce…` / `In an attempt to address this predicament, this paper introduces…` / `Hence, in this study, we rigorously compare…` / `To balance these trade-offs, we present…`。四篇**无一例外**。
- **结果句可以零数字**（3/4 篇完全零结果数字）；若给数字，给的是**规模**而不是成绩（118526 的 6,000）。
- **可得性句在摘要中出现 0/4 次**（全部放在正文末尾段）。我们在摘要放一句是可接受的增量，但不能替代正文的 Data Availability。

### 1.7 三个专项问答

**(a) 结果节是否先给"协议"再给数字？——4/4 是，且有两种成熟做法**

| 论文 | 做法 | 原文定位 |
|---|---|---|
| 118159 | 独立 4.1 节做"假设 + 梯度验证"，E1 起才出数字 | "4.1 Assumptions and gradient verification"；"Before presenting the numerical experiments, we first verify that the presented gradients of the VFM objective … are implemented" [118159 §4.1] |
| 118089 | 独立 4.1 节只放 benchmark 设置（6 个真值模型/两档噪声/训练与验证试件），4.2 才出准确率 | "4.1. Numerical benchmarks" [118089 §4.1] |
| 118526 | 协议放在 Methods 2.2，且用**两张规格表**（材料参数表、仿真规格表）承载 | Tab 1 / Tab 2 [118526 §2.2] |
| 118449 | 协议散在每个问题内部，但**在引言预先声明**（"as announced in the Introduction"） | [118449 §1, §2.1] |

→ **我们 4.1 "Protocol and what is held fixed" 的定位是对的**，缺的只是"为什么这个协议能隔离出因果关系"的一句话（118526 用 "meaningful results / balanced investment" 完成同类工作）。

**(b) "我们没做什么"写在哪里？——不写在结果节开头，写在"该结论被误用的地方"**

- 118089 的行内小标题直接放在 4.2 的结果段中间：`Limitations of symbolic interpretation: Expectedly, in a few cases, …` [118089 §4.2]
- 118159 把"我们没做真实实验"放在 5 Discussion 末段 [118159 §5]
- 118449 把"通过九个算例 ≠ 万无一失"放在 6 Final comments 的第二段 [118449 §6]
- 118526 把"指标本身的缺陷"单列 3.6 节 [118526 §3.6]

→ 我们的"we do not report a κ on the spatial axis"、"we never claim a distinction between 90% and 91%"位置基本正确，但**第一条应搬进 4.4 的同一段**（现在在 4.4 末句，勉强合格），**第二条应搬进 4.3**（因为 0.9018 vs 0.9017 就在那张表里，读者最可能在那一刻误读）。

**(c) 局限：放哪、什么句式、多少字？**

| 论文 | 位置 | 句式骨架 | 字数 |
|---|---|---|---|
| 118159 | §5 末段（结论前） | "Finally, a notable limitation of our study is its restriction to ___. Several issues … become critically important when ___. **This choice, however, allowed us to** ___." | ~95 词/1 段 |
| 118089 | §4.2 行内 | "**Limitations of ___: Expectedly**, in a few cases, ___. This can be attributed to ___ and ___." | ~55 词/1 段 |
| 118449 | §6 第 2 段 + 脚注 11 | "Passing all nine tests makes a model viable, **but not necessarily foolproof**. Additional ___ should be performed…" | ~60 词 + 脚注 45 词 |
| 118526 | §3.6 整节 + 各结果小节末 | "While ___ provides a useful measure for this case, it has notable limitations. It does not ___." | 3.6 全节 **657 词**（含公式，占结果的 16%） |

→ **共性三条**：① 局限**必须紧跟"这个选择换来了什么"**（"This choice, however, allowed us to…"）；② 只用 1 段、50–100 词，不摊开；③ 用 "Expectedly / notable / however" 降调，不用 "unfortunately / we regret"。

---

## 2. 句法动作库（sentence moves）

> 用法：左列功能 → 直接替换空格。每条给原文与定位，未给出处的不要用。

### A. 缺口陈述（5 条）

**A-1｜"标准基准不够难"型**
> 原文："While standard fracture benchmarks represent realistic scenarios frequently observed in practice, they typically do not provide sufficiently challenging tests for data-driven methods."（118526, Abstract）
> 模板：`While standard ___ represent realistic ___ , they typically do not provide sufficiently ___ for ___.`

**A-2｜"没有 X，就说不清 Y"型（比 A-1 更硬，适合我们）**
> 原文："Without a rigorous exploration of more complex and diverse fracture scenarios, it remains unclear whether these ML models are truly able to capture the subtleties of fracture prediction."（118526 §1 第 4 段末）
> 模板：`Without a ___ of ___ , it remains unclear whether ___ .`

**A-3｜"病灶 + 后果"两连句（118449 的招牌）**
> 原文："By and large, each new proposal focuses on a particular aspect of the problem, while ignoring others that have been well-established." + "This approach has resulted in a plethora of models that are, at best, descriptors of ___ only under a restricted set of conditions, while they may predict grossly incorrect and even non-physical behaviors in general."（118449, Abstract 第 2–3 句）
> 模板：`By and large, each new ___ focuses on ___, while ignoring ___. This approach has resulted in ___ that are, at best, ___ only under a restricted set of conditions.`

**A-4｜"工具限制使对比不可做"型（最适合"无法直接比较"的立论）**
> 原文："However, comparisons between the two methods usually involve approximations of gradients or sensitivities with finite difference schemes, thereby making direct assessments difficult."（118159, Abstract 第 7 句）
> 模板：`However, comparisons between ___ usually involve ___ , thereby making direct ___ difficult.`

**A-5｜"权衡式缺口"（不贬低任何一方，最适合避开"已有人做过"的雷）**
> 原文："Traditional constitutive models rely on hand-crafted parametric forms with limited expressivity and generalizability, while neural network-based models can capture complex material behavior but often lack interpretability."（118089, Abstract 第 1 句）
> 模板：`___ relies on ___ with limited ___ , while ___ can ___ but often lacks ___ .`
> → **对我们的用法**：`Field-level calibration is cheap and interpretable, while functional-level calibration is exact but requires knowing the functional in advance.` 这样写既承认 TACR 的正确，又不与它撞车。

### B. 方法定位 / 基线公平（4 条）

**B-1｜"按某基准的成例选基线"**
> 原文："Following the example set by PDEBench [38], we choose three standard baselines: …"（118526 §2.3）
> 模板：`Following the example set by ___ , we choose ___ : ___ .`

**B-2｜"有限但均衡的投入"（防守"稻草人基线"）**
> 原文："Specifically, our goal was to make a balanced investment in baseline model selection – sufficient effort to generate meaningful results, while leaving advanced machine learning model development in this area to future work by both us and others."（118526 §2.3）
> 模板：`Our goal was to make a balanced investment in ___ – sufficient effort to ___, while leaving ___ to future work.`

**B-3｜"按引言所述（协议提前锁定）"**
> 原文："For demonstration purposes, as announced in the Introduction, we make use of the classical variational AT1 phase-field model and of the phase-field model of Kumar, Francfort and Lopez-Pamies (2018a) to simulate this and the subsequent challenge problems."（118449 §2.1）
> 模板：`For demonstration purposes, as fixed in Section 4.1, we use ___ for this and all subsequent comparisons.`

**B-4｜"为了公平比较才做了 X"（把方法学劳动转成卖点）**
> 原文："To provide a fair comparison between FEMU and VFM, we are extending their work by applying forward and adjoint sensitivities to also compute the gradient in VFM."（118159 §1）
> 模板：`To provide a fair comparison between ___ and ___ , we ___ .`
> → 我们对应句：`To isolate the effect of the calibration target, we hold the trained model, the calibration split and the test split fixed.`

### C. 协议固定项（4 条）

**C-1｜"算术式规模句"（一句话把实验矩阵说清）**
> 原文："We run all three energy decomposition methods (1000 initial conditions × 2 boundary conditions × 3 energy decomposition methods = 6000 simulations in total)."（118526 §2.2）
> 模板：`We evaluate (___ × ___ × ___ = ___ cells in total).`

**C-2｜"记录了哪些字段"（决定可复现粒度）**
> 原文："For each saved step, we recorded the phase field, and the x and y components of the displacement field."（118526 §2.2）
> 模板：`For each ___ , we recorded ___ .`

**C-3｜"分辨率足够 / 已收敛"（一句话挡住"网格不够"的质疑）**
> 原文："The mesh is unstructured and of uniform element size h = 0.03 mm, which is sufficiently small to lead to converged solutions."（118449 §2.1）
> 模板：`The ___ is/are ___ , which is sufficiently ___ to ___ .`

**C-4｜"只用评测、不进训练"（我们最该抄的一条）**
> 原文："These deformation paths are used solely for evaluation and not for training."（118089 §4.2）
> 模板：`The ___ are used solely for evaluation and not for calibration or training.`
> → 我们对应句：`The 10,000 test points enter neither the fit nor the calibration of q.`

### D. 数字报告（含不确定度）——**四篇全部不给 CI，需自建**

**先说事实**：在本机全文检索 `± / confidence / standard error / 95%` 的结果是——118526 只有图注 "± 1 Std"（Fig. 9）与"5 个种子"；118449 只有材料常数容差 "values within ±5% of those listed in Tables 2 and 3"；118159、118089 **零命中**。**四篇均未对准确率/覆盖类比例量报告置信区间**（未能定位）。因此 CI 报告**没有可直接照抄的范本**，这是我们的增量，也意味着句式要自建——下面 3 条仍从四篇的**数字报告习惯**中提炼，第 4 条是自建模板（标注为自建）。

**D-1｜"绝对差值 + 相对变化"双给**
> 原文："Hard voting improved the Dice score by ≈7.5% to 0.7321, soft voting by ≈7.3% to 0.7315 and stacking by ≈7.6% to 0.7325."（118526 §3.4）
> 模板：`___ improved ___ by ≈__% to ___ (from ___ ).`

**D-2｜"先报数，再当场定价它算不算好"**
> 原文："The Dice score achieved by the UNet models without ensembling (0.6804) shows a moderately good overlap between the predicted crack patterns and the ground truth. Given the sparsity of the cracked regions, this score represents a non-trivial result … though considerable room for improvement remains."（118526 §3.5）
> 模板：`___ (___ ) shows a ___ . Given ___ , this represents a ___ , though ___ remains.`

**D-3｜"量级倍数 + 上限口径"**
> 原文："especially for FEMU-FD for which the computation time is ≈20× larger than the computation time needed for VFM-FS or VFM-Adjoint"（118159 §4.2）；"the error in load and displacement objectives for FEMU is considerably smaller (approximately one order of magnitude) compared to VFM"（118159 §4.5）
> 模板：`___ is ≈__× that of ___ , i.e. __ order(s) of magnitude ___ .`

**D-4｜自建：比例量的 CI 报告句（四篇无范例，按统计惯例构造）**
> 自建模板：`Coverage is estimated on n = 10,000 held-out points; the 95% binomial interval on a 90% rate is ±0.6 pp, so any difference below 1 pp is not resolved by this design.`
> 配套表注模板（借用 118526 §2.2 的"表格自带口径"习惯）：`Note: n = 10,000 per cell. Both columns are computed from the same calibration split and the same trained model.`

### E. 反直觉结果（4 条）

**E-1｜"与文献普遍看法相反"（最锋利，慎用）**
> 原文："As demonstrated by the comparisons with the other challenge problems that follow — contrary to a widespread misplaced belief in the literature — this is a mere fitting exercise void of physical justification…"（118449 §2.1）
> 模板：`As demonstrated by ___ , contrary to a widespread belief in the literature, ___ .`

**E-2｜"没有它，方法失败"（短句重锤）**
> 原文："Notably, we demonstrate that monotonicity and input-convexity in ICKANs are essential for addressing the ill-posedness of unsupervised training—without them, the method fails."（118089 §1 末段）
> 模板：`Notably, we show that ___ is essential for ___ — without it, ___ fails.`

**E-3｜"公认缺陷，但在我们的实验里出现反例"**
> 原文："This spectral bias is a well known limitation of the FNO architecture [115]. However, in our experiments, the models were still able to capture certain high frequency features…"（118526 §3.5）
> 模板：`___ is a well known limitation of ___ . However, in our experiments, ___ .`

**E-4｜"承认偏差 + 立刻给补救"（把反例吸收掉）**
> 原文："We observe that in some cases the predictions start to deteriorate at larger strains. However, the issue can be addressed by conducting additional experiments…"（118089 §4.2）
> 模板：`We observe that in some cases ___ . However, the issue can be addressed by ___ .`

### F. 与先前工作切割（4 条）

**F-1｜"正面对撞同期工作，逐条指出它不含什么"（我们对 TACR / NVIDIA 必须这么写）**
> 原文："In contrast to our approach, the KAN models presented by Abdolazizi et al. (2025) are not input-convex and thus do not satisfy the (poly-)convexity requirements of hyperelasticity. Additionally, their approach was limited to supervised training using only stress-strain pairs."（118089 §1）
> 模板：`In contrast to our approach, the ___ of [ref] ___ . Additionally, their approach was limited to ___ .`

**F-2｜"承袭自己的前作"（说明增量边界）**
> 原文："This dataset extends our previous contributions to benchmark dataset development in mechanics, including the Mechanical MNIST dataset collection [34]. Specifically, it builds upon the Mechanical MNIST Crack Path dataset [59] by introducing a more advanced and more broadly relevant dataset."（118526 §1 末段）
> 模板：`This work extends our previous ___ . Specifically, it builds upon ___ by ___ .`

**F-3｜"我们补的是那块缺失的对照"**
> 原文："To provide a fair comparison between FEMU and VFM, we are extending their work by applying forward and adjoint sensitivities…"（118159 §1）
> 模板：`We extend ___ by ___ , which supplies the ___ that previous comparisons lacked.`

**F-4｜"点名一类做法的共同盲点"（群体切割，不点名个人，降低敌意）**
> 原文："Consciously or not, the majority of such models focus on describing a particular aspect of the problem, while ignoring others."（118449 §1）
> 模板：`Consciously or not, the majority of ___ focus on ___ , while ignoring ___ .`

### G. 局限（5 条）

**G-1｜"局限 + 它换来了什么"（最推荐）**
> 原文："Finally, a notable limitation of our study is its restriction to numerical results with synthetic data. Several issues not present in our study become critically important when performing ___ with real experimental data (e.g. ___ ). This choice, however, allowed us to compare inversion results against a ground truth in a controlled manner for both FEMU and VFM."（118159 §5）
> 模板：`A notable limitation of our study is its restriction to ___ . ___ become critically important when ___ . This choice, however, allowed us to ___ .`

**G-2｜行内小标题式（不打断阅读）**
> 原文："Limitations of symbolic interpretation: Expectedly, in a few cases, the symbolic models show a deterioration in the prediction of ___ relative to ___ . This can be attributed to ___ and ___ ."（118089 §4.2）
> 模板：`What this does not establish: ___ . This is expected, because ___ .`

**G-3｜"必要非充分"（把结论强度的天花板写明）**
> 原文："Passing all nine tests makes a model viable, but not necessarily foolproof. Additional direct quantitative comparisons with experiments should be performed to further validate the model."（118449 §6）
> 模板：`Satisfying ___ makes ___ , but not necessarily ___ . Additional ___ is required before ___ .`

**G-4｜"指标本身的局限"（我们对应"为什么 coverage 不够"）**
> 原文："While Dice score provides a useful measure for this case, it has notable limitations. It does not penalize the discontinuous crack paths…"（118526 §3.6）
> 模板：`While ___ provides a useful measure of ___ , it has notable limitations. It does not ___ .`

**G-5｜"前提条件写在脚注"（不占正文、但可被查到）**
> 原文："Since the material properties do not change between the nine tests, any computational model that requires such parameters to be changed from one test to the next cannot, in fact, describe fracture nucleation and propagation…"（118449 §1 脚注 11）
> 模板：`Since ___ does not change between ___ , any ___ that requires ___ to be changed cannot ___ .`

### H. 可得性声明（4 条）

**H-1｜"数据托管 + 永久标识"（CMAME Option C 的合格形态）**
> 原文："The full resolution and the 128x128 downsampled version of the PFM-Fracture dataset are publicly available on the Harvard dataverse at (https://dataverse.harvard.edu/dataverse/PFM-Fracture)."（118526 §5）
> 模板：`___ is publicly available in ___ at (___ ).`

**H-2｜"代码 + 网格一并给"（benchmark 类的最小充分条件）**
> 原文："Both of these codes, together with the corresponding FE meshes for all nine problems, have been made available on GitHub."（118449 §1）
> 模板：`Both ___ , together with ___ , have been made available at ___ .`

**H-3｜"复现句"**
> 原文："The source code and files needed to generate our numerical results are available at https://github.com/sanjais37/calibr8."（118159, Code availability）
> 模板：`The source code and files needed to generate our numerical results are available at ___ .`

**H-4｜"数据与代码同句"**
> 原文："The data and codes generated in the current study are freely available at https://github.com/mmc-group/ICKANs/."（118089, Data and code availability）
> 模板：`The data and codes generated in the current study are freely available at ___ .`

### I. 空结果 / 不可识别（3 条，**本篇必用**）

**I-1｜"我们找不到，因此不报"（比沉默强得多）**
> 原文："Therefore, we argue that both FEMU and VFM do not appear to be dramatically sensitive to mismatches between the data generation and inversion mesh sizes in this particular problem."（118159 §4.6）
> 模板：`We do not find ___ , and we therefore do not report ___ on this axis.`
> → **注意原文的双重限域**："we argue that … do not appear to be … **in this particular problem**"。三重降调（argue / appear / in this particular problem）是关键，缺一个就会被读成普遍结论。

**I-2｜"彻底失败"照实说**
> 原文："none of the models converged to the correct solution, and each of them resulted in a distinctly different crack pattern."（118526 §3.1）
> 模板：`None of the ___ converged to ___ , and each resulted in ___ .`

**I-3｜"分级判定"（fair / less accurate，不给二元）**
> 原文："Figure 22 also indicates that the predictions generated by the AT1 model show fair, though less accurate, agreement with the exact results."（118449 §5.2）
> 模板：`___ shows fair, though less accurate, agreement with ___ .`

### J. 结论段（3 条）

**J-1｜"本文实现了…结论是…我们已公开…"三段并一句**
> 原文："In this work, we implemented a hybrid phase field model … Our results indicate that PINN based approaches have limited applicability in this context, while UNet and FNO models are capable of producing more reasonable predictions. … We have published the dataset and open sourced the code…"（118526 §4）
> 模板：`In this work, we ___ . Our results indicate that ___ , while ___ . We have released ___ .`

**J-2｜"回到目的，不重复摘要"**
> 原文："In this article, we have compared two widely used inverse methods … to explore their accuracy, sensitivity, and viability under multiple scenarios motivated by issues that arise in real calibration studies."（118159 §6）
> 模板：`In this article, we have ___ in order to ___ under ___ .`

**J-3｜"把决定权交回读者/工程师"（避免过度结论）**
> 原文："Therefore, it is up to the engineer to decide if the generally greater accuracy of FEMU warrants the considerably more time-consuming inversion process for their particular application."（118159 §6）
> 模板：`It is therefore up to the ___ to decide whether ___ warrants ___ for their particular application.`

---

## 3. 我们的初稿 vs 标杆：差异清单

> 逐段对照 `results_and_abstract.md`。D 编号在 §4 重写版中被逐条兑现（重写段落里以 `[D#]` 标注）。
> "标杆怎么做"一栏的引文全部可回查；写"四篇均无"的地方表示检索无命中，不是我没找。

| # | 位置 | 我们写的 | 标杆怎么做（原文） | 问题 | 改写建议（整句英文） |
|---|---|---|---|---|---|
| **D1** | 摘要 S2–S3 | "Conformal prediction is typically calibrated at the field level, and it is commonly assumed that field-level coverage transfers to such QoIs. **We show that it does not**, and that the sign of the failure is governed by the functional rather than by resolution." | 四篇的做法句都以固定句式承接缺口：`To address this gap, we introduce…`（118526 Abs S6）/`To balance these trade-offs, we present…`（118089 Abs S2）/`Hence, in this study, we rigorously compare…`（118159 Abs S8） | ① **转折点是一句裸的 "We show that it does not"**，把"场覆盖≠QoI 覆盖"当成本文发现——按 `FINAL_TOPIC §1` 该事实已由 2609.25430 定性给出，属**可被判"重复"的主张**；② 没有 `To address this gap` 式的做法句，读者找不到"这篇交付了什么"；③ 缺口没有"未量化"的落点，"not transfer"是二元的，而我们的真贡献是符号+幅度+宽度代价 | "Whether it does has been argued both ways; how the error is signed, how large it is, and what width it costs has not been measured on one controlled split. We report that measurement with one model, one fit/calibrate/test split and only the calibration target changed." |
| **D2** | 摘要 S4 | 协议塞在括号里："Under a controlled protocol (**identical architecture, disjoint calibration and test sets, 10,000 test samples**), a 95% field-level interval … yields only 58.1% …" | 118526 把规模**单独成句**："This dataset includes three energy decomposition methods, two boundary conditions, and 1,000 random initial crack configurations **for a total of 6,000 simulations**."＋"Each sample contains 100 time steps…"（118526 Abs S7–S8） | 我们的实验规模是本篇最硬的资产（n=10,000、同一 split、只换校准目标），却被降级为修饰语；且"controlled protocol"是自封形容词，不是事实 | "We report that measurement with one model, one fit/calibrate/test split (20,000 and 10,000 points) and only the calibration target changed." |
| **D3** | 摘要整体 | 8 句中 5 句带数字；两处区间（"1.8 to 8.3 times"、"3.0 to 14.8 times"）脱离表格不可读 | **四篇摘要全部不写结果数字**（118526 只写规模 6,000/100；118449、118159、118089 零数字）。118089 的结果句是纯定性的："ICKANs accurately capture nonlinear stress–strain behavior across diverse strain states."（118089 Abs S6） | 摘要读起来像结果表；两处倍数区间在没有 α 上下文时无意义；同时"1.8–8.3"跨两个 α 混报，属口径混淆 | 只留三个硬数（58.1 / 90.2 / 9.0），宽度改成单点对照："Coverage obtained by propagation is paid for in width: the one setting where the propagated interval is 41% narrower than a correct one is the setting that fails." |
| **D4** | 4.3 首句 | "**Table 2 is the core result.** At the nominal field level of 95%, and with a QoI target of 90%:" | 标杆不给表贴"核心"标签，而是先给观察再指图：`There are two main observations from Figs. 2 and 3. First, … Second, …`（118449 §2.1）；`As can be seen from the illustrations, none of the models converged…`（118526 §3.1） | "core result"是编辑口吻，不是科学陈述；且它占据了本该用来复述协议（"as fixed in §4.1"）的位置 | "Table 2 fixes the comparison. Read it row by row: ___ ; read it column by column: ___ ."（见 §4 重写 4.3 首二句） |
| **D5** | 4.5 第 2 段 | "**The first row is the sharpest single statement in the paper**: on the loading-step axis the propagated interval is 41% **narrower** than a correct QoI interval while covering only 58.1% of the time. It is cheap and wrong." | 反直觉结论标杆一律前置到**第一个结果小节**或**引言末段**：118089 "Notably, we demonstrate that …—without them, the method fails."（§1 末段，并在 §4.2 复述）；118449 "contrary to a widespread misplaced belief in the literature"（§2.1，即第一个结果小节） | 全文最反直觉的一条（窄 41% + 覆盖率 58% = "窄而不准"）被埋在**第 5 个结果小节**，且用"sharpest single statement"自评，等于让读者替我们判断重要性 | 把 0.59 那一句搬到 4.3 末尾作为核心结果段的收束，4.5 只留宽度表；自评句删除。句："Narrower is not safer: on the loading-step axis the propagated interval is 41% narrower than a direct one and covers 58.1% of the time." |
| **D6** | 4.1 第 1 句 | "All comparisons use one architecture (3-layer MLP, 784-256-256-*), **one split (fit 40k / calibrate 20k / test 10k, seed 0)**, and one calibration rule…" | 118526 每个基线都跑 5 个种子（"We trained both the FNO and UNet models with five different random seeds." §2.4；PINN "four different seeds each" §3.1），并以 "± 1 Std" 出图（Fig. 9）；118089 也是"train n_e ICKAN models … with different random initializations"（§4.2） | **单种子 + 单 split 与四篇的通行做法不一致**（`journal_spec §8` 把"≥5 种子"列为样本反推的硬门槛）。我们报的是覆盖概率（10,000 点上的频率量），种子只通过"训练出的模型"进入，但审稿人不会替我们推这一步 | 两条路任选：① 真跑 5 种子，写 "Coverage is a frequency estimated on 10,000 held-out points; we repeat the core comparison over five training seeds and report the seed-to-seed range (Table X)." ② 若跑不了，按 118159 §5 的句式入局限："A notable limitation is that one trained model and one split are used; this choice, however, allowed the coverage comparison to isolate the calibration target." **不建议沉默通过** |
| **D7** | 4.1 末 + 表 2 | ±0.6 pp 只写在 4.1 正文，**表 2 的单元格无任何不确定度**，且保留 4 位小数（0.5808 / 0.9914 / 1.0000） | 四篇均无 CI（检索 `±/confidence/standard error/95%` 无命中）；最接近的是 118526 图注 "± 1 Std" 与 Tab 4 的"跨轨迹平均"（`averaged over trajectory windows`）；118449 用容差句 "values within ±5% of those listed in Tables 2 and 3" | 4 位小数 + 无区间 = 假精度；更危险的是表里 **0.9018 与 0.9017** 并排，读者极易读成"有差别" | 表注两句："Note: n = 10,000 per cell; the 95% binomial interval on a 90% rate is ±0.6 pp. Both columns are computed from the same calibration split and the same trained model."＋正文补一句："The two direct calibrations differ by 0.01 pp, i.e. they are the same number." |
| **D8** | 4.1 末 | "Two consequences of the last row are stated up front: differences below about 1 pp are not resolvable, and **we therefore never claim a distinction between 90% and 91% coverage** (that would require 13,500 test samples per group)." | 否定式声明本身是标杆动作（118089 "without them, the method fails"；118159 "we do not report…"），但位置都在**结论被误用的那一节** | 声明位置太早：读者在 4.1 读到它时还没有数字，等于防了个空；真正需要它的是 4.3 的 0.9018/0.9017 | 保留 4.1 的正面版（"differences below 1 pp are not resolved by this design"），在 4.3 表后补否定版："We do not claim a distinction between 90% and 91% coverage anywhere in this paper; separating them would require 13,500 test points per group." |
| **D9** | 4.2 第 2 段 | "This matters for interpretation: any shortfall reported below occurs **while the field intervals are correctly calibrated**, so it cannot be attributed to a mis-specified quantile, a leak, or an under-trained surrogate. **It is a property of the functional.**" | 118159 同型段落收在"排除法 + 强化"："This consistency reinforces the correctness of the gradients computed with the proposed forward and adjoint sensitivity schemes."（§4.1） | 内容完全正确、也是全文最关键的"排除替代解释"段，但**没有点名被排除的解释有几个**（现在三个：分位数错设/泄漏/欠训练），读者不知道这是穷举还是举例 | "Three explanations are excluded by construction: a mis-specified quantile (the empirical level tracks the nominal one to within 0.2 pp at all six levels), leakage between calibration and test, and an under-trained surrogate (the same model is used in both routes)." |
| **D10** | 4.4 末 | "On the spatial axis no such crossing exists … so `kappa` is not identifiable there and **we do not report one**. Reporting a single 'amplification factor' across both axes would therefore be **a category error**; the axes differ in kind, not in degree." | 118159 的空结果句用三重降调："Therefore, **we argue that** both FEMU and VFM **do not appear to be** dramatically sensitive … **in this particular problem**."（§4.6） | "category error" 是强烈的修辞判定，对审稿人不友好；且"no such crossing exists"是数据陈述，"不存在"应降为"未观察到" | "On the spatial axis we do not observe a crossing: coverage never falls below 0.978 even at α = 0.08, so κ is not identifiable there and we do not report it. A single pooling of the two axes would therefore mix two different regimes, not two degrees of the same one." |
| **D11** | 4.6 末段 | "A caveat is required and we state it explicitly: on a one-dimensional monotone axis the two criteria coincide … The divergence above is a property of multi-dimensional, non-monotone fields." | 118449 把同类"必要非充分"放在结论第 2 段、并用 "but not necessarily" 降调（§6）；118089 用行内小标题 "Limitations of symbolic interpretation:"（§4.2） | 内容是全篇最容易被 psi 表问倒的那条限定，写得像补丁（"A caveat is required and we state it explicitly"）；应升级为**有名字的段落** | 用行内小标题："Where the two definitions coincide: on a one-dimensional monotone axis, covering every step is equivalent to covering the maximum, so the two criteria coincide row by row (0.5808 in both). The divergence above is therefore a property of multi-dimensional, non-monotone fields, not of the propagation rule." |
| **D12** | 摘要 S8 | "**Code, tables and scripts are released.**" | 118526："…are publicly available on the Harvard dataverse at (https://…)"＋两个 GitHub 仓库（§5）；118089："The data and codes generated in the current study are freely available at https://github.com/mmc-group/ICKANs/."；118449："Both of these codes, together with the corresponding FE meshes for all nine problems, have been made available on GitHub."（§1） | "released" 无所指：无 URL、无 DOI、无产物清单。CMAME 数据政策是 **Option C 强制**，投递时这句会被要求重写 | "Code, the calibration outputs, and the script that regenerates every number in this paper are archived at [repository] (DOI: [ ])."（投稿前必须填实） |
| **D13** | Highlights H1–H2 | "1. Field-level conformal coverage does not transfer to derived quantities of interest. 2. The sign of the gap is set by the functional, not by field resolution." | 无直接范本（四篇 Highlights 未在预印本中）；但按其摘要口径，**H1 这类"否定既有假设"的句子在 2026 年的文献环境里已不新** | H1 与 D1 同病：把已知事实当卖点，占掉两条中最贵的两条 | "1. A 95% field interval covers peak load 58.1% of the time (target 90%). 2. Same intervals over-cover the spatial maximum by 9.0 points: the sign is set by the functional." |

**优先修的五条**：D1（摘要转折）＞ D5（反直觉前置）＞ D6（种子/单 split）＞ D7（表内不确定度）＞ D12（可得性）。D10/D11 是"审稿人一定会问"的两处措辞，改动成本极低，建议一起改。

---

## 4. 重写版（可直接用）

> 约束：只用任务书清单中的已核验数字；禁用 0.5741 / 2.05 / 2.19 / 0.047 / 21.28 / 83× / 11.10 / 5.99e-4 / 9.01e-3。
> 正文为**可直接粘贴的干净英文**；改动标注另起一行，`[D#]` 指向 §3 差异清单。

### 4.0 Abstract（207 words）

Surrogates in computational mechanics now return whole fields, but design decisions rest on a few functionals of those fields: peak load, peak displacement, mean stress. Conformal prediction is calibrated on the field, and coverage is routinely assumed to pass through to such functionals. Whether it does has been argued both ways; how the error is signed, how large it is, and what width it costs has not been measured on one controlled split. We report that measurement with one model, one fit/calibrate/test split (20,000 and 10,000 points) and only the calibration target changed. On the loading-step axis the induced coverage of the peak is 58.1%, against 90.2% for direct calibration: a 32.1-point deficit. On the spatial axis the same intervals over-cover by 9.0 points. The sign is set by the functional, not by field resolution; the deficit closes only when the field level is tightened to 99.0%. Coverage obtained by propagation is paid for in width: the one setting where the propagated interval is 41% narrower than a correct one is the setting that fails. Because field and simultaneous coverage differ by two orders of magnitude on identical predictions, no coverage figure is interpretable without its level. Code, tables and scripts that regenerate every number are archived.

**句序核对**（10 句，与 §1.6 的标杆四段式一致）：B(25) → 假设(18) → **G(30)** → **A(20)** → **R(20+11)** → 规律(23) → 代价(28) → 定义依赖(22) → V(10)。

**改动标注**：S3 = 显式缺口（D1）｜S4 = 协议独立成句（D2）｜S5–S6 = 数字压到两处（D3）｜S8 = 41% 前置（D5）｜S10 = 可得性留待填仓库（D12）。

**与 v1 的差别**：① 补显式缺口句并把转折从"我们发现了"改为"未被测过"（D1）；② 协议独立成句（D2）；③ 数字从 5 句压到 3 处陈述（D3）；④ 41% 前置（D5）。

### 4.1 Protocol and what is held fixed（保留 v1，仅两处改动）

All comparisons use one architecture (3-layer MLP, 784-256-256-*), one split (fit 40k / calibrate 20k / test 10k, seed 0), and one calibration rule (split conformal with absolute residual score). Field-level intervals are `mu ± q(alpha)`, with `q` the empirical `1-alpha` quantile of held-out absolute residuals; QoI intervals are obtained either by propagating the field interval through the functional (conservative interval arithmetic, `[max_j lo_j, max_j hi_j]`) or by calibrating the QoI residual directly at level `alpha_Q = 0.10`. Both routes use the same calibration split and the same trained model, so the difference between them isolates the effect of the calibration target, not of data or optimisation.

| Item | Setting |
|---|---|
| Field | Mechanical MNIST, 2 x 28 x 28 displacement, step 12 (784 per channel) |
| Scalar series | psi and reaction force, 13 loading steps |
| Split | fit 40k / cal 20k / test 10k |
| Field level | alpha = 0.05 (95%) unless stated; grid over 7 levels, 6 reported |
| QoI level | alpha_Q = 0.10 (90%) |
| Propagation | `[max_j lo_j, max_j hi_j]` (valid max-interval) |
| Test size | n = 10,000 per cell; 95% CI on a 90% rate is ±0.6 pp |

One consequence of the last row is stated up front: **differences below about 1 pp are not resolved by this design.** Where a number is used to exclude an explanation, the margin over 0.6 pp is given.

### 4.2 Field-level calibration is accurate, so the gap is not a calibration artefact

Across six field levels spanning nominal 0.92 to 0.9999, the empirical marginal coverage tracks the nominal value to within 0.2 pp:

| nominal | 0.92 | 0.95 | 0.99 | 0.999 | 0.9995 | 0.9999 |
|---|---|---|---|---|---|---|
| empirical | 0.9202 | 0.9518 | 0.9907 | 0.9991 | 0.9996 | 0.9999 |

Three explanations for any shortfall reported below are therefore excluded by construction: a mis-specified quantile (the empirical level matches the nominal one at every level, worst case 0.18 pp), leakage between calibration and test (the splits are disjoint and fixed), and an under-trained surrogate (the same trained model is used in both routes). What remains is the functional.

### 4.3 The transmission gap changes sign with the functional

Table 2 holds the model, the intervals and the nominal level fixed and varies only what is asked of them; it is the comparison announced in §4.1.

| Functional | Coverage (propagated) | Coverage (direct CP) | Gap (pp) | Verdict |
|---|---:|---:|---:|---|
| max over 13 loading steps (psi) | 0.5808 | 0.9018 | **+32.1** | under-covers |
| max over 784 spatial sites (dispY) | 0.9914 | 0.9017 | −9.0 | over-covers |
| mean over 13 steps (psi) | 1.0000 | 0.8979 | −10.2 | over-covers |
| mean over 784 sites (dispY) | 0.9976 | 0.9061 | −9.2 | over-covers |

*Note:* n = 10,000 per cell; the 95% binomial interval on a 90% rate is ±0.6 pp, so every gap in the fourth column exceeds it by at least 15×. Both columns are computed from the same calibration split and the same trained model.

The two direct calibrations agree to 0.01 pp, i.e. they are the same number. We do not claim a distinction between 90% and 91% coverage anywhere in this paper; separating them would require 13,500 test points per group.

Two features of Table 2 carry the argument. First, the same model, the same field intervals and the same nominal level produce a 32-point deficit on one axis and a 9-point surplus on the other; neither the field resolution (784 versus 13) nor the network explains this, because neither changes between rows. Second, "max" is not a sufficient description of a functional: a maximum taken over a monotone loading series and a maximum taken over a spatially smooth field behave in opposite ways.

The sign is predictable from the shape of the error distribution. Taking `q` as the `1-alpha` quantile of pointwise absolute error, the propagated interval covers the QoI exactly when the QoI error quantile `q_Q(1-alpha_Q)` does not exceed `q`. A functional whose error tail is heavier than the pointwise tail — many units that must be covered jointly — yields under-coverage; one whose error is smoothed along the functional yields over-coverage.

Narrower is not safer: on the loading-step axis the propagated interval is 41% narrower than a direct one (width ratio 0.59) and covers 58.1% of the time. The width accounting is given in §4.5, but the ordering is already visible here — the interval that fails is the one that looks tightest.

### 4.4 Where the crossing exists, it quantifies the required field level

On the loading-step axis the propagated coverage decreases monotonically with alpha and crosses 0.90 between alpha = 1e-2 and 1e-3. Log-linear interpolation places the crossing at `alpha* = 9.6e-3`, hence

- `kappa := ln(1-alpha_Q)/ln(1-alpha*) = 10.9`, the effective number of units that must be covered jointly (first-order approximation `alpha_Q/alpha*` gives the same value to within 5%);
- reaching 90% QoI coverage requires a **99.0% field level**, a 5.2-fold tightening of alpha.

The effective-unit count can be checked independently. `m_eff(alpha) = ln p(alpha)/ln(1-alpha)` is stable across the five non-saturated levels (10.4 to 11.4, range ratio 1.09, 2-SE intervals overlapping; the level with p ≥ 0.999 is excluded as saturated), and `kappa` lies inside that range rather than being calibrated to it.

On the spatial axis we do not observe a crossing: coverage never falls below 0.978 even at alpha = 0.08, so `kappa` is not identifiable there and we do not report one. Pooling the two axes into a single "amplification factor" would therefore mix two regimes rather than average two estimates of one.

### 4.5 Coverage, when achieved, is paid for in width

Attaining the QoI target by propagation is not free. The table compares the propagated width with the width of direct QoI calibration at the same level:

| Functional | width ratio at alpha=0.05 | at alpha=1e-4 |
|---|---:|---:|
| max over steps (psi) | **0.59** | 2.08 |
| max over sites (dispY) | 1.76 | 8.26 |
| mean over steps (psi) | 4.23 | 14.8 |
| mean over sites (dispY) | 2.95 | 13.9 |

Read the first row against the first row of Table 2: the propagated interval is 41% narrower than a correct QoI interval and covers 58.1% of the time — cheap and wrong. The mean-type rows fail the other way: coverage is trivially attained because the interval is 3 to 15 times too wide. A method that reports coverage alone would rank these three settings in the wrong order, and would rank the first row best.

### 4.6 The same predictions support opposite verdicts at different levels

For the displacement field, two coverage criteria evaluated on identical predictions require field levels that differ by more than two orders of magnitude:

| Criterion | alpha needed to reach 90% |
|---|---|
| QoI coverage (propagated) | **already satisfied** at alpha = 0.08 (0.978) |
| Simultaneous coverage (all 784 sites) | **6e-4** |

Nothing about the surrogate changes between these rows; what changes is the question being asked. A bare statement such as "our surrogate attains 90% coverage" therefore carries no information, and the level at which coverage is evaluated must be part of the claim. It also explains why field-level calibration, however accurate, cannot by itself certify a derived quantity.

**Where the two definitions coincide:** on a one-dimensional monotone axis, covering every step is equivalent to covering the maximum, so the two criteria agree row by row (0.5808 in both). The divergence above is a property of multi-dimensional, non-monotone fields, not of the propagation rule.

**本节对差异清单的兑现**：4.1 → D6（种子/单 split 待处理，见 §3）＋ D8（功效声明放前）｜4.2 → D9（排除法点名三项）｜4.3 → D4（去"core result"编辑口吻，改"as announced in §4.1"）＋ D5（0.59 前置为收束句）＋ D7（表注带 ±0.6 pp、同源声明、0.9018/0.9017 同值声明）＋ D8（否定式声明后置）｜4.4 → D10（空结果三重降调）｜4.6 → D11（"Where the two definitions coincide" 行内小标题）。

---

## 5. 全文骨架建议（IMRaD 变体）

> 目标刊：CMAME 优先（10,000–14,000 词）；备用 EwC（9,000–13,000 词）。下表按 **~9,600 词正文** 排（单数据集 + 单模型，宁可短而实）。
> "参考"一栏指明该节的**结构**抄哪篇的哪一节。

| # | 章节标题（建议） | 目标词数 | 必须回答的问题 | 结构参考 |
|---|---|---|---|---|
| — | Abstract | 205 | ①场层覆盖被默认可传递；②传没传、传多少、代价多少从未在同一 split 上量过；③我们量了，只换校准目标；④三个硬数 + 宽度代价；⑤coverage 无层次不可解释 | 118526 Abs 的"B→G→A→S→I"骨架 + 118159 的 `However… Hence…` 转折 |
| 1 | Introduction | 1,300 | 为什么"场层校准还能不能用"在 TACR 之后仍是真问题？（四条理由：探索期不知 QoI／场区间有独立用途／判据是 TACR 的补集／对既有场层方法的审计） | 118526 §1（6 段，11.2%）＋ 118089 §1 的**正面切割段**（对 TACR、2609.25430 逐条说"它不含什么"） |
| 1.1 | （不设子节）Contributions | 内含 | 四条贡献各一句、可检验：符号律／κ 阈值与并集界对照／宽度代价／层次化报告规则 | 118159 §1 末段的 **E1–E6 枚举体**（把 4.2–4.6 提前点名，结果节才能"as announced"） |
| 2 | Theory: when a field guarantee survives a functional | 1,600 | ①max 型/均值型的符号为什么相反（分位数比 R = q_Q/q）；②并集界 κ_UB = α_Q/α 是充分而非必要；③κ 的定义式与闭合关系；④三条护栏（α_Q > α；ℓ 必须由残差估；κ 是估计量） | 118526 §2.1（先建模、再列三种变体）＋ 118089 §2.1 的 **bullet list**（把"一个覆盖声明必须满足的三件事"列成三条） |
| 3 | Protocol, data and statistics | 1,700 | ①数据与切分（40k/20k/10k，seed）；②模型与训练预算（对齐"balanced investment"）；③两条校准路线与传播规则；④α 网格与饱和点剔除阈值；⑤功效（±0.6 pp；3,200/组；13,500/组不可 claim） | 118526 §2.2 的**两张规格表**（Tab 1 参数、Tab 2 仿真规格）＋ 118159 §4.1 "协议即验证"的写法 |
| 4 | Results | 3,300 | 五问，各一小节 550–700 词（即现 4.2–4.6，按 §4 重写版落地） | 118159 §4.2–4.7（E1–E6：一问一小节、一表一图一判定）＋ 118089 §4.2 的行内小标题承载限定 |
| 4.1 | Field coverage is accurate (sanity) | 450 | 排除三种替代解释 | 118159 §4.1 的验证段 |
| 4.2 | The gap changes sign | 800 | 表 2 + 两观察 + 分位数比机制 + 0.59 收束 | 118449 §2.1 的"两点观察"体 |
| 4.3 | The crossing and κ | 700 | α*、κ、m_eff 可识别性、空间轴无交点 | 118159 §4.6 的"空结果三重降调" |
| 4.4 | The price in width | 600 | 宽度比表 + "只报 coverage 会排错序" | 118159 §4.2 的"绝对+相对双给" |
| 4.5 | Two definitions, two verdicts | 650 | 0.08 vs 6e-4 + 单调轴重合的限定 | 118449 §6 的"必要非充分"降调 |
| 5 | How to report a coverage claim | 1,100 | ①决策规则（何时可停在场层：m_eff 小、泛函为积分型）；②与 TACR/2609.25430 的分工（我们给"何时不必付 QoI 校准的代价"）；③**报告清单表**（层次/名义水平/样本量/宽度/是否同时覆盖）；④局限 | 118526 §3.6 "指标必须被论证"的独立节 + 118159 §5 的"局限+换来了什么" |
| 5.1 | Limitations | 250 | 单数据集、单架构、单种子、合成数据、仅 2D | 118159 §5（1 段、95 词、三重降调） |
| 6 | Conclusion | 450 | 回到目的、三条结论、不含新数字 | 118526 §4（407 词、两段） |
| — | Data and code availability | 120 | 仓库 + DOI + 一键复现脚本 + 五个断言的退出码 | 118526 §5（数据托管）+ 118159 Code availability |
| — | Appendix A / B | 不限 | A：α 网格与饱和阈值敏感性；B：GP 基线未收敛的完整日志与内存曲线 | 118526 App（网格研究下沉附录） |

**字数自检**：1300+1600+1700+3300+1100+450+120 ≈ 9,570。若投 CMAME 需凑 10k+，优先扩 §2（理论）与 §5（报告清单），不要扩 §4 的形容词。

**必须落在正文的三张表**：① 协议规格表（§3）；② 核心 4×5 结果表（§4.2，带 ±0.6 pp 表注）；③ 报告清单表（§5）。这三张表决定了"这是一篇可复用的评估基础设施"而不是"一次排名"——对应 `journal_spec §7` 的 EwC 安全区。

---

## 6. 存疑、未能定位与需 team-lead 裁决

| # | 项 | 现状 | 建议 |
|---|---|---|---|
| 1 | 功效数字 | 任务书 "90 vs 91 需 13,500/组"；`FINAL_TOPIC §2.1z` 写 12,800/组 | 二选一后在 §4.1 与表注统一；本文件用 13,500 |
| 2 | κ 有效位 | 任务书 10.9；`FINAL_TOPIC §2.1v` 10.95 | 正文报 10.9，数据表保留 10.95，并在表注注明"κ from `kappa_hat_final`" |
| 3 | 场层次数 | 任务书称"七档"但给 6 值；网格实为 7 点（含 0.06） | 本文件写"六档（网格七点）"，方法节须写明 0.06 未入表的原因 |
| 4 | 118449 摘要长度 | 285 词，超 CMAME 250 上限 | **不要以它为长度范本**，只借它的句序；我们 207 词安全 |
| 5 | CI 报告 | 四篇**均无**比例量的置信区间（全文检索 `±/confidence/standard error/95%` 仅得 118526 图注 "± 1 Std"、118449 材料容差 ±5%） | 我们的 ±0.6 pp 是增量而非惯例，写作时不要说"following established practice" |
| 6 | 种子数 | 四篇：118526 5 种子、118089 n_e 个初始化；我们 1 个 | 见 D6，属"审稿人必问"级，建议补跑或显式入局限 |
| 7 | 118449 §2 的"9 问题×4 现象"矩阵表放在**引言** | 这是把"覆盖矩阵"当贡献展示的做法 | 我们可在 §1 末放一张 "3 层评估 × 4 泛函 × 4 种覆盖定义" 的对照表，替代 v1 的 Figure 1 手绘示意 |
| 8 | Highlights | 四篇预印本未附 Highlights，无范本 | 按 `journal_spec §8`（3–5 条 ≤85 字符）自拟，见 D13 |

---

**一句话交接**：标杆的可迁移内核只有三条——**摘要用固定句式把"缺口→做法"焊死；结果节先协议后数字、一问一小节、一节一表；局限一段 50–100 词且必须交代"这个选择换来了什么"**。我们的初稿结构已经对，差的是摘要的转折点、反直觉结论的位置，以及表内不确定度。
