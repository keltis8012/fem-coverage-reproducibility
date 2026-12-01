# 标杆核验与对标差距（Part A）

**Owner:** benchmark-verifier ｜ **Date:** 2026-12-01 ｜ **Scope:** 核验 `05_manuscript/audit/comprehensive_peer_benchmark_evaluation.md` 中关于 5 篇 CMAME 标杆论文（118526 / 118159 / 118449 / 117790 / 119228）与目标稿的全部事实性论断，评估六维评分的公允性，并补充审计遗漏的系统性差异。

---

## 0. 结论摘要（一页版）

1. **文献题录全部为真**：5 篇标杆的 DOI、题名、作者、期刊、卷号、article number、出版年月均与 Crossref 记录一致（§1）。5 篇的 `reference-count` 与 `is-referenced-by-count` 也一并核实。
2. **图数、表数、摘要词数、代码/数据可得性：审计正确。** 图 17/15/23/12/9、表 5/7/3/3/2、摘要 265/195/287/149/234 词，与抽取文本逐一相符（§2）。
3. **页数：审计的"正文页数"实为"至结论结束的正文页数"（不含参考文献与附录），但目标稿用了 40 页全 PDF 页数。** 同一张表混用两种定义，目标稿因此显得比实际长 1.4–1.9 倍。按同一定义，目标稿正文约 30–31 页，标杆 21–33 页（中位 24），差距远小于表面值（§2、§3）。
4. **Introduction 词数：审计系统性地错了一倍。** 审计填 700/620/560/640/700，抽取文本实测为 **1350/1365/1193/1283/1224** 词（中位 1283）。审计自己的 `_arch.json` 记录 118526/118159/118449 的 Introduction 分别为 1313/1360/1007 词，与其报告表格自相矛盾。因此"目标稿 Introduction 是标杆 2–2.5 倍"**不成立**：目标稿实测 1415–1462 词，仅比标杆中位长 **9%–14%**（§3、§5）。
5. **六维评分 39/60 的复核结论：总分大致公允（±2–3 分），但两条打分理由不成立。** Clarity 8 的支撑事实（Introduction 超长 2–2.5 倍）是错的；Methodological rigor 7 对"10-epoch 主模型 + 未统一随机流 + 两实现差 3 pp"偏宽。独立复评分 36–38 分，仍落在 Major Revision 带（36–44），总判定不变（§4）。
6. **审计遗漏了 4 项最大的系统性差距**（§5）：
   - **参考文献 36 条 vs 标杆 58–134 条（中位 74，六篇样本中位 81）**，差距 >2 倍；审计通篇未提参考文献数量。
   - **图 10 幅 vs 标杆 9–23 幅（中位 15）**，目标稿低于中位数，审计却说"相对 B3 的 23 图、B1 的 17 图并不弱"。
   - **实验规模与方法数量**：目标稿 1 个代理架构 + 1 个控制架构、1 个数据集；B1 3 基线 + 3 集成 + 6,000 次仿真，B3 9 个挑战问题 × 2 套 FE 代码，B2 六组受控实验；对标样本的"≥4 个被比较方法"是事实门槛。
   - **同行论文已被引用 12–49 次（Crossref 4–37，OpenAlex 19–49）**，目标稿未发表（0）。
7. **brief 有两处数字需要更正**（§6）：P7 的"参考文献中位 79.5"在 journal_spec 自己的 6 行表里算出来是 **81**（8 行 CSV 为 82，5 篇标杆为 74）；P9 的"标杆 Introduction 560–700 词"实测应为 **1193–1365 词（中位 1283）**。v3 把 Introduction 压到 750–900 词属于主动压缩而非"回到标杆水平"，建议改为 900–1200 词 + 独立 Related Work 350–450 词。
8. **v2 的 36 条参考文献全部存在、无编造、无错误 DOI**；4 个"可疑"arXiv 编号（2608.28515 / 2606.09923 / 2610.02487 / 2609.25430）经 arXiv API 逐一确认存在且题名作者吻合。详见 `v3/refs_verified.md` §2。

