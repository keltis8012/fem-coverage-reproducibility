# CMAME / Engineering with Computers —— benchmark 类论文投稿规格清单

> 统计对象：`D:\Paper\FEM\data-fem` 下 6 篇 CMAME 2024–2026 PDF（全部为作者预印本版本）。
> 官方要求：2026-11-26 抓取自 Elsevier / Springer 官网页面，引号内为逐字原文。
> 标注约定：**【实测】**= 本机 PDF/Crossref 统计；**【推断】**= 我的判断，非原文。

---

## 0. 一句话结论

| 问题 | 结论 | 性质 |
|---|---|---|
| CMAME 收不收纯 benchmark？ | 收，且样本量不小（117485、117577、118449、118526 均是），但必须以"显著推进计算方法"立论；官方明文"不发表 review/survey" | 实测+原文 |
| EwC 那条红线会不会挡住 benchmark？ | **不会一刀切挡住**，但有条件的：必须输出新知识/新工具，而非"跑一遍成熟方法排名次" | 推断（依据见 §4） |
| 两刊硬性篇幅限制 | 两刊**均无**页数/字数上限；只有摘要词数、Highlights 字符数的硬约束 | 原文 |
| 这类论文的通用门槛 | 代码必须公开（6/6 样本都给了 GitHub），数据集最好托管（2/6 给了 Dataverse/Zenodo） | 实测 |

---

## 1. 样本统计（【实测】本机 PDF + Crossref 正式版题录）

| DOI | 主题 | 预印本页数 | 图 | 表 | 参考文献(正式版) | 正文词数 |
|---|---|---|---|---|---|---|
| 10.1016/j.cma.2025.118526 | ML 代理模型 benchmark（相场断裂） | 35 | 17 | 5 | 134 | 14,306 |
| 10.1016/j.cma.2025.118449 | 9 个 challenge problems（断裂模型） | 33 | 23 | 3 | 86 | 14,767 |
| 10.1016/j.cma.2025.118159 | FEMU vs VFM 标定方法对比 | 44 | 15 | 7 | 58 | 13,602 |
| 10.1016/j.cma.2025.118089 | ICKAN vs EUCLID 对比 | 36 | 13 | 1 | 73 | 9,632 |
| 10.1016/j.cma.2025.118573 | Material Fingerprinting（方法+基准） | 26 | 6 | 2 | 92 | 9,785 |
| 10.1016/j.cma.2025.117914 | 4 种损失平衡方案对比（3 个 PDE） | 16 | 12 | 9 | 76 | 9,754 |
| **中位数 / 区间** | — | **34.5**（16–44） | **14**（6–23） | **4**（1–9） | **79.5**（58–134） | **11,668**（9.6k–14.8k） |

注：CMAME 现采用 article number 制（无连续页码），本地 PDF 为 arXiv 预印本排版，页数不可直接等同于期刊版面；**用"正文词数 + 图表数"做投递度量更可靠**。

## 2. 实验规模拆解（【实测】，摘自正文）

| DOI | 对比方法数 | 数据集/算例数 | 实验组数 | 关键规模数字 |
|---|---|---|---|---|
| 118526 | 3 基线（DRM-PINN / FNO / UNet）+ 3 集成（stacking / soft voting / …） | 1 个新数据集，6 个子类 | 5 个随机种子 × 各类 | **6,000 次仿真**（3 能量分解 × 2 边界条件 × 1000 初始裂纹），每次 100 快照，128×128 + 全分辨率两版 |
| 118449 | 论文不排名次，而是给 9 个问题"及格线" | 9 个经典断裂试验 | 9 组，跨 2 套 FE 代码 | 9 个问题全部在 FEniCSx 与 RACCOON(MOOSE) 双实现，网格全公开 |
| 118159 | 2 方法（FEMU / VFM）× 有限差分 vs 解析灵敏度 | 1 组合成全场数据 | **E1–E6 六组**：精度与耗时、初值敏感性、噪声、3 类模型形式误差 | 3 种模型形式误差（硬化律错设/网格密度不匹配/平面应力假设） |
| 118089 | ICKAN vs EUCLID（含 6 个真值超弹模型） | 1 个公开 DIC 数据集（Thakolkaran 2022） | 6 材料 × 2 噪声档 × 2 指标 | 噪声 σ=1e-4 / 1e-3 两档；训练/验证两个试件 |
| 118573 | 监督 vs 无监督两条路径 + 模式识别 | 5 个基准材料模型 | 5 × 2 噪声档（1% / 5%） | 数据库离线-在线两阶段 |
| 117914 | 4 种方案（LRA / GradNorm / SoftAdapt / ReLoBRaLo） | 3 个 PDE（Burgers / Kirchhoff / Helmholtz） | 正问题 + 反问题 × 多随机种子 | 额外做计算开销 ΔT 表与消融（A/B 两版 LRA） |