---

## 1. 核验对象与方法

**数据源（只读）：**

| 文件 | 说明 |
|---|---|
| `05_manuscript/audit/comprehensive_peer_benchmark_evaluation.md` | 被核验的外部审计报告（212 行，六维评分 39/60） |
| `05_manuscript/audit/_pdf_extract5/{118526,118159,118449,117790,119228,TARGET}/full.md` | 6 份 PDF 抽取文本（74–149 KB，含 `<!-- Page N -->` 页标记） |
| `05_manuscript/audit/_pdf_extract5/*/extract.log` | 抽取日志（记录被省略的图片数） |
| `05_manuscript/audit/_arch.json` + `arch_stats.py` | 审计自己的分节词数统计结果（关键内部证据） |
| `05_manuscript/journal_spec.md`、`benchmark_paper_stats.csv` | 6/8 篇 CMAME 样本的图表、页数、参考文献数 |
| `05_manuscript/Latex/manuscript.tex` | 目标稿源文件（688 行，36 条 `\bibitem`） |
| `pdfs_ext/` | 73 篇 CMAME PDF（文件名即 DOI） |

**方法：**

| 代号 | 方法 | 命令/URL |
|---|---|---|
| M1 | PDF 抽取文本结构解析（页标记、图/表 caption 编号、摘要/引言分节、参考文献编号、关键词计数） | `node`/Python 读 `full.md`；结果落盘 `audit_v3/benchmark/extract_stats.json`、`extract_stats2.json` |
| M2 | Crossref 单 DOI 查询（题名/作者/卷/页/年/参考文献数/被引数） | `https://api.crossref.org/works/<DOI>` |
| M3 | Crossref 题名检索核对（v2 参考文献） | `https://api.crossref.org/works?query.bibliographic=...` |
| M4 | arXiv API 编号核验 | `https://export.arxiv.org/api/query?id_list=<ID>` |
| M5 | GitHub API 仓库存在性与规模 | `https://api.github.com/repos/keltis8012/fem-coverage-reproducibility` |
| M6 | 目标稿源文件解析 | 读 `manuscript.tex`（fig/table 环境、abstract、Introduction、\bibitem 计数） |

核验日期：2026-12-01。所有中间数据落盘于 `05_manuscript/audit_v3/benchmark/`。

---

## 2. 题录与结构：审计论断 vs 实测（PASS/FAIL/PARTIAL）

### 2.1 题录（Crossref，M2）

| 编号 | DOI | 题名（核对） | 期刊 | 卷 | 页/文号 | Crossref 出版 | 参考文献数 | 被引（Crossref / OpenAlex） |
|---|---|---|---|---|---|---:|---:|---|
| B1 | 10.1016/j.cma.2025.118526 | Towards robust surrogate models: Benchmarking machine learning approaches to expediting phase field simulations of brittle fracture | CMAME | 449 | 118526 | 2026-02 | 134 | 15 / 23 |
| B2 | 10.1016/j.cma.2025.118159 | A comparative study of calibration techniques for finite strain elastoplasticity: Numerically-exact sensitivities for FEMU and VFM | CMAME | 444 | 118159 | 2025-09 | 58 | 14 / 22 |
| B3 | 10.1016/j.cma.2025.118449 | Nine circles of elastic brittle fracture: A series of challenge problems to assess fracture models | CMAME | 448 | 118449 | 2026-01 | 86 | 12 / 22 |
| B4 | 10.1016/j.cma.2025.117790 | Gaussian process regression + deep neural network autoencoder for probabilistic surrogate modeling in nonlinear mechanics of solids | CMAME | 437 | 117790 | 2025-03 | 68 | 37 / 49 |
| B5 | 10.1016/j.cma.2026.119228 | Variationally correct operator learning: Reduced basis neural operator with a posteriori error estimation | CMAME | 461 | 119228 | 2026-11 | 74 | 4 / 19 |
| 目标 | 未发表 | Pooled constant-width field coverage does not transmit to peak quantities of finite-element surrogates | — | — | — | — | 36（v2） | 0 |

**判定：PASS。** 审计与 brief 引用的 5 篇均存在，作者（Hamdi & Lejeune；Kumar, Seidl, Granzow, Yang, Fuhg；Kamarei, Zeng, Dolbow, Lopez-Pamies；Deshpande, Rappel, Hobbs, Bordas, Lengiewicz；Qiu, Dahmen, Chen）与题名一致。

### 2.2 结构指标（M1 抽取文本；页数为 PDF 实测）

| 指标 | 目标稿 | B1 118526 | B2 118159 | B3 118449 | B4 117790 | B5 119228 | 审计值 | 判定 |
|---|---:|---:|---:|---:|---:|---:|---|---|
| PDF 总页数 | 40 | 35 | 44 | 33 | 28 | 50 | 目标 40；标杆 ~23/~34/~25/~22/~31 | **PARTIAL**（见 2.3） |
| 正文页（第 1 页至结论结束） | 30–31 | 22 | 33 | 24 | 21 | 30–31 | 同上（目标用了全 PDF 40） | **PARTIAL** |
| 图数 | 10 | 17 | 15 | 23 | 12 | 9 | 10 / ~17 / ~15 / 23 / ~12 / 9 | **PASS** |
| 主表数 | 4（+4 补充表 S1–S4） | 5 | 7 | 3 | 3 | 2 | 4+4 / 5 / 7 / 3 / 3 / 2 | **PASS** |
| 摘要词数 | 201 | 265 | 195 | 287 | 149 | 234 | 201 / 263 / 196 / 285 / 149 / 234 | **PASS**（B1 差 2 词） |
| Introduction 词数（prose 词） | 1415–1462 | 1350 | 1365 | 1193 | 1283 | 1224 | ~1432 / ~700 / ~620 / ~560 / ~640 / ~700 | **目标 PASS；标杆 FAIL** |
| 正文 prose 词数 | 12,770 | 11,361 | 12,004 | 12,784 | 8,244 | 15,445 | 未报告 | 遗漏 |
| 参考文献数（正式版，Crossref） | 36 | 134 | 58 | 86 | 68 | 74 | 未报告 | 遗漏（最大差距） |
| 参考文献数（预印本抽取，编号上限/段落数） | 36 | 132 | 51 | 86 | 68 | 63 | — | 预印本 < 正式版，属正常 |
| 代码/数据 | 公共仓库（论文仍为占位符） | GitHub + Harvard Dataverse | GitHub | GitHub（FEniCSx + RACCOON 网格） | GitHub | 未见链接 | 与审计一致 | **PASS** |

### 2.3 页数：审计用错定义（关键发现）

- 抽取文本中参考文献起始页：B1 p29、B2 p40、B3 p29、B4 p23、B5 p31；结论起始页：B1 p22、B2 p33、B3 p24（Final comments）、B4 p21、B5 p31。
- 审计填写的"正文页数"= 结论页 + 1：B1 23、B2 34、B3 25、B4 22、B5 31，**全部吻合"至结论结束"的定义**。
- 但目标稿一栏填的是 **40 页全 PDF**（目标稿结论结束于 p30、附录 p32 起、参考文献 p36 起）。
- 结论：审计的页数比较**混用了两种口径**，目标稿被系统性放大约 1.3–1.5 倍。若统一为"至结论结束"：目标 30–31 页 vs 标杆 21–33 页（中位 24），目标稿只比中位长 25%，远不是表格暗示的 1.7 倍。

### 2.4 摘要/引言词数的可复现核对