**规模下限（【推断】由上述样本反推）**：≥4 个被比较方法（含 1 个自研）、≥3 类测试问题、每问题 ≥2 个难度/噪声档、≥5 随机种子、总量 ≥100 组实验（有仿真预算则 10³ 量级）、≥1 套独立参考解或第二套代码交叉验证。

## 3. 数据/代码可得性（【实测】逐字摘录）

| DOI | 原文 |
|---|---|
| 118526 | "The full resolution and the 128x128 downsampled version of the PFM-Fracture dataset are publicly available on the Harvard dataverse at (https://dataverse.harvard.edu/dataverse/PFM-Fracture…)" + 代码两个仓库（`pfm_dataset`、`pfm_bench`） |
| 118159 | "Code availability — The source code and files needed to generate our numerical results are available at https://github.com/sanjais37/calibr8." |
| 118089 | "Data and code availability — The data and codes generated in the current study are freely available at https://github.com/mmc-group/ICKANs/." |
| 118573 | "Code and data related to this work are publicly available on Zenodo, see Flaschel et al. (2025b), and on GitHub at https://github.com/Material-Fingerprinting/material-fingerprinting-hyperelasticity." |
| 118449 | "Both of these codes, together with the corresponding FE meshes for all nine problems, have been made available on GitHub." |
| 117914 | 引言内给出 `github.com/rbischof/relative_balancing` |

**6/6 均给公开代码仓库；2/6 额外把数据集托管到 Dataverse / Zenodo 并给 DOI。** 对 benchmark 类论文，这是事实上的行业下限，不是加分项。

## 4. 摘要结构（【实测】逐句词数）

| DOI | 总词数 | 背景 | 缺口 | 贡献/规模 | 结果+结论 |
|---|---|---|---|---|---|
| 118526 | 263 | 89 (34%) | 22 (8%) | 92 (35%) | 60 (23%) |
| 118159 | 229 | 94 (41%) | 44 (19%) | 57 (25%) | 34（含关键词，正文几乎无数字结果） |

**模板（【推断】）**：背景 1–2 句（~35%）→ 明确缺口 1 句（~10%，"现有 benchmark 不足以区分方法"）→ 我们做了什么 + **规模硬数字**（~35%，如 6000 次仿真/9 个问题/4 种方法）→ 结论 1–2 句（~20%）。注意 CMAME 摘要上限 250 词，118526 的 263 词预印本版投稿前需删。

---

## 5. CMAME 官方规格（逐字）

- 定位："*CMAME* publishes original papers at the forefront of modern research describing significant developments of computational methods in solving problems of applied mechanics and engineering."
- **明确不收综述**："***CMAME* does not publish review or survey papers.**"
- 摘要："a concise and factual abstract that does not exceed 250 words."
- Highlights（"encouraged"，非强制）："3 to 5 bullet points, each a maximum of 85 characters, including spaces."
- 图形摘要："You are encouraged to provide a graphical abstract"，≥1328 px 宽、13 cm 宽可读。
- 数据政策 **Option C（强制）**："Deposit your research data in a relevant data repository. Provide a link to the dataset during the submission process. If sharing your research data isn't possible, make a statement explaining why…"
- 篇幅：**官网无任何页数/字数上限**。
- 评审：single anonymized，通常 ≥1 位审稿人。
- 反证案例：117577 "A survey on multi-fidelity surrogates…: Unified framework and benchmark"（2025, 91 refs）以"统一框架+benchmark"包装后仍被接收 —— 说明"benchmark 外壳 + 框架性贡献"可绕开禁综述条款（【推断】）。

## 6. Engineering with Computers 官方规格（逐字）

- Aims & scope 全文关键句："*Engineering with Computers* is an international journal for simulation-based engineering. It publishes original papers and authoritative state-of-the-art reviews on the technologies supporting simulation-based engineering. The journal welcomes novel cutting-edge research and algorithm-based software development with broad impact, **encouraging submissions that make codes available**. **Manuscripts focusing on application of established methods, algorithms and workflows, especially manuscripts reporting results of running commercial software packages, are not encouraged.**"
- 注意：EwC **收** "authoritative state-of-the-art reviews"（与 CMAME 相反）。
- 摘要："Please provide an abstract of 150 to 250 words."；关键词 4–6 个。
- Highlights："three short bullet points (maximum of 120 characters each)"。
- 图表：无数量上限，仅尺寸规定（84 mm 双栏 / 174 mm 单栏，高 ≤234 mm）。
- 数据：原创研究**必须**有 Data Availability Statement；"Sharing of all relevant research data is strongly encouraged"。
- 期刊指标：IF 4.1 (2025)；**投稿到首次决定中位数 7 天**——桌拒极快，scope 不合是主要死因。
- 已发表文章类型标签实测为 "Original Article"。

## 7. 关键判断：纯 benchmark 会不会被 EwC 红线挡住？

**结论：不会自动挡住，但"只排名次"的写法会被挡；需要把贡献从"评估"升级为"可复用的评估基础设施或新判据"。**

依据（【实测】已发表案例）：