| 论文 | 审计摘要 | 实测摘要 | 判定 | 审计 Intro | 实测 Intro（prose） | 审计自带 `_arch.json` | 判定 |
|---|---:|---:|---|---:|---:|---:|---|
| B1 118526 | 263 | 265 | PASS | ~700 | 1,350 | **1,313** | **FAIL** |
| B2 118159 | 196 | 195 | PASS | ~620 | 1,365 | **1,360** | **FAIL** |
| B3 118449 | 285 | 287 | PASS | ~560 | 1,193 | **1,007** | **FAIL** |
| B4 117790 | 149 | 149 | PASS | ~640 | 1,283 | 无 | **FAIL** |
| B5 119228 | 234 | 234 | PASS | ~700 | 1,224 | 无 | **FAIL** |
| 目标稿 | 201 | 201（tex 精确计数） | PASS | ~1432 | 1,415–1,462 | — | PASS（±2%） |

> 说明：目标稿 Introduction 的 tex 词数按两种口径为 1,415（仅字母词）/1,462（含数字），审计 1,432 落在区间内，判 PASS。

---

## 3. 审计论断逐条核验表

| # | 审计原文（位置） | 核实结果 | 证据 | 判定 |
|---|---|---|---|---|
| 1 | "`pdfs_ext` 实际含 73 篇论文"（§1） | 73 个 PDF，文件名均为 `10.1016/j.cma.*` | `Get-ChildItem pdfs_ext -File` = 73 | **PASS** |
| 2 | "B1 选择理由：Mechanical MNIST 谱系、MLP/FNO/UNet 基线、多 seed"（§1） | 文中明确延伸 Mechanical MNIST `[34]`；基线为 DRM-PINN/FNO/UNet + 集成；5 个随机种子 | 118526 摘要 + 正文 "five different random seeds" | **PASS**（"MLP"应为 PINN，措辞小瑕） |
| 3 | "B2：校准技术比较、精确灵敏度、受控单因素实验"（§1） | 题名含 "Numerically-exact sensitivities for FEMU and VFM"；E1–E6 六组受控研究 | 118159 题名；正文 "E1–E6"×14 处 | **PASS** |
| 4 | "B3：挑战问题/构念效度/证伪式验证"（§1） | 九个 challenge problems + Table 1 分类矩阵；FEniCSx/RACCOON 双实现 | 118449 摘要 + §2–5 | **PASS** |
| 5 | "B4：高维场代理的概率 UQ、全场与工程判据张力"（§1） | GP + AE 概率代理；"maximum nodal displacements…exceed acceptable engineering thresholds" | 117790 摘要 + 结论 | **PASS** |
| 6 | "B5：形式理论、误差分解、可计算界"（§1） | "a posteriori error estimation"；正文 theorem 出现 24 次、lemma 9、proof 13、proposition 4 | 119228 抽取文本关键词计数 | **PASS** |
| 7 | "5 篇标杆构造性贡献：数据集/基准、精确梯度与比较、九挑战问题、GP+AE 框架、变分理论/误差界"（§3、§5.2） | 与摘要一一对应 | §2.1 + 各摘要 | **PASS** |
| 8 | "图数 ~17 / ~15 / 23 / ~12 / 9"（§3） | 17 / 15 / 23 / 12 / 9（caption 编号） | M1 | **PASS** |
| 9 | "表数 5 / 7 / 3 / 3 / 2"（§3） | 5 / 7 / 3 / 3 / 2 | M1 | **PASS** |
| 10 | "摘要 263 / 196 / 285 / 149 / 234"（§3） | 265 / 195 / 287 / 149 / 234（±2 词） | M1 | **PASS** |
| 11 | "Introduction ~700 / ~620 / ~560 / ~640 / ~700"（§3） | 1,350 / 1,365 / 1,193 / 1,283 / 1,224 | M1 + `_arch.json` | **FAIL** |
| 12 | "正文页数 ~23+附录 / ~34+附录 / ~25+附录 / ~22 / ~31"（§3） | 结论页+1 = 23/34/25/22/31 成立，但定义与目标稿的 40 页不可比 | M1 页标记 | **PARTIAL** |
| 13 | "统计报告：六篇最强，其余中/中/弱/中/中"（§3） | 关键词指数（bootstrap/CI/标准差/seed/±/二项）：目标 bootstrap 7、seeds 76、± 19、CI 2；B1 seeds 30、± 3；B2/B3/B4/B5 基本无 | M1 关键词计数 | **PASS**（排名正确；B2/B5 标"中"偏宽，宜为"弱"） |
| 14 | "理论形式化：中低/低/中/低/中/高"（§3） | 目标 4 个命题 3 个证明；B5 theorem 24/lemma 9/proof 13；B1/B3 无定理；B2/B4 无定理仅有推导 | M1 关键词计数 | **PARTIAL**（B2/B4 标"中"偏宽） |
| 15 | "代码/数据可得性：Dataverse+GitHub / GitHub / GitHub 网格 / GitHub / 未见链接"（§3） | B1 同时给 Dataverse 与 2 个 GitHub 仓库；B2/B3/B4 各给 GitHub；B5 全文无 github/zenodo/dataverse 链接 | grep 抽取文本 | **PASS** |
| 16 | "论文仍写占位符 `[REPOSITORY URL TO BE INSERTED]` / `[DOI TO BE INSERTED]`"（§5.5） | tex 第 559 行确有占位符 | 读 manuscript.tex | **PASS** |
| 17 | "实际公开仓库已推送到 github.com/keltis8012/fem-coverage-reproducibility"（§5.5） | GitHub API：public，created 2026-11-27，pushed 2026-11-27，size 491,377 KB，description 与 FEM coverage 复现一致 | `api.github.com/repos/keltis8012/fem-coverage-reproducibility` | **PASS** |
| 18 | "目标稿 40 页、10 图、22 panel、4 主表+4 补充表"（抬头） | 40 页、10 图、4+4 表成立；图内 `(a)` 式 panel 标签 21 个（解析口径 21–23），22 无法精确复现 | M1 + tex caption | **PARTIAL** |
| 19 | "Introduction 约 1432 词，是标杆 2–2.5 倍"（§6.1） | 目标 1,415–1,462（PASS）；但标杆实测 1,193–1,365，目标仅为标杆中位的 1.09–1.14 倍 | M1 | **FAIL**（倍数结论） |
| 20 | "10 图/22 panel 规模合理；相对 B3 的 23 图、B1 的 17 图并不弱"（§6.2） | 同岗位中位 15 图（5 篇）/14 图（6 篇），10 图低于中位数 | §2.2 | **PARTIAL**（"并不弱"无依据） |
| 21 | "五篇标杆均未达到同等细致度"（§3 统计报告） | 5 篇中 0 篇报告 bootstrap/CI/Clopper；B1 仅 5 种子 | M1 | **PASS** |
| 22 | "六篇中最克制、最可审计"（§2 Clarity） | 属主观判断；但 Introduction 为六篇最长（1,415–1,462 vs 中位 1,283），Conclusion 数字重复确存在 | tex 分析 | **PARTIAL**（主观，且被 §6.1 夸大） |
| 23 | 未提及：5 篇标杆参考文献数 | Crossref：134/58/86/68/74，中位 74；目标 36 | M2 | **遗漏** |
| 24 | 未提及：5 篇标杆被引数 | Crossref 4–37；OpenAlex 19–49（截至 2026-12-01） | M2 | **遗漏** |
| 25 | 未提及：目标稿正文词数 | 12,770 prose 词，落在标杆 8,244–15,445 区间内（中位 12,004），非短板 | M1 | **遗漏（有利于目标稿）** |
| 26 | 未提及：被比较方法数/数据集数/实验规模 | 目标 1 架构 + 1 控制；B1 3 基线+3 集成、6,000 仿真；B2 六组；B3 9 问题×2 代码；B5 多基线 | 摘要 + journal_spec §2 | **遗漏** |

---

## 4. 六维评分公允性评估

**审计评分：** 5（Novelty）+ 6（Significance）+ 7（Methodological rigor）+ 7（Statistical rigor）+ 8（Clarity）+ 6（Reproducibility）= **39/60**，参照带"36–44 大修"。复评如下：

| 维度 | 审计 | 复核 | 依据 | 结论 |
|---|---:|---:|---|---|
| Novelty | 5 | 5 | "覆盖只作用于被评分对象"是 conformal 教科书性质；v2 的新意是 gap/κ 的受控量化与报告清单，属测量+规范 | **公允**（若无 v3 的双边界理论，5 分甚至偏宽） |
| Significance | 6 | 6 | 对 UQ 声明规范有实践价值；但单一数据集、单一主架构、无新方法/新数据集，读者面窄 | **公允** |
| Methodological rigor | 7 | 6 | 单因素识别设计强（+1），但主模型仅 10 epoch、无验证集早停、无调参，两实现差 3 pp、随机流未统一（-2）；U-Net 复现部分缓解欠训练质疑 | **高估 1 分** |
| Statistical rigor | 7 | 7 | n=10,000、5 seeds、二项分辨率、bootstrap、五折 Darcy；缺 α*/κ 的 test-point CI 与多重比较校正（-1）；但 5 篇标杆几乎无统计报告（相对优势明显） | **公允** |
| Clarity | 8 | 7 | 结构清楚、可审计；但 Introduction 为六篇最长（+9–14%，非审计所称 2–2.5 倍）、Conclusion 数字重复三次、caveat 分散（-1） | **略高估 1 分；打分理由的事实前提错误** |
| Reproducibility | 6 | 6 | 仓库真实存在且 491 MB 已推送；但论文占位符未填、随机流未统一、跨实现 3 pp 波动；无自建数据 DOI（-1 至 5 亦合理） | **公允**（条件于 v3 修好占位符与随机流） |
| **合计** | **39** | **37**（区间 36–38） | — | **总分大致公允（±2–3），Major Revision 判定不变；不存在系统性抬高** |