| 案例 | 年份/卷页 | 形态 | 与红线的距离 |
|---|---|---|---|
| 10.1007/s00366-026-02375-5 "Assessment of physics-informed neural networks for beam bending problems" | 2026, Vol 42 art 138, Original Article, **20 图**，Data availability: "No datasets were generated or analysed during the current study." | 纯评估、无新数据、无新算法 | 极近——仍在 EwC 发表 |
| 10.1007/s00366-021-01588-0 "Comparing multi-index stochastic collocation and multi-fidelity stochastic radial basis functions for forward UQ of ship resistance" | 2022, 2209–2237（29 页, 56 refs） | **UQ 方法对比**，与本项目最同构 | 近——EwC 已收 |
| 10.1007/s00366-024-02071-2 "A comparative study of several classes of meshfree methods for the Helmholtz equation" | 2024, 4077–4096（20 页, 101 refs） | 多方法系统对比 | 中 |
| 10.1007/s00366-026-02397-z "FEM-Bench: a structured scientific reasoning benchmark for evaluating code-generating LLMs" | 2026, 79 refs | 纯 benchmark 数据集 | 中 |

【推断】editor 实际执行的判据不是"有没有新算法"，而是"是否只是把成熟方法套到一个新问题上"。因此：
1. **安全区**：交付开放 benchmark 套件（数据+脚本+统一接口）→ 命中 "encouraging submissions that make codes available" 与 "algorithm-based software development"。
2. **安全区**：提出评估判据/误差分解/代价-精度 Pareto 等**新诊断维度**，让结论具有可迁移性。
3. **危险区**：标题与摘要以 "application of …" / "case study of … on a … problem" 为主语，结果只有排名表 —— 正撞 "application of established methods" 原文措辞。
4. **绝对禁区**：以商业软件（Abaqus/ANSYS）跑批为主要内容 —— 原文点名 "especially manuscripts reporting results of running commercial software packages"。

## 8. 投稿规格清单（可直接照写）

| 维度 | CMAME 目标值 | EwC 目标值 | 依据 |
|---|---|---|---|
| 正文词数 | 10,000–14,000（不含参考文献） | 9,000–13,000 | 样本 9.6k–14.8k |
| 图 | 14–20 | 12–20 | 样本 6–23，中位 14；EwC 案例 20 图 |
| 表 | 4–8 | 3–6 | 样本 1–9，中位 4 |
| 参考文献 | 80–130 | 50–100 | 样本 58–134 |
| 摘要 | ≤250 词（硬） | 150–250 词（硬） | 官网 |
| Highlights | 3–5 条，每条 ≤85 字符 | 3 条，每条 ≤120 字符 | 官网 |
| 被比较方法 | ≥4（含自研基线） | 同 | 样本反推 |
| 测试问题 | ≥3 类，各 ≥2 难度档 | 同 | 样本反推 |
| 随机性控制 | ≥5 种子，报均值±标准差 | 同 | 样本反推 |
| 必交材料 | 代码仓库（含一键复现脚本）+ 数据 DOI（Zenodo/Dataverse）+ Data Availability（Option C 强制） | 代码仓库 + Data Availability Statement（强制） | 官网+6/6 样本 |
| 建议附加 | Graphical abstract（1328 px）、统一结果表（方法×问题矩阵） | 无需 | 官网 |

## 9. 常见桌拒/一审被拒原因（【推断】，按样本反推的审稿关注点）

1. **scope 措辞踩线**：摘要主语是"我们把这个成熟方法用到新算例上"，而非"我们建立了可复用的评估基准/新判据"（EwC 主要死因，7 天内出结果）。
2. **baseline 是稻草人**：只跟"out-of-the-box"默认超参比，未做调参预算对齐。118526 明确写了"balanced investment in baseline model selection"来防守这一点，值得抄。
3. **无统计显著性**：单次运行、无种子、无误差棒——对比类论文几乎必被要求补。
4. **数据/代码不可得**：CMAME Option C 是强制条款；benchmark 论文不给代码等于自证不可复现。
5. **结论只有排名**：缺"什么时候该用哪个方法"的判据（成本、维度、光滑性、噪声水平的适用边界）。
6. **指标定义不透明**：118526 专门写了 "A Note on Performance Metrics" 一节，说明指标选择本身要被论证。
7. **CMAME 特有**：如果写成"综述式罗列"，触发 "does not publish review or survey papers"。

## 10. 事实 / 推断分界

- **事实**：§1、§2、§3 表格全部数字；§5、§6 引号内文字；§7 案例的年份、卷页、图数、Data availability 原文；EwC 7 天中位数、IF 4.1。
- **推断**：§2 的"规模下限"、§4 摘要模板、§7 的红线解读与三档风险划分、§8 的目标值区间、§9 全部条目。
- **局限**：本地 PDF 均为预印本排版，页数偏大；Crossref 无页码字段故无法给期刊版面页数；EwC 未取到官方 "Article types" 清单页，仅从文章页读到 "Original Article" 标签。