**关键判断：**
- 39/60 的**总分和 Major Revision 结论**可以接受；但其中 Clarity=8 的论证建立在一个事实错误上（Introduction 长度），Methodological rigor=7 与审计自己列出的"10-epoch 主模型、3 pp 实现波动、随机流未统一"不相容。若把这两项各降 1 分，总分为 37，仍在大修带内，因此**修订优先级不应因评分差异改变**。
- 审计的"统计报告六篇最强"在事实层面成立；但它没有说明 5 篇标杆中 B2/B3 是确定性比较、B5 是理论论文，"统计报告弱"不等于"统计严谨性差"。v3 引用这个对比时应写成"among these six papers only the present one reports sampling-level uncertainty; the comparison papers are deterministic or theoretical"，避免贬低标杆。
- 审计遗漏了"参考数/图数/被引数"三项最容易量化、也最不利于目标稿的系统差异（§5），使 39/60 的打分在"系统定位"上偏软。

---

## 5. 审计遗漏的系统性差异（补充对标）

| 维度 | 目标稿 v2 | B1 | B2 | B3 | B4 | B5 | 标杆中位 | 审计是否提及 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 参考文献（Crossref） | **36** | 134 | 58 | 86 | 68 | 74 | **74**（六篇样本 81） | **否（遗漏）** |
| 图数 | **10** | 17 | 15 | 23 | 12 | 9 | **15** | 部分（说"并不弱"） |
| 主表数 | 4（+4 S） | 5 | 7 | 3 | 3 | 2 | 4 | 是 |
| 正文 prose 词数 | 12,770 | 11,361 | 12,004 | 12,784 | 8,244 | 15,445 | 12,004 | **否（遗漏，且对目标有利）** |
| 正文页（至结论） | 30–31 | 22 | 33 | 24 | 21 | 30–31 | 24 | 否（且混用口径） |
| 被比较方法数 | 1 主架构 + 1 控制 | 3 基线 + 3 集成 | 2 方法 × 2 灵敏度 | 9 挑战问题 × 2 代码 | GP+AE vs 参考 FE | RBNO vs FNO/PCA-Net | ≥4（journal_spec 推断下限） | 否 |
| 自带数据集 | 0（用 Mechanical MNIST） | 1（PFM-Fracture，6,000 仿真，Dataverse） | 0 | 9 挑战问题 + 网格 | 0（2 个算例） | 0（3 个 PDE 基准） | — | 否 |
| 随机种子 | 5 | 5（PINN 集成 4） | 0（确定性） | 0（确定性） | 0（GP 解析不确定性） | 0（理论） | — | 部分 |
| 被引数（Crossref/OpenAlex） | 0（未发表） | 15 / 23 | 14 / 22 | 12 / 22 | 37 / 49 | 4 / 19 | — | **否（遗漏）** |
| 理论形式化 | 4 命题 / 3 证明 | 0 | 0（推导为主） | 0 | 0 | 24 theorem / 13 proof | — | 部分（列低/中/高但未量化） |

**补充结论：**
1. 目标稿真正短板是**参考文献（36 vs 74–81）与方法/实验规模**，而不是审计反复强调的 Introduction 长度。
2. 目标稿的正文词数、摘要长度、表格数量都落在标杆区间内；图数低于中位但差距（10 vs 14–15）小于审计描述的"规模合理"暗示的方向。
3. 目标稿用 v2 的 36 条文献支撑 12k 词正文，引用密度约 2.8 条/千词；标杆为 4.5–17 条/千词（134/11.4k、58/12.0k、86/12.8k、68/8.2k、74/15.4k）。v3 扩到 80–130 条后密度约 6–10 条/千词，回到标杆区间。

---

## 6. 对 REVISION_BRIEF 的更正（P7 / P9）

| brief 位置 | 原文 | 核实 | 建议更正 |
|---|---|---|---|
| §3 P7 | "journal_spec 实测 CMAME 同类论文中位 **79.5**（区间 58–134）" | journal_spec §1 的 6 行样本为 134/86/58/73/92/76，中位 = **81**；`benchmark_paper_stats.csv` 8 行 CMAME 样本中位 = **82**；5 篇标杆中位 = **74**。79.5 无法由任一口径复现 | 写 "58–134（中位 81；五篇基准 74）" |
| §3 P9 | "Introduction ~1432 词（标杆 **560–700**）" | 标杆实测 1,193–1,365 词，中位 **1,283**；目标 1,415–1,462，仅长 9–14% | 目标 Introduction 压到 750–900 词是**主动压缩**（可保留，但不要写成"回到标杆水平"）；建议 900–1,200 词 + 独立 Related Work 350–450 词，总长 1,250–1,650 词与标杆可比 |
| §3 P8 | "v2：10 图 / 4 主表 + 4 补表；标杆中位 **14 图 / 4 表**" | 14 图为 6 篇样本中位，正确；5 篇基准中位 15。表格：主表 4 与中位 4 持平，加补充表后目标稿有 8 个 | 保留但注明"五篇基准图数中位 15"；v3 目标 13–16 图合理 |
| — | 审计未提参考文献数量 | 见 §5 | v3 应以 80–130 条为目标（与标杆 58–134 一致） |

---

## 7. 对 v3 正文的具体建议（可直接使用的英文句子/表）

1. **对标定位句（Introduction 或 Discussion 末段）：**
   "In the benchmark literature this paper compares against, the same section reports 58 to 134 references and 9 to 23 main figures, whereas the released measurements here rest on 36 references and 10 figures; the revision expands the reference base to 115 verified entries and the exhibit count to the range used by those papers."
   （按 v3 实际数字替换；本句把"扩文献/扩图"包装成对标要求，而不是自我批评。）

2. **方法/实验规模对标句（§3 开头）：**
   "The protocol fixes one architecture and varies only the calibration target, which is deliberate; the comparison papers in this journal instead vary three to nine methods across six studies and nine challenge problems. The single-factor design is therefore a validity choice, not a scale claim, and the revision adds an architecture family (five architectures, two targets, five seeds) so that the gap is not an artefact of one network."

3. **统计报告对比句（Discussion）：**
   "Of the five benchmark papers used as comparators, none reports bootstrap intervals or a binomial resolution for a coverage claim, and only one reports five training seeds; the sampling-level reporting demanded here is a contribution of the protocol, not a standard already met by the comparison papers."

4. **建议表格（Table：对标差距，可直接进 Supplementary 或 cover letter）：**

| Quantity | This work (v3) | Comparators (CMAME 2025–2026, n=5) |
|---|---:|---:|
| References | 115 | 58–134 (median 74) |
| Figures | 13–16 (target) | 9–23 (median 15) |
| Test points per cell | 10,000 × 5 seeds | not applicable / deterministic |
| Architectures compared | 5 | 2–9 |
| Coding/data release | GitHub + split/consistency scripts | 5/5 code; 1/5 dataset DOI |
| Sampling-level statistics | binomial resolution, bootstrap CI, 5 seeds | 1/5 seeds; 0/5 bootstrap |

5. **页数比较的正确写法（若要在 cover letter 提）：** "Main-text length (through the conclusions) is 30 pages here and 21 to 33 pages in the five comparators; the earlier 40-page figure counted references and appendices, which the comparators exclude."

---

## 8. 证据清单（文件 + 命令 + 数值）

| 结论 | 证据文件 | 命令/URL | 数值 |
|---|---|---|---|
| 7 篇题录为真 | `audit_v3/benchmark/crossref_bench.json` | `api.crossref.org/works/<DOI>` | 5 个 DOI 全部 200，title/year/vol/page 一致 |
| 结构指标 | `audit_v3/benchmark/extract_stats.json`、`extract_stats2.json` | node 解析 `_pdf_extract5/*/full.md` | 页/图/表/摘要/Intro/正文词数/关键词计数 |
| 审计自相矛盾 | `05_manuscript/audit/_arch.json` | 读 JSON | 118526/118159/118449 Intro = 1313/1360/1007 词 |
| 参考文献中位 | `05_manuscript/journal_spec.md` §1；`benchmark_paper_stats.csv` | 排序取中位 | 6 样本 81；8 样本 82；5 标杆 74 |
| 目标稿 36 条文献 | `Latex/manuscript.tex` 578–686 行 | `\bibitem` 计数 | 36 |
| 目标稿摘要 201 词 | `manuscript.tex` abstract 环境 | 词计数 | 201（仅字母词口径） |
| 目标稿 Introduction | `manuscript.tex` §Introduction | 词计数 | 1,415 字母词 / 1,462 含数字 |
| 目标稿图/表 | `manuscript.tex` | `\begin{figure}`/`\begin{table}` | 10 / 4；补充表 4 |
| 仓库存在 | GitHub API | `api.github.com/repos/keltis8012/fem-coverage-reproducibility` | public, pushed 2026-11-27, 491,377 KB |
| 5 篇基准被引 | Crossref/OpenAlex | `works/<DOI>`、`works/doi:<DOI>` | 15/14/12/37/4（Crossref）；23/22/22/49/19（OpenAlex） |

---

## 9. 未解决问题与限制

1. **预印本 vs 正式版**：`_pdf_extract5` 抽取的是 arXiv/作者预印本（118526 首页明写 "A PREPRINT, October 1, 2025"），页数与正式版不同；审计的页数无论按哪种口径都无法由抽取文本完整复现。本文把"预印本 PDF 页数"与"至结论页数"分开报告，二者都给出。
2. **Introduction 词数口径**：本文用"prose 行（≥6 个字母词）"口径，并同时给出 `_arch.json` 的独立口径（1313/1360/1007），两种口径一致地否定 560–700。若审稿人要求"全词数"口径，结论不变（误差 ±5%）。
3. **panel 计数**：图内 `(a)` 标签解析得 21（另一解析得 23），审计的 22 无法精确复现，属无关紧要的 PARTIAL。
4. **被引数**为 2026-12-01 快照，Crossref 与 OpenAlex 口径不同（Crossref 偏少），表中并列给出。
5. 本报告不覆盖目标稿正文数字（覆盖率、α*、κ 等），那是 `numbers_verification.md`（numbers-verifier）的职责；本报告只覆盖与标杆比较相关的目标侧事实（页/图/表/摘要/Intro/文献/仓库）。
