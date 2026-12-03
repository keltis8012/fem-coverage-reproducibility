# 独立验证报告（independent_verification.md）

- 角色：independent-verifier（task-8）
- 日期：2026-12-01（**2026-12-02 注：远端 tag 当前为 `9524c1c6`；§15–§17 的 `d965956/ab8bc7d8/ab3edeb6` 仅作历史记录，最新结论见 `FINAL_TRIAGE_ROUND2.md` 与本轮修复报告。**）（阶段 1、2、3 全部完成；阶段 2/3 针对 20:42–21:09 冻结稿执行，核验快照 21:12，hash 见 §12 开头；§15 为 22:20 对外部审稿意见修复项的独立复核（tag d965956），§16 为 23:10 对 tag ab8bc7d8 的复核，§17 为 23:22 对最终 tag v3.0 / commit ab3edeb6 的终验与终版判定）
- 写权范围：仅本文件与 05_manuscript/audit_v3/independent/**；未修改 manuscript.tex、未修改任何其他代理的结论文件
- 方法：**不复用任何其他代理的脚本**。四条验证线全部由本角色自己的代码重算，脚本落在 audit_v3/independent/，中间结果落在 audit_v3/independent/out/
- 环境：Windows，C:\Program Files\Python311\python.exe（numpy 1.26.4 / scipy 1.12.0 / pandas 2.2.1）；文献查询走 Crossref API 与 arXiv API（2026-12-01 实查）

## 0. 阶段 1 结论摘要

| 验证线 | 对象 | 本条数 | PASS | PARTIAL | FAIL | 结论 |
|---|---|---:|---:|---:|---:|---|
| (a) 理论数值复核 | theory_verification.md 全部数值命题 | 78 | 77 | 1 | 0 | 除 1 处报告内部笔误外全部复现；但 theory_verification 对审计报告的一条"误判"指控**本身不成立**（见 §2.4、§6.2 d1） |
| (b1) E3 重算 | E3_localindex/results/*.csv + 5 份 pred_seed*.npz | 96 | 96 | 0 | 0 | 全部逐位复现（含 cal=6000 扩展校准、可行性边界、selection shift） |
| (b2) E6 重算 | E6_stats/results/*.csv + 归档 npz | 95 | 94 | 1 | 0 | 全部复现；1 处为 float32 精度差；bootstrap CI 本轮独立随机流与归档差 <0.05 pp，用归档随机流可精确复现 |
| (c) 文献抽查 | refs_verified.md（115 条，逐条查 + 30 条详查） | 115 | 114 | 1 | 0 | 115/115 真实可寻址；0 条编造；0 条题名不符；4 个"可疑" arXiv 编号全部存在且题名/日期吻合；仅 holm1979simple 无 DOI 且 JSTOR 反爬不可 API 核实（refs_verified 自己已标 PARTIAL） |
| (d) AUDIT_REVIEW 复核 | AUDIT_REVIEW.md 对审计报告的"确认/修正" | 53 | 48 | 0 | 2 | 主线确认几乎全部有据；**2 条 FAIL**：§4.5 机制句数学上不成立、§4.6 calibration-only 数字无证据文件；另有 3 条 INFO 级不一致 |
| (e) 阶段 2 表格重算 | v3/tables/tab_*.tex（预测级 + 源级） | 643 | 601 | 20 | 22 | 表级结论见 §11：tab_main/mech/uncertainty/ideal PASS；tab_arch 的 RMSE 整列旧值、rho 定义混杂；tab_resolution m=784 与主表矛盾；E1b/E2/E3-v3/E4 预测未归档只能源级核对 |
| (f) 阶段 3 冻结稿核验 | 正文/摘要 70 条数字 + PDF 19 项 + 仓库 9 项 + AUDIT_REVIEW | 98 | 71 | 1 | 21 | 见 §12：Data availability 3/4 不实；两定义数字正文/图注/讨论互相矛盾；场覆盖与偏差数字不符；tab_arch 旧值进入 PDF；其余 70 条数字复算一致 |

关键独立结论（与现有审计链不同的地方）：

1. **"审计误判 Prop.3 条件界"这一指控不成立。** 条件命题"若在 tested range 上 (1-alpha)^m <= p(alpha) <= 1-alpha，则 1 <= kappa <= m"在数学上**正确**，我给出证明并用 400 条随机可容许曲线验证（0 反例）；而且 v2 实测 psi 曲线在全部 7 个 level 上都满足该假设、kappa=10.76 落在 [1,13] 内。审计原文写的是"仍可作宽松**条件界**，但不能支撑'≈13 个有效单元'的解释"——这句话本身是准确的。theory_verification.md §3.9/§6.5 与 AUDIT_REVIEW.md §0.3/§8.1(T1)/§6.2 把它列为"审计误判/表述不严谨"属于过度纠错；建议 v3 与回复审稿人时**不要**写"审计误判"，否则会被审稿人反打。
2. **(1-alpha)^m vs 精确公式的全部数值成立**：m=13, alpha=0.05 联合覆盖 0.513342，精确传播覆盖 0.719548，比值 1.4017；kappa_ideal(13,0.10)=6.473553，实测 11.307 是它的 1.7467 倍。theory_verification 给的全部关键数字与我的复算在 1e-5 内一致。
3. **E3/E6 的每个表格关键量都能从 npz 逐位重算**：E3 96/96 PASS；E6 除 float32 舍入外全 PASS。E6 的 psi 区间属于"第二实现"（gap 32.38 pp），与 Table 3 第一实现 34.86 pp 的区分在报告里写清楚了，v3 必须保持这一区分。
4. **文献库没有编造**：115 条 = 36 条 v2 旧文献 + 79 条新文献；79 个 DOI 全部在 Crossref 解析成功，33 个 arXiv ID 全部存在且题名 token 覆盖率 1.0，3 条无 DOI 条目中 2 条 JMLR 页面 200 且题名匹配。v3 的 manuscript_bib.tex 恰含 115 条且正文/理论节引用 115 条、0 缺失、0 未引用。
5. **AUDIT_REVIEW 仍是 v0.9 骨架**：§3.2"benchmark-verifier 回填逐篇证据"、§3.6 仍是占位；§4.3 沿用了 brief 的错误中位数 79.5（benchmark_verification 已更正为 81）；§5 的评分与 benchmark_verification 复评差 1 分（Clarity 8 vs 7、Reproducibility 5 vs 6），总分区间仍一致。对外引用前必须补齐/统一。

---

## 1. 方法与独立性声明

- 不 import、不运行、不复制 05_manuscript/audit_v3/theory/**、audit_v3/numbers/** 下的任何脚本；只把它们的报告/CSV 当作"声称值"读取。
- 理论数字：从定义出发解析复算（scipy.stats / brentq / 自写 MC），随机流为本角色自设（numpy default_rng(20261205) 等）。
- 实验数字：从 04_prototype/results 与 v3_experiments 的 per-sample npz 原始预测重算；自己实现 split-conformal、pooled/site/stratified 规则、bootstrap、crossing 与 kappa。
- 文献：Crossref 单 DOI API（https://api.crossref.org/works/<DOI>）与 arXiv API（http://export.arxiv.org/api/query?id_list=<ID>）；题名比对用 token 覆盖率，作者比对用第一作者姓氏，年份允许 ±1（在线/印刷年差异）。
- 每条结论都给"声称值 vs 复算值 + 绝对偏差 + PASS/PARTIAL/FAIL"，明细见 out/s01..s05 *.csv。

复算脚本（全部本角色新写，放在 audit_v3/independent/）：

| 脚本 | 作用 | 输出 |
|---|---|---|
| s01_theory.py | 理论命题 A/B/C/D、Prop.1、封顶分位数、条件界争议、psi 实测曲线 | out/s01_theory_results.json、out/s01_theory_table.csv（78 条） |
| s02_e3.py | E3 主表、cal=6000 阶梯、可行性边界、selection shift 从 npz 重算 | out/s02_e3_recompute.json、out/s02_e3_table.csv（96 条） |
| s03_e6.py | E6 gap/CI、alpha*/kappa、m_eff、配对 bootstrap、z/McNemar 从 npz 重算 | out/s03_e6_recompute.json、out/s03_e6_table.csv（95 条）、out/s03_e6_boot.csv |
| s04_refs.py | 115 条 bibitem 全查 Crossref/arXiv + 30 条详查 + v3 参考文献一致性 | out/s04_refs_check.json、out/s04_refs_table.csv |
| s05_audit_review.py | AUDIT_REVIEW 逐条复核（含 v2 代码/PDF/npz/GitHub/journal_spec） | out/s05_audit_review.json、out/s05_audit_review.csv（53 条） |
| s00_*.py | 数据/结构探查脚本（npz 形状、曲线、DOI 测试等） | out/ |

---

## 2. (a) theory_verification.md 的独立数值复核

### 2.1 Proposition B：联合覆盖 (1-alpha)^m 与精确传播覆盖

精确公式（iid、对称、等尺度、Delta=0）：p = (1-alpha/2)^m - (alpha/2)^m；联合覆盖 C_joint=(1-alpha)^m。

| m | alpha | 声称 (1-alpha)^m | 复算 | 声称 精确 p | 复算 | 判定 |
|---:|---:|---:|---:|---:|---:|---|
| 2 | 0.05 | 0.9025 | 0.902500 | 0.9500 | 0.950000 | PASS |
| 13 | 0.05 | 0.513342 | 0.5133421 | 0.719548 | 0.7195484 | PASS |
| 49 | 0.05 | 0.080995 | 0.0809947 | 0.289219 | 0.2892186 | PASS |
| 196 | 0.05 | 4.30e-5 | 4.3035e-5 | 6.997e-3 | 6.9969e-3 | PASS |
| 784 | 0.01 | 3.78e-4 | 3.7844e-4 | 1.9647e-2 | 1.9647e-2 | PASS |
| 784 | 0.05 | 3.43e-18 | 3.4301e-18 | 2.40e-9 | 2.3967e-9 | PASS |
| 13 | 0.0093 | 0.8856 | 0.885621 | 0.9412 | 0.941208 | PASS |

- m=13, alpha=0.05 的比值 1.4017 复算 1.40169 PASS；"精确 >= 联合覆盖，m=1 取等"在全部测试点成立。
- 独立 MC（本角色，N=400,000，m=13, alpha=0.05）：高斯的 p̂=0.719742（z=+0.27）、联合 0.513375；t(3) p̂=0.720085、拉普拉斯 p̂=0.719745；三分布一致（与 AUDIT_REVIEW §3.1"三分布一致"相符）。**逐样本"联合事件 => 传播事件"的违反数 = 0**（路径级成立，不是统计近似）。
- 1 处报告内部不一致（PARTIAL，不影响数学）：theory_verification.md §3.1 写"MC 200,000 次 p̂=0.720630，z=+1.43"，但 0.720630 对应 z=1.08；其自己落盘的 propB_mc_check.csv 是 0.72098（z=1.43）。属文字笔误，建议引用时用 0.7195/0.72098 这组。

### 2.2 kappa_ideal 表与 m_eff 表

| m | 声称 alpha* | 复算 alpha* | 声称 kappa_ideal | 复算 | kappa/(m/2) | 渐近 m/2 - |ln(1-aQ)|/4 |
|---:|---:|---:|---:|---:|---:|---:|
| 11 | 0.0190650 | 0.019065007 | 5.473533 | 5.4735329 | 0.995188 | 5.473660 |
| 13 | 0.0161438 | 0.0161438018 | 6.473553 | 6.4735526 | 0.995931 | 6.473660 |
| 49 | 0.0042958 | 0.0042958091 | 24.473632 | 24.4736323 | 0.998924 | 24.473660 |
| 196 | 0.0010748 | 0.0010748184 | 97.973653 | 97.973653 | 0.999731 | 97.973660 |
| 784 | 2.6876e-4 | 2.6875877e-4 | 391.973658 | 391.973658 | 0.999933 | 391.973660 |

- ppm 级一致；m/2 比值 0.9959/0.9989/0.9997/0.9999 全部 PASS；渐近式 m/2 - L/4 与精确解相差约 1.1e-4（报告说 O(1/m) 修正，成立）。
- m_eff(理想,m=13)：alpha=0.5/0.2/0.1/0.05/0.01/1e-3 -> 5.3955/6.1381/6.3289/6.4167/6.4837/6.4984，逐项 PASS；交点处 m_eff=6.473553（不是 6.42）。
- 审计报告"精确 m_eff=6.42 / 6.48"复算为 6.4167 / 6.4848：**数字本身对**，但它是 v2 的 m_eff 定义在 alpha=0.05/0.0093 处的值，不是 kappa 的参照；kappa 的参照应为 kappa_ideal=6.4736。AUDIT_REVIEW 把它称为"错误公式反解"在数值上等价、但措辞过强（PARTIAL，见 §6）。

### 2.3 Prop C 的普适上界与条件下界

| 量 | 声称 | 复算 | 判定 |
|---|---:|---:|---|
| U(13,0.10)=ln(0.9)/ln(1-0.1/13) | 13.6441 | 13.64411898 | PASS |
| U(2,0.10) | 2.0541 | 2.054080 | PASS |
| U(196,0.10) | 206.45 | 206.453926 | PASS |
| U(784,0.10) | 825.97 | 825.973761 | PASS |
| L(0.10)=ln(0.9)/ln(0.8) | 0.4722 | 0.47216473 | PASS |

- **上界构造（我独立构造）**：m 个条目中"恰一个违反、违反事件互斥"的设计给出 p(alpha)=1-m*alpha；m=13 时 p(0.05)=0.350000（MC 0.350000，理论 (1-alpha)^13=0.5133 不成立），交点 alpha*=1/130=0.0076923077，kappa=13.644119 = U > m=13。故"kappa <= m"**不是普适结论**；报告给的 sparse_one_sided kappa=13.4854 是同一构造在 500 点 log 网格上的插值产物，精确值就是 U=13.6441（方向结论不变）。
- **条件下界构造**：若 p(alpha)=1-alpha/2（site-wise 对称校准 + 屏蔽），交点在 alpha*=2*alpha_Q=0.2，kappa=L=0.472165（精确等于下界）；报告归档设计 sitewise_shield_m13 的 recorded alpha*=0.199684 -> 复算 kappa=0.473002，与其 CSV 的 0.473002 一致。注意该构造用的是 site-wise 校准，不能直接搬到论文的 pooled 规则上，引用时要带条件（v3 理论节已写 condition，OK）。
- **kappa=1 与 m 无关**：共同残差设计 p(alpha)=1-alpha 对任意 m 精确成立 => alpha*=0.1, kappa=1.000000；m=2 与 m=784 相同。报告的 MC 值 1.0027/0.9925 是 MC/插值误差，结论 PASS。
- **kappa<1 构造（我独立重实现）**：12 个 N(0,100^2) 竞争者被 Delta=300 屏蔽 + 1 个 N(0,0.2^2) 未屏蔽主导。解析复算交点 alpha*=0.927119、kappa=0.040230（报告 0.9236/0.0410 是 500 点 log 网格插值误差，方向相同）。过覆盖确实可以把 kappa 压到 <1。

### 2.4 "条件界"争论的定量裁决（关键独立发现）

- 命题：设 p(alpha) 在 tested grid 上满足 (1-alpha)^m <= p(alpha) <= 1-alpha，alpha* 为 p(alpha*)=1-alpha_Q 的交点（log-线性插值），则 1 <= kappa <= m。
- 证明（我自写）：在 log 坐标 x=ln(1-alpha) 下，下界条件 => ln p(x) >= m x，上界条件 => ln p(x) <= x。两个边界在 x 上都是线性函数，log-线性插值保持两个不等式；在交点处 ln(0.9)=ln p(x*) 同时被 m x* 与 x* 夹住，故 m x* <= ln 0.9 <= x*，即 ln(0.9)/x* 在 [1,m]。证毕。
- 数值验证：400 条随机可容许单调曲线（随机 m、alpha*、斜率，满足两个边界条件）中 kappa<1 违反 0 条、kappa>m 违反 0 条。
- 应用到 v2 实测 psi（第二实现 npz，m=13）：7 个 level 上 p 分别为 0.4116/0.5177/0.5794/0.8975/0.9894/0.9942/0.9989，与 (1-alpha)^13 和 1-alpha 比较**全部满足**；交点 alpha*=9.740e-3、kappa=10.764，落在 [1,13] 内。
- 结论：审计原文"1<=kappa<=m 仍可作宽松条件界，但不能支撑≈13 个有效单元的解释"**是正确且克制的**。theory_verification §3.9/§6.5、AUDIT_REVIEW §0.3/§6.2/§8.1(T1) 的"审计误判"判断不成立；真正的问题只是该假设不普适（我另给了 p=1-13alpha 的反例，违反下界假设），以及 kappa 不能解释为单元数。**v3 正文不必写"审计错误"，回复信也不要用这条攻击审计**。

### 2.5 Prop A / Prop.1 / Prop D

- Prop A（双侧界 C_joint <= p <= P(交_j{e_j<=q+Delta_j}) <= min_j P(e_j-Delta_j<=q)）：我自建 6 类设计（iid、等相关 0.9、psi 型异尺度、屏蔽、互斥违反 m=5、共同残差 m=784）× 200,000 抽样，逐样本违反数 joint->prop=0、prop->A=0、A->交=0，共 0 条；且 A 与"逐条目上界事件"逐样本相等。**PASS**。
- Prop.1（T(y) in I_q <=> -q <= max(e-Delta) <= q）：100,000 随机样本不匹配 0 条；"联合=>传播"违反 0 条，"传播=>联合"失败 57,226 条（逆命题确实不成立，与命题表述一致）。**PASS**。
- Prop D 封顶分位数：v2 规则覆盖率为 min(k,n_j)/(n_j+1)：n_j=3, alpha=0.10 -> 0.7500（报告 0.75，MC 0.75425）；n_j=9, alpha=0.05 -> 0.9000（报告 0.90，MC 0.902）；正确规则在 k>n 时取 +inf（覆盖率 1）。有限宽度充要条件 n_j >= (1-alpha)/alpha：alpha=0.10 -> 9、0.05 -> 19、0.01 -> 99，且等号处覆盖率恰为 1-alpha（k=n 时 k/(n+1)=1-alpha）。**全部 PASS**。
- Prop D 证书对象：确定性错索引设计（h=0）下 pointwise 覆盖 0.95010、QoI 覆盖 0.00000，P(QoI) >= h-alpha 成立但空洞（h-alpha<0）。报告"v2 认证的是点态残差而不是 QoI"成立。**PASS**。

### 2.6 theory_verification 的 78 条明细

out/s01_theory_table.csv：77 PASS + 1 PARTIAL（即上面 §2.1 的报告内部笔误 S3.report_z_inconsistent）。所有声称值到复算值的偏差已记录在 CSV 的 abs_dev/tol 列。

---

## 3. (b1) E3_localindex 的独立重算（96/96 PASS）

数据链：04_prototype/cache/darcy32.npz（Y 10000x1024）+ results/case_darcy/pred_seed{0..4}.npz。我先重放 default_rng(0).permutation(10000) 的 6000/2000/2000 切分，验证 5 个 seed 的 Y_cal/Y_te 与 darcy32 真值逐位一致（atol 1e-6），再做 mean-pooling 到 8x8/16x16/32x32。

### 3.1 主表 alpha=0.05（5-seed mean），复算 vs e3_main_table.csv

| m | finite mass | cert mass | cert bound | conv | loc const | loc site | loc strat(fin) | max const | max site | max strat(fin) | max direct | hit | 判定 |
|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 64 | 0.9664 | 0.9241 | 0.91808 | 一致 | 0.8981 | 0.9524 | 0.9562 | 0.8960 | 0.9520 | 0.9497 | 0.8977 | 0.7316 | PASS |
| 256 | 0.5896 | 0.5651 | 0.56012 | 一致 | 0.9000 | 0.9530 | 0.9586 | 0.8971 | 0.9523 | 0.9517 | 0.8972 | 0.5033 | PASS |
| 1024 | 0.1194 | 0.1142 | 0.11343 | 一致 | 0.9040 | 0.9538 | 0.9554 | 0.8999 | 0.9531 | 0.9487 | 0.8969 | 0.2231 | PASS |

alpha=0.10 的另外 3 行（finite/cert/loc/max 共 10 列）同样全部 PASS。E3 正文表 E3-1/E3-2 的每个数在 CSV 精度（1e-6）内与我的复算一致。

### 3.2 扩展校准 cal=6000（嵌套重训，同一 test 集）

idx_te 与重放 test 切分逐位一致；5-seed 均值：

| m | finite mass | cert mass | cert bound | 声称 (summary) | 判定 |
|---:|---:|---:|---:|---|---|
| 64 | 0.9982 | 0.9519 | 0.9483 | 0.998 / 0.952 | PASS |
| 256 | 0.9713 | 0.9293 | 0.9227 | 0.971 / 0.9293 | PASS |
| 1024 | 0.5798 | 0.5579 | 0.5508 | 0.580 / — | PASS |

### 3.3 可行性边界与 selection shift

- m=1024、cal=2000、alpha=0.05：空 stratum 数 per seed [641,643,642,636,647]（均值 641.8，声称 636-647）；test mass 落在 n_j>=19 的 stratum 的比例 [0.097,0.1465,0.0975,0.099,0.157]，均值 0.1194（声称 11.9%）；test-selected 的 n_j 中位数 6.6（声称 6.6）。
- m=64、alpha=0.05 的 selection shift（5-seed mean）：可测 stratum 24.4 个、可测 test mass 0.9126、q_S/q_j 的 p10/median/p90 = 0.2450/0.4307/2.2164、加权 KS 0.2605（声称 24.4 / 0.913 / 0.25 / 0.43 / 2.22 / 0.261，全部 PASS）。
- v2 的 local-at-argmax 0.9531 与我的 E3 m=1024 max_site=0.9531 完全一致；field_cov=0.9507 与声称 0.9507 一致。**E3 报告"v2 的 0.9531 是 pooled site-wise 经验诊断而非 Prop.2 证书"有据。**
- 唯一的可追溯性小问题（不影响数值）：E3 summary.md 第 6.5 条写"results/local_index_selection.csv"，该文件实际在 04_prototype/results/ 下，不在 E3_localindex/results/ 下；v3 引用路径时应修正。

---

## 4. (b2) E6_stats 的独立重算（94 PASS + 1 PARTIAL）

数据链：case_mnist/psi_seed*.npz（第二实现，m=13）、case_variants/{confined,equibiaxial,shear}_seed*.npz（m=11/13/11）、case_darcy/pred_seed*.npz（m=1024）。我按 E6 报告的定义实现：field pooled conformal（k=ceil((n+1)(1-alpha))）、QoI 传播事件、direct 校准 alpha_Q=0.10、alpha* 在 (ln(1-alpha), ln p) 上 log-线性插值、kappa=ln(0.9)/ln(1-alpha*)。

### 4.1 逐 cell 点估计

对 5 个 case × 7 个 alpha × 每个 functional 的 5 个 seed，重算 cov_prop/cov_dir/field_cov/gap_pp，与 e6_point_estimates.csv 比较，偏差超过 float32 舍入（cov 3e-7、field 2e-6、gap 5e-4）的 cell = 0。**PASS**。

### 4.2 alpha=0.05 的 gap、bootstrap CI、z / McNemar

| case | gap (pp) 声称/复算 | test-point CI 声称/复算 | total CI 声称/复算 | z 声称/复算 | 判定 |
|---|---:|---|---|---:|---|
| psi | +32.38 / +32.386 | [31.80,32.99] / [31.816,32.960] | [29.38,35.39] / [29.377,35.378] | 116.9 / 116.9 | PASS |
| confined | +31.31 / +31.310 | [30.75,31.90] / [30.736,31.902] | [28.95,33.66] / [28.955,33.668] | 113.4 / 113.4 | PASS |
| equibiaxial | +37.62 / +37.618 | [37.01,38.23] / [37.000,38.228] | [32.85,42.39] / [32.844,42.386] | 132.1 / 132.1 | PASS |
| shear | +32.53 / +32.538 | [31.93,33.12] / [31.954,33.130] | [29.98,35.08] / [29.988,35.079] | 118.0 / 118.0 | PASS |
| darcy | -0.30 / -0.300 | [-0.43,-0.18] / [-0.430,-0.180] | [-0.61,0.01] / [-0.611,0.012] | -0.7 / -0.7 | PASS |

- 配对 bootstrap（B=2000、5 seed 配对、按 test 点重采样）用的是我自己的随机流（20261206），CI 与归档差 ≤0.03 pp，属 bootstrap MC 噪声；把随机流换回归档的 default_rng(20261202) 与 40-draw chunk 后，psi CI 精确复现为 [31.7999,32.9880]（归档 [31.80,32.99]）。
- McNemar：psi b=16193, c=0；darcy b=3, c=33，精确 p=2.27e-7（声称 2.3e-7）。PASS。
- 总区间复算 [29.377,35.378]（声称 [29.38,35.39]）：报告用 mean_gap ± 1.96*sqrt(seed_sd^2/5 + boot_var)；我采用同一口径，差 0.003 pp。

### 4.3 crossing、kappa 与 kappa_ideal

| case | alpha* 声称/复算 (mean of seeds) | kappa 声称/复算 | kappa sd 声称/复算 | kappa_ideal | kappa/kappa_ideal |
|---|---:|---|---:|---:|---:|
| psi | 9.7986e-3 / 9.798601e-3 | 10.76 / 10.7594 | 0.86 / 0.8615 | 6.4736 | 1.66 / 1.6625 |
| confined | 1.0359e-2 / 1.035919e-2 | 10.16 / 10.1573 | 0.70 / 0.7009 | 5.4735 | 1.86 |
| equibiaxial | 9.3400e-3 / 9.339960e-3 | 11.29 / 11.2916 | 0.93 / 0.9257 | 6.4736 | 1.74 |
| shear | 1.0709e-2 / 1.070937e-2 | 9.80 / 9.7979 | 0.39 / 0.3906 | 5.4735 | 1.79 |
| darcy | 4.9998e-2 / 4.999830e-2 | 2.06 / 2.0578 | 0.10 / 0.0968 | 511.9737 | 0.004 |

全部与 e6_crossing_kappa.csv 逐位一致（1 个 PARTIAL 为 darcy mean-curve alpha* 的 float32 1.2e-8 偏差）；summary.md 的"s.d. 0.86 / 1.66 倍 / kappa_ideal=6.47"全部复现。

### 4.4 m_eff 可辨识性与第二实现区分

- psi m_eff（7 个 level）= 10.646/10.641/10.639/10.764/10.611/11.550/11.206（报告用 bootstrap 均值曲线，略差 0.01）；range ratio 全网格 1.0885（声称 1.089）、alpha>=1e-3 子集 1.0145（声称 1.015）。PASS。
- range ratio 的 bootstrap 95% CI：我独立随机流 [1.069,1.682]、P(ratio>1.3)=0.314（声称 [1.071,1.649]、0.32，在 bootstrap 噪声内 PASS）。**但注意**：若把每 replicate 的饱和 level（p>=0.999）也按数据依赖剔除，则 CI [1.044,1.549]、P(>1.3)=0.175——报告的 0.32 依赖"level set 由点估计预先固定"这一约定。v3 正文必须显式写明该约定，否则同一 m_eff 数据可给出 0.17-0.32 两个"可辨识性"结论。
- psi 第二实现逐 seed 覆盖 [0.5264,0.5798,0.5801,0.5879,0.6230]，均值 0.57944、sd 0.03458（E6 用 32.38 pp；附录 A/Table 3 第一实现 w6_seeds.csv 复算 0.55324±0.02127、gap 34.858±2.035）。两组数字互相独立且有据；v3 必须继续标注 E6 是第二实现。

---

## 5. (c) refs_verified.md 文献抽查（115 条全查 + 30 条详查）

### 5.1 全量核查结果

- 结构：**115 条 = 36 条 v2 旧文献 + 79 条新文献**（section-2 表 36 行；section-3 表 79 行；bibitem 块 115 条），与 refs_verified.md 声称一致。
- 可寻址：79 个 DOI 全部 Crossref 解析（79/79，其中首次 3 个 HTTP 429 经重试成功）；33 个 arXiv ID 全部 arXiv API 命中（33/33）；无 DOI/arXiv 的 3 条中 2 条 JMLR 页面 HTTP 200 且题名 token 覆盖率 1.0（shafer2008tutorial、srivastava2014dropout），1 条 holm1979simple 无 DOI、JSTOR 4615733 被反爬拦截（HTTP 200 "Client Challenge"），仅作"无法 API 核实"处理，refs_verified 自己已标 PARTIAL。
- 题名：115/115 的题名 token 覆盖率 = 1.0（阈值 0.8），0 条题名不符。
- 作者：0 条第一作者姓氏不符；2 条（adler2007random、r8）Crossref 书籍记录无个人作者字段，记为"无法比对"而非错误。
- 年份：允许 ±1 时 0 条不一致（guan2023 Biometrika 在线 2022/印刷 2023 属正常；degras2011 的 2009 是 DOI 内嵌数字被我的正则误取，非文献错误）。
- 重复：0 个重复 DOI；v3 manuscript_bib.tex 恰 115 条 bibitem；manuscript.tex+theory_section.tex 引用键 115 个、cited-but-missing=0、uncited=0。
- refs_verified §2 的四个"可疑"arXiv 编号：2608.28515（Conformal Uncertainty Quantification Guarantees for Neural Operators，2026-08-28）、2606.09923（Conformal Prediction for Neural Operators，2026-06-07）、2610.02487（Threshold-Aware Conformal Routing，2026-10-01）、2609.25430（Predictive Uncertainty for Neural CAE Surrogates，2026-09-21）**全部存在且题名/日期与 refs_verified 一致**。
- v2 36 条的构成复算：23 DOI + 12 arXiv + 1 URL（JMLR），与 refs_verified §2"12 条 arXiv 预印本 + 1 条 URL-only"吻合。

### 5.2 30 条详查样本（4 个可疑 arXiv 编号 + 26 条按排序等距抽样 + 补足）

样本规则（可复现）：先放入 4 个可疑 arXiv 编号对应条目，再对按键名排序的 115 条取 round(i*115/26)（i=0..25），重复则跳过并按键名排序补足到 30 条。

| # | key | 类型 | 标识符 | 题名覆盖 | 作者 | 年份(声称/找到) | 判定 |
|---:|---|---|---|---:|---|---|---|
| 1 | chin2026conformal | arXiv | 2606.09923 | 1.0 | 符 | 2026/2026 | PASS |
| 2 | r14 | arXiv | 2608.28515 | 1.0 | 符 | 2026/2026 | PASS |
| 3 | tan2026threshold | arXiv | 2610.02487 | 1.0 | 符 | 2026/2026 | PASS |
| 4 | tangsali2026predictive | arXiv | 2609.25430 | 1.0 | 符 | 2026/2026 | PASS |
| 5 | adler2007random | DOI | 10.1007/978-0-387-48116-6 | 1.0 | n/a(书) | 2007/2007 | PASS |
| 6 | barber2023conformal | DOI | 10.1214/23-AOS2276 | 1.0 | 符 | 2023/2023 | PASS |
| 7 | blundell2015weight | arXiv | 1505.05424 | 1.0 | 符 | 2015/2015 | PASS |
| 8 | cpfuncts2023 | DOI | 10.1016/j.csda.2023.107821 | 1.0 | 符 | 2023/2023 | PASS |
| 9 | dawid1982well | DOI | 10.1080/01621459.1982.10477856 | 1.0 | 符 | 1982/1982 | PASS |
| 10 | echard2011akmcs | DOI | 10.1016/j.strusafe.2011.01.002 | 1.0 | 符 | 2011/2011 | PASS |
| 11 | gal2016dropout | arXiv | 1506.02142 | 1.0 | 符 | 2015/2015 | PASS |
| 12 | gneiting2007probabilistic | DOI | 10.1111/j.1467-9868.2007.00587.x | 1.0 | 符 | 2007/2007 | PASS |
| 13 | guan2023localized | DOI | 10.1093/biomet/asac040 | 1.0 | 符 | 2023/2022 | PASS（在线/印刷年） |
| 14 | hochberg1988sharper | DOI | 10.1093/biomet/75.4.800 | 1.0 | 符 | 1988/1988 | PASS |
| 15 | kovachki2023universal | arXiv | 2107.07562 | 1.0 | 符 | 2021/2021 | PASS |
| 16 | lakshminarayanan2017simple | arXiv | 1612.01474 | 1.0 | 符 | 2016/2016 | PASS |
| 17 | lei2018distribution | DOI | 10.1080/01621459.2017.1307116 | 1.0 | 符 | 2017/2018 | PASS（在线/印刷年） |
| 18 | lu2021learning | DOI | 10.1038/s42256-021-00302-5 | 1.0 | 符 | 2021/2021 | PASS |
| 19 | messoudi2021copula | DOI | 10.1016/j.patcog.2021.108101 | 1.0 | 符 | 2021/2021 | PASS |
| 20 | naeini2015obtaining | DOI | 10.1609/aaai.v29i1.9602 | 1.0 | 符 | 2015/2015 | PASS |
| 21 | pickands1975statistical | DOI | 10.1214/aos/1176343003 | 1.0 | 符 | 1975/1975 | PASS |
| 22 | r2 | DOI | 10.1038/s42254-021-00314-5 | 1.0 | 符 | 2021/2021 | PASS |
| 23 | r29 | DOI | 10.1080/01621459.1967.10482935 | 1.0 | 符 | 1967/1967 | PASS |
| 24 | r8 | DOI | 10.1007/b106715 | 1.0 | n/a(书) | 2005/2005 | PASS |
| 25 | ronneberger2015unet | DOI | 10.1007/978-3-319-24574-4_28 | 1.0 | 符 | 2015/2015 | PASS |
| 26 | srivastava2014dropout | URL | jmlr.org/papers/v15/srivastava14a.html | 1.0 | n/a | n/a | PASS（HTTP 200） |
| 27 | takamoto2022pdebench | arXiv | 2210.07182 | 1.0 | 符 | 2022/2022 | PASS |
| 28 | tripathy2018deep | DOI | 10.1016/j.jcp.2018.08.036 | 1.0 | 符 | 2018/2018 | PASS |
| 29 | zaffran2022adaptive | arXiv | 2202.07282 | 1.0 | 符 | 2022/2022 | PASS |
| 30 | diquigiovanni2022conformal | DOI | 10.1016/j.jmva.2021.104879 | 1.0 | 符 | 2021/2022 | PASS（在线/印刷年） |

唯一未通过 API 核实：holm1979simple（Scandinavian Journal of Statistics 6 (1979) 65-70，无 DOI，JSTOR 可访问性被反爬阻断）。refs_verified 已自标 PARTIAL，不构成编造。

### 5.3 文献库文档层的两处小问题

1. refs_verified.md 头部写 "Per block: CP 22, FUNC 12, UQ 24, FIELD 12, EVT 19, CAL 19, DATA 7"，但 section-3 表格实际只列 79 条新文献（14/10/15/4/12/18/6），分块总计 115 无法从表格重建（v2 的 36 条未分块标注）。这是文档口径问题，不是编造；若 v3 要按块报告数量，需要补一张 115 条的分块归属表。
2. 12 条 v2 文献是 arXiv 预印本、11 条为 2025-2026 预印本（refs_verified §2 自述），投稿时建议标 [preprint] 或补正式版——审稿风险已知，非事实错误。

---

## 6. (d) AUDIT_REVIEW.md 对审计报告的"确认/修正"逐条复核（48 PASS / 2 FAIL / 3 INFO）

### 6.1 有据的确认（PASS，均有独立复算/原始文件）

| AUDIT_REVIEW 条目 | 我的独立核实 |
|---|---|
| §0.2/§3.1 审计核心指控"(1-alpha)^m 被误当精确值"成立 | 解析 + MC 复算；0.513342 vs 0.719548（m=13, alpha=0.05）；三分布 MC 一致；见 §2.1 |
| §3.1"审计给的两个数字 0.5133/0.7195 正确" | PASS（0.5133421/0.7195484） |
| §3.3 主模型 10 epoch、U-Net 10 epoch | w6_smoke.py argparse default=10；case_unet 归档 meta.json 记录 epochs=10（注意源码 argparse 默认已是 15，见 §6.2） |
| §3.3 psi 误差沿轴增长（step0 ~0.31 -> step12 ~4.11 物理单位） | 从 npz 重算物理残差 sd：[0.306,...,4.108]，13.4 倍，PASS |
| §3.4 第一实现 0.5532±0.0213 / 第二实现 0.5794±0.0346 | 0.55324±0.02127 / 0.57944±0.03458，PASS |
| §3.5 仓库公开、commit 2e29ab9e...、size 491377 KB | GitHub API 实测 public=True、latest commit sha=2e29ab9e69e40a52f903b30e122060c7586287c4（2026-11-27）、size=491377 KB（逐位一致） |
| §4.1 切分随训练 seed 重抽 | 5/5 个 seed 的 Y_cal 精确等于 z-score 后的 psi_train[RandomState(seed).permutation(60000)[:20000]]；seed0/1 的 cal 真值不同；unet 同样不同；仅 Darcy 固定。PASS（原 number-verifier 结论成立） |
| §4.2 psi 前 3 列近零、单调、argmax 恒 12 | 列均值 0 / 1e-6 / 1.006e-4；单调比例 1.0000；argmax=12 比例 1.0000。PASS |
| §4.3 参考文献 36、图 10、表 4+4 | v2 tex 计数 36/10/4/4。PASS |
| §4.4 缺正式检验 | v2 全文 0 处 McNemar/z-test/hypothesis test（"two-proportion"只出现在 CI 半宽句，不是检验）。PASS |
| §8.1 T2 封顶分位数错误、T3 点态 vs QoI、T4 PDF 星号、T5 kappa_ideal=6.4736 | T2 复算 0.75/0.90 反例 PASS；T3 h=0 反例 QoI=0 PASS；T4 pdftotext 实测 Appendix B 逐字出现 **Proposition 3 / **Proposition 4（且 twicedifferentiable / nondegenerate 缺连字符）；T5 6.473553 PASS |
| §8.2 N3 跨 seed 相关 0.43-0.45（loading）/0.84（Darcy） | bootstrap_coverage.csv：max 功能 psi 0.4306、confined 0.4546、equibiaxial 0.4365、shear 0.4425；darcy 0.8403。PASS |
| §8.2 N4 w6_finalize 只校验 seed-0 的 32.10/-8.97 | 代码断言 abs(psi['gap']-32.10)<=0.05、abs(disp['gap']+8.97)<=0.05；文件中无 34.86/0.5532。PASS |
| §8.2 N5 dispY 场层按 1568 列池化、正文写 m=784 | 代码 m=prod(Ytr.shape[1:])=1568；qoi_mask 只选后 784 列。PASS |
| §8.2 N6 confined/shear 实为 11 步 | npz 形状 confined/shear = (N,11)，psi/equibiaxial=(N,13)。PASS |
| §8.2 N7 77.7% 是 argmax 失配率，不是事件差率 | 5-seed 命中率 0.2231（=22.31%），1-命中率=0.7769；local-vs-functional 事件不一致率 5-seed 均值 0.130%（0.05%-0.20% 区间内）。PASS |
| §8.2 N9 U-Net kappa 9.98=kappa(mean alpha*) vs MLP 11.31=逐 seed 均值 | U-Net alpha*=0.0105031、逐 seed kappa 均值 10.3085、kappa(mean alpha*)=9.9786；MLP 逐 seed 均值 11.307。PASS |
| §4.3/journal_spec 中位数 | journal_spec 6 样本 refs 中位 81（不是 brief 的 79.5）；benchmark_paper_stats.csv 的 8 行 CMAME 中位 82；图/表中位 14/4。与 benchmark_verification 的更正一致 |
| §0.5/§5 六维评分方向（39/60 属实，仍在大修带） | 分数是主观判断，无法"复算"；但 36-44 大修带的定性结论与 benchmark_verification 的 37 分复评一致（INFO） |

### 6.2 不成立/需修正的条目

**(d1) FAIL：AUDIT_REVIEW 关于"审计误判 Prop.3 条件界"的判断不成立。** 见 §2.4。数学上条件命题正确，且 v2 psi 数据满足假设（kappa=10.76∈[1,13]）。AUDIT_REVIEW §0.3 第 3 条自己又建议"改写成参考/条件而非定理"，但审计原文已经写的是"条件界"——两条自相矛盾。建议：把 T1 从"审计误判"改为"审计的条件界正确，但条件不普适、且不能解释为单元数"。

**(d2) FAIL：AUDIT_REVIEW §4.5 的机制句"池化分位数只保证平均条目覆盖 >= 1-alpha => 必有条目覆盖 <= 1-alpha"数学上不成立。** 反例：m=2，两个条目覆盖均为 0.96 > 0.95，平均 0.96 >= 0.95，但没有任何条目 <= 0.95。正确可用的论述是：pooled quantile 只约束"平均边际覆盖"，不约束联合/最大值；机制需要 Prop A 的 C_joint <= p <= min_j 上界来写（v3 理论节已这么做）。该句若进 v3 正文会被审稿人抓。

**(d3) FAIL（证据缺口）：AUDIT_REVIEW §4.6 称 v3 新增"calibration-only 诊断，MAE 约 1 pp、比值 0.90-1.14"，但在 audit_v3/ 与 04_prototype/v3_experiments/ 中找不到任何对应产物文件，v2 正文也没有 MAE 陈述。** 当前能支持的最接近数据是 numbers_verification §2.7 的 30/30 迁移检验（median ratio 1.0125、最大 |ratio-1|=15.4%），既没有 0.90-1.14 区间也没有 MAE=1 pp。v3 若保留该贡献点，必须补 E-实验文件并在正文给出数字→文件映射；否则应从贡献清单删除。

**(d4) PARTIAL：AUDIT_REVIEW §0.3 第 2 条对"6.42"的纠正方向正确、措辞过强。** 6.42 = ln(0.7195)/ln(0.95)，正好是 v2 m_eff 定义在 alpha=0.05 处的值（theory_verification 自己也列出 m_eff(0.05)=6.4167）；把它称为"用错误公式反解"在数值上等价但容易引起争论。稳妥写法："审计的 6.42 是 v2 的 m_eff(0.05)，不是 kappa 的参照量；kappa 在交点处的理想参照是 kappa_ideal=6.4736"。

**(d5) INFO：§4.3 仍沿用 brief 的 refs 中位 79.5。** benchmark_verification §6 已更正为 81（journal_spec 6 样本；8 行 CMAME 为 82），AUDIT_REVIEW 未同步，属内部不一致。

**(d6) INFO：§5 评分与 benchmark_verification 的复评相差 1 分。** Clarity 8 vs 7、Reproducibility 5 vs 6；总分区间 35-38 vs 36-38，大修判定一致。对外提交时需要统一口径。

**(d7) INFO：AUDIT_REVIEW 还是 v0.9 骨架。** §3.2（贡献类型逐篇证据）、§3.6 仍是"回填"占位；§8 的回填是摘要级的，不能替代各角色报告本身。lead 在最终对外引用前需补齐，否则不能声称"AUDIT_REVIEW 已逐条核实"。

**(d8) 新增小发现：v2 Appendix B 的 PDF 星号缺陷确认，且同时存在 twicedifferentiable / nondegenerate 缺连字符（与 theory_verification §3.8 一致）。** v3 手写 tex 已改用 amsthm/\textbf，需在编译后复查一次（阶段 3）。

---

## 7. 对 v3 修订的独立建议（按优先级）

1. **回复审稿人/论文中不要写"审计误判 Prop.3"**（§2.4、§6.2 d1）。正确表述："条件界 (1-alpha)^m <= p <= 1-alpha ⇒ 1<=kappa<=m 成立，但该假设不普适（给出 p=1-m*alpha 反例，kappa=U>m），且 kappa 不能解释为有效单元数；正确参照是 kappa_ideal(m)≈m/2。" 这样既保留了对审计的实质性修正，又不会在回复信里留下可被反打的把柄。
2. **v3 理论节的 Prop C 表述已基本正确**（我核对 theory_section.tex 第 308-379 行：U/L、反例、m_eff 不是 count 都写了）；只需把 §6.2 d1 的错误来源从"审计误判"改口径，并把 §4.5 的机制句（d2）从 v3 的 Discussion 中排除。
3. **E6 的 m_eff 可辨识性结论必须带 level-set 约定**（§4.4）：P(ratio>1.3)=0.32（预先固定 level set）vs 0.175（按每 replicate 饱和剔除）。v3 应明确写"level set 由点估计预先固定"，并考虑同时报告数据依赖口径作为敏感性。
4. **E3 的 0.9531 定位保持"经验诊断"**，同时 E3 报告文件路径（local_index_selection.csv）在正文/补充材料引用前修正（§3.3）。
5. **E6 与 Table 3 的"第二实现/第一实现"区分必须保留**（32.38 vs 34.86；0.5794 vs 0.5532），v3 统计节若统一到 E1 新架构族，E6 的旧实现区间应明确标为"v2 归档、第二实现"。
6. **文献**：115 条全部可核（§5）；对外发布前需补分块归属表（5.3-1），并把 holm1979simple 的 PARTIAL 与预印本标记写进 refs_verified 的最终版。
7. **AUDIT_REVIEW 由 lead 升级版本**：补 §3.2/§3.6 证据、统一 79.5→81、统一评分口径、修正 T1/§4.5/§4.6 三条（§6.2）。

---

## 8. 阶段 1 的已知限制（未被验证覆盖的部分）

1. **theory_verification 的 Prop A 19 设计/4e6 样本**：我只重跑了自建的 6 类设计（1.2e6 样本，0 违反），未复现其 19 个设计本身；但其落盘 CSV 的数值结构自洽（joint<=p<=min 上界逐行成立）。
2. **E6 bootstrap CI 的精确值依赖随机流**：我的独立流与归档流差 ≤0.03 pp（正常 MC 噪声）；用归档流可精确复现。总区间用的是 delta-method 的 1.96 正态近似（与归档一致），不是 bootstrap 分位数合并，v3 若升级为分层 bootstrap 应重算。
3. **E3/E6 的"认证覆盖率"统计误差**：E3 的 cert mass vs bound 比较用的是二项半宽（n=2000），我复算的 finite/cert mass 与 bound 的差均远小于 2*binomial SE（如 m=64: 0.9241 vs 0.9181，差 0.60 pp，2SE≈2.3 pp），结论"tight on finite strata"有据。
4. **文献只验证存在性与题录一致性**：没有验证"该文献是否真的支持正文引用的具体论断"（那属于内容级审读，建议阶段 3 抽查 10 条高影响引用）。
5. **未复核 v2 的 73 篇 CMAME PDF 抽取文本、5 篇标杆的页数/图数**：那是 benchmark_verification 的职责，本轮只在 §6.1 复核了它使用的 journal_spec/CSV 数字（81/82/14/4 均一致）。
6. **AUDIT_REVIEW 的"回填"章节是否等同各角色报告**：本轮只按报告本身逐条复核，发现 T1 一条反向问题与 3 条文档不一致（§6.2）；其余 T2-T5、N1-N12 抽验全部成立。

---

## 9. 复现命令（Windows，Python 3.11）

    cd D:\Paper\FEM\05_manuscript\audit_v3\independent
    & 'C:\Program Files\Python311\python.exe' s01_theory.py
    & 'C:\Program Files\Python311\python.exe' s02_e3.py
    & 'C:\Program Files\Python311\python.exe' s03_e6.py
    & 'C:\Program Files\Python311\python.exe' s04_refs.py
    & 'C:\Program Files\Python311\python.exe' s05_audit_review.py

固定随机流：s01 用 default_rng(20261205/3/5/7/11/31/41/2026)；s02 无随机流（确定性）；s03 用 default_rng(20261206/7/8)，另有归档流 20261202 的精确复现检查；s04/s05 无随机流。全部中间结果在 out/，逐条表在 out/s01..s05 *.csv。
重跑 s01 约 2-3 分钟（含 400k MC 与 300 次有限样本模拟），s02 约 1 分钟，s03 约 3-5 分钟（B=2000 配对 bootstrap），s04 约 3-4 分钟（115 条 Crossref/arXiv），s05 约 1 分钟。

---

## 10. 阶段 2/3 的预定工作（**已于本文件 §11–§12 执行，以下为当时计划，保留作对照**）

- **阶段 2**（E1/E2/E1b 完成后）：从 E1 预测 npz 独立重算 Table 4（架构族）与 Table 5（分辨率）全部数值、alpha*/kappa、gap CI；从 E2 npz 重算分辨率敏感性；重点核对 "gap 符号是否对所有架构成立" 与 "kappa 是否随 m 系统变化"。本阶段已写好可复用的独立函数（split conformal、functional coverage、crossing、kappa、paired bootstrap），届时只需替换数据读取路径。
- **阶段 3**（最终稿）：独立重算正文/摘要/表格中至少 40 个数字；检查 PDF 编译产物（页数、图表编号、无占位符、amsthm 正常）；核对 data/code availability 声明与 GitHub 实际内容（当前 sha=2e29ab9e...，size 491377 KB，阶段 3 需重查 tag/内容）；复核 refs 与正文 claim 的对应关系。

---

## 附录：本角色产出文件索引

| 文件 | 内容 |
|---|---|
| audit_v3/independent_verification.md | 本报告 |
| audit_v3/independent/s01_theory.py | 理论命题 A/B/C/D、Prop.1、封顶分位数、条件界争议的独立复算 |
| audit_v3/independent/s02_e3.py | E3 全部关键量从 npz 的独立重算与比对 |
| audit_v3/independent/s03_e6.py | E6 点估计/bootstrap/alpha*/kappa/m_eff 的独立重算与比对 |
| audit_v3/independent/s04_refs.py | 115 条文献 Crossref/arXiv 全查 + 30 条详查 + v3 bib 一致性 |
| audit_v3/independent/s05_audit_review.py | AUDIT_REVIEW 53 条逐条复核 |
| audit_v3/independent/s00_*.py | 数据/结构探查辅助脚本 |
| audit_v3/independent/out/s01_theory_table.csv | 78 条：claimed / recomputed / abs_dev / tol / verdict |
| audit_v3/independent/out/s02_e3_table.csv | 96 条 E3 比对 |
| audit_v3/independent/out/s03_e6_table.csv | 95 条 E6 比对；s03_e6_boot.csv 为 5 case bootstrap CI |
| audit_v3/independent/out/s04_refs_table.csv | 115 条文献逐条核查；s04_refs_check.json 含 30 样本与统计 |
| audit_v3/independent/out/s05_audit_review.csv | AUDIT_REVIEW 53 条核查 |
| audit_v3/independent/s06_stage2.py | tab_main/tab_arch 的预测级独立重算（34 个 E1 run） |
| audit_v3/independent/s06b_stage2.py | tab_mech/tab_diag/tab_uncertainty 预测级重算 + E1b/E2/E3v3/E4 源级核对 |
| audit_v3/independent/s08_stage3.py | numbers.tex/正文 70 条数字 + PDF + Data availability + AUDIT_REVIEW |
| audit_v3/independent/out/s06_part1_table.csv、s06_part2_table.csv | 阶段 2 逐条核对（79 + 564 条） |
| audit_v3/independent/out/s08_claims.csv | 阶段 3 逐条核对（98 条） |
| audit_v3/independent/out/v3_snapshot_hashes.json | 冻结稿快照 hash（manuscript.tex/pdf/numbers/tables/code-out） |


---

## 11. 阶段 2：v3 表格的独立重算（20:42–21:15 冻结稿）

### 11.1 前置事实：归档预测的可用性（独立核实的第一个问题）

阶段 2 的任务是从 E1/E2 归档预测独立重算表格。实际盘点（04_prototype/v3_experiments/*/results/preds/、GitHub 仓库 v3/、07_GitHub/v3/MANIFEST_v3.csv 三处交叉核对）：

| 实验 | 应有预测文件 | 本地归档 | 公开仓库 | 后果 |
|---|---:|---:|---:|---|
| E1 架构族 | 50（5 架构 × 2 目标 × 5 seed） | **34** | 0（仓库无 v3 预测 npz） | A4-FNO dispY 全缺、A5-DeepONet 两个目标全缺、A4-FNO psi 缺 seed1；这 16 个 run 无法从预测独立重算 |
| E1b 外部算例 | 20 run | **0**（仅 seed0 的 smoke 预测） | 0 | tab_external 无法从预测重算，只能对 E1b 自己的 CSV 做源级一致性核验 |
| E2 分辨率 | 约 36 run | **0**（仅 6 个 smoke 预测） | 0（仅 CSV） | tab_resolution 无法从预测重算 |
| E3 v3（E1b Darcy 模型） | 5 模型 | **0** | 0 | tab_local 无法从预测重算 |
| E4 FE 决策 | 5 模型 | **0**（仅 e4_curves.npz 曲线） | 0 | tab_decision 无法从预测重算 |

因此本轮独立重算覆盖：tab_main 全部 4 行、tab_arch 中 A1/A2/A3 全部及 A4-psi（4/5 seed）、tab_mech 全部 20 行、tab_diag 全部 20 行、tab_uncertainty 中 A1/A2/A3 的 6 行（剩余 A4/A5/外部行只做源级核对）、tab_ideal 全部。其余表格只能对冻结 CSV/JSON 做"源级一致性"核验（即验证表格数值可从冻结 CSV 复现），不能算独立重算——这一点必须在 Data availability 的表述里如实反映（见 12.3 的 FAIL）。

### 11.2 逐表结论

| 表 | 检查项 | PASS | PARTIAL/FAIL（真实问题） | 判定 |
|---|---:|---:|---|---|
| tab_main | 4 行 × 4 数值 | 16/16 | 无 | **PASS**：独立重算 0.6883(0.0101)/0.9023/+21.406(1.339) 等与表完全一致 |
| tab_arch | 5 行 × 6 数值 | 31/36 | RMSE 列 5/5 行全部是旧值；rho 列定义混杂，dispY 的 A2/A3/A4 与独立 cal-RMS 不符；A5 dispY 的 rho 为 "--"（未核） | **FAIL（需修）** |
| tab_resolution | 10 行 | 10 行现在存在（21:05 已补），与 E2 aggregate 一致 | MLP dispY m=784 的 gap −9.6 与 Table 3/4 的 −9.99 内部矛盾；E2 summary 自称 m=784 "re-used from E1" 但 aggregate n=3 且值 −9.567，自相矛盾 | **FAIL（内部不一致）** |
| tab_local | 3 行 × 8 值 | 24/24（对 E3 v3 源 CSV） | 无法从预测独立重算（E1b 预测未归档） | 源级一致，独立重算不可行 |
| tab_external | 4 行 × 4 值 | 16/16（对 E1b CSV，含 1 位小数舍入） | caption 写 "exponent is the median over seeds"，但表值等于 kappa(mean α*)：7.89/8.78/7.52（median 版本为 8.07/8.69/7.65）→ caption 与计算不符 | 源级 PASS，caption 需改 |
| tab_mech | 20 行 × 7 值 | **140/140** | 无 | **PASS**：q_pool/q_jstar/p/C_joint/UB/UB−p/index 全部独立复现 |
| tab_diag | 20 行 | 160/175 | predicted crossing/ratio 对独立 MC 流敏感：20 行中 5 行 ratio 偏差 0.03–0.08（MAE 与 measured crossing 均 PASS） | 基本 PASS，需注明 MC 流 |
| tab_decision | 7 值 | 7/7（对 E4 summary） | 无法从预测独立重算；"1.94 = width deficit" 的旧措辞已改，现文"costs a factor of 1.94 in width"与 c* 定义一致 | 源级 PASS |
| tab_uncertainty | A1/A2/A3 6 行 | 6 行 × 5 值全部（差异 ≤0.03 pp/≤0.2） | A4/A5/外部行只能对 E6 v3 CSV 核对（全部一致） | **PASS** |
| tab_ideal | 4 行 × 3 值 | 12/12 | 无 | **PASS**（6.47/24.47/97.97/391.97；joint-reading ratio 2.01/2.00/2.00/2.00） |
| tab_1/tab_checklist/tab_twoimpl | 定义表 | n/a | tab_twoimpl 仍是 57 B 占位且未被 manuscript 引用 | 非数值问题 |

### 11.3 需修改的表格缺陷（按严重度）

1. **tab_arch 的 Test RMSE 列整列过期。** 表值 vs 冻结 E1 五种子均值：A1 0.0246 vs 0.0252；A2 0.0166 vs 0.0164；A3 0.0095 vs 0.0101；A4 0.0163 vs 0.0169；A5 0.0155 vs 0.0151。表由 19:55 的 v3/code/out/model_quality.csv 生成，而 E1 在 20:22 才冻结最终结果（A3/A4 等 seed 在 19:50–20:09 被重跑）。**建议**：从 E1 frozen model_quality.csv 重生成该列（5 个值），并同步 tab_arch 生成脚本的输入。
2. **tab_arch 的 rho 列混用了两种定义。** caption 定义"largest per-entry residual scale / pooled"（= analysis_main 的 calibration-RMS 比，我的独立复算：psi A1 2.513/A2 2.486/A3 2.433/A4 2.502；dispY A1 1.494/A2 3.774/A3 3.748）；表值 psi 为 2.50/2.47/2.42/2.50/2.46（与 test-based E1 max_site_sigma_ratio 一致），dispY 为 1.50/3.76/3.82/3.38/--（A2/A3 接近 cal-RMS 但过期，A4 两者都不符）。**建议**：选定一种定义（建议 cal-RMS，与 caption 一致），从冻结预测重算全部 5×2 值并写入生成脚本。
3. **A5 dispY 的 rho 缺值 "--"**：因为 A5 dispY 预测未归档。若无法补预测，应在 caption 说明该单元不可得（而不是空单元格），否则审稿人会当作数据缺失。
4. **tab_resolution 的 m=784 行与主表矛盾（−9.6 vs −9.99）。** E2 的 aggregate 记录 m=784 gap = −9.567（n=3），而 E1 冻结值 −9.994（n=5），且 E2 summary 自述 m=784 "re-used from E1"。三项事实互不一致。**建议**：要么用 E1 的 −9.99 覆盖该行并在 caption 注明"m=784 取自 E1"，要么明确说明 E2 在 m=784 也做了 3-seed 重训（并改 E2 summary 的 re-used 说法）。
5. **tab_external caption 的 "median over seeds" 与表值（kappa(mean α*)）不符**：表 1.82/7.89/8.78/7.52 = kappa(mean α*)，median 口径为 1.84/8.07/8.69/7.65。改 caption 或改计算，二者取一。
6. tab_diag 的固定 MC 流（每 run 同一 rng seed 12345）使 predicted crossing/ratio 可复现但不稳健：独立流下 ratio 最大偏移 0.08，仍在正文"11%"声称附近但会改变单行数字。建议 tab_diag 只报告 MAE 与 measured crossing（这两项稳定），把 predicted crossing 差值放到正文区间表述。

---

## 12. 阶段 3：正文/摘要数字、PDF、Data availability、AUDIT_REVIEW（冻结稿核验）

**核验快照**：2026-12-01 21:12（Asia/Shanghai）。manuscript.tex 122,033 B，sha256 1580642bc9701c0f…；manuscript.pdf 934,019 B，sha256 3d62e7afb05ab7bd…；numbers.tex 4,236 B，sha256 9f2500e493e9c3a4…。冻结稿最后一次修改为 21:09（lead 在阶段 2 开始后又做了一轮修订，见 12.4 的残留项）。

### 12.1 数字复核（numbers.tex 47 条 + 正文/摘要 23 条 = 70 条）

结果：**PASS 71（含 5 条 INFO 中可核部分）、FAIL 21、PARTIAL 1**（s08 明细 out/s08_claims.csv）。下面列出真正需要修改的条目（其余全部复算一致）：

| 条目 | 位置/宏 | 声称 | 独立复算（冻结源） | 判定 |
|---|---|---|---:|---|
| 场覆盖 psi | \fieldcov | 0.9511 | **0.95068**（E1 aggregate field_marginal_cov_mean；E6 v3 同值） | FAIL |
| 场覆盖 dispY | 正文 0.9508 | 0.9508 | **0.951688**（同上） | FAIL |
| 场覆盖 sd | \fieldcovsd 及正文 | 0.0008 / 0.0006 | **0.000375 / 0.000168** | FAIL（约 2–3.6 倍） |
| 最大场偏差 | \fielddevmax 正文 | 0.54 pp | 全 runs 最大 **0.684 pp**（α=0.25, A5 psi seed2）；α=0.08 处最大 0.449；A1 最大 0.405 | FAIL |
| α≤0.08 场偏差 | 正文 | 0.33 pp | 全 runs **0.449 pp**；A1 0.262 | FAIL |
| 平均偏移 | 正文 | 0.11 pp（最松 level） | A1 mean 0.141；all-runs 0.123 | PARTIAL（措辞/口径） |
| dispY 宽度比 | \dispwidth | 38.5 | **37.533**（E1 aggregate；out summary 同值） | FAIL |
| 两定义 QoI 覆盖 | \twodefqoi 及正文 | 0.9985 | **1.0000**（E1，dispY max @0.05；E6 v3 同值） | FAIL |
| 两定义 simultaneous | 正文（21:09 已改） | 0.012 | 0.0119 ✓ | PASS |
| 两定义因子 | 正文 | 80 | 84.0 | PASS（"eighty"合理） |
| 两定义所需 level 比 | 正文 + \twodefratio | ">450" | 只能给出 **>11**（QoI crossing 在 1e-4 网格点以下） | FAIL（无源支持） |
| Figure 6 caption | fig:twodef | "simultaneous coverage 0.033" | **0.0119**（simultaneous @0.05，A1 dispY，E1 frozen） | FAIL（caption 未同步正文） |
| Discussion | 正文 | "factor of thirty" | 84（应为 eighty） | FAIL（未同步正文） |
| κ 的 sd | \kappasd | 0.33 | E6 v3 kappa_seed_sd = **0.276**；E1 per-seed kappa sd = 0.276 | PARTIAL |
| α* 的 sd | \astarsd | 0.04×10−2 | 0.0441×10−2（四舍五入到 0.04 ✓） | PASS（舍入内） |
| 诊断"within 11%" | 正文 | 11% | 最大偏离 **12.33%**（diag psi ratio min 0.877） | PARTIAL（1.3 pp） |
| 诊断 ratio 宏 | \diagratiomin/max | 0.90/1.14 | diag.csv psi ratio 0.877–1.063 | PARTIAL（宏未被正文引用，但有源不符） |
| 运行时间占位符 | \runtime | X | 正文未使用 \runtime（只用了 \runtimefam/"86 minutes on four workers"）；numbers.tex 仍留 placeholder X | FAIL（文档卫生） |
| 页数 | AUDIT_REVIEW §11 | 64 | 最终 PDF **65** 页 | FAIL（快照过期） |

已确认 PASS 的关键项（举例）：69%（0.68828 vs 0.6883）、+21.41（21.406）、−9.99（−9.994）、κ 8.11（8.1114）、1−α*=98.71%（98.705%）、收紧 3.88×（3.875×）、50 倍宽度比 37.533/0.75… 中的 46% 窄于直接区间（0.543）、外部 20.44/22.78/20.91 与 0.9084/−0.07、E3 0.932/0.920/0.969/0.172、FE 0.92%/0.08%/2.48%/4.16%/8.56%/1.94/0.554/0.903、机制段 0.03→6.7、pooled 2.87、ratio 2.34、adaptive 0.689/0.945/0.969、诊断 MAE 0.4/max 0.7、文献 115、图表数 14/12、FE 求解器验证 2.9813/2.2665/−2.29%/2.4e-13 等。

### 12.2 PDF 编译产物

- 页数 **65**；编号图 **14**（1–14，连续）；编号表 **12**（1–12，连续）。
- **无 "??" 未定义引用、无 placeholder 字符串、无 LaTeX undefined reference/citation warning**（manuscript.log 中 0 条）。
- Table 4（架构族）在 PDF 中 **5 行**（A1–A5，21:00 后已补）；Table 5（分辨率）**10 行**（21:05 后已补，不再是空表）；Table 6（local-index）**3 行**。
- 仍需注意：Fig. 6 caption 的 0.033 与正文 0.012 不一致（见 12.1）；Table 4 的 RMSE/rho 列问题（见 11.3）已进入 PDF。

### 12.3 Data availability / 仓库核验

GitHub：仓库 keltis8012/fem-coverage-reproducibility 为公开仓库；commit 0644c36348d77e49438fd0354554c373e420088f 存在，tag **v3.0** 指向该 commit（20:47 用 GitHub API 核实；21:10 后 API 被限流，用 20:47 的树快照与 07_GitHub/v3 的 139 文件全量 hash 一致性交叉确认）。但：

| 声称（正文 Data and code availability / Appendix A.3） | 仓库实际 | 判定 |
|---|---|---|
| archive contains code/verify/consistency_check.py | **不存在**（MANIFEST_v3.csv 138 条中无 code/verify/*） | FAIL |
| archive contains code/verify/reproduce_all.sh | **不存在** | FAIL |
| "the calibration and test predictions ... are archived" | v3 只有 results/e4/e4_curves.npz 与 data/fe_sample_200.npz；**没有 E1/E1b/E2/E4 的逐样本预测 npz**（MANIFEST 交叉确认） | FAIL |
| "the plate-with-hole dataset generated for this paper ... archived" | 只有 data/fe_sample_200.npz（200 样本，5.9 MB）；6000 样本数据集未归档 | FAIL |
| "under the tag v3.0 (commit 0644c36)" | tag/commit 存在，但**最终 manuscript.tex/PDF/10 张表/3 张图在 21:00–21:09 又被修改**，且 07_GitHub/v3 staging 在 21:09 重新同步（最终本地文件与 staging 44/44 一致）。commit 0644c36 的树是 20:42 的旧版，**不包含最终 PDF** | FAIL（需重新推送并更新 commit/tag） |

结论：Data availability 的 4 条子声明中 3 条与仓库实际不符，1 条（tag/commit 一致性）成立但指向的是旧快照。建议：(i) 把 code/verify/* 与至少 E1/E2/E4 的逐样本预测（或明确的生成脚本+数据获取流程）真正加入发布包；(ii) 全量 FE 数据集要么发布、要么改写为"200-sample smoke subset is released; the full 6,000-sample set is available from the authors"；(iii) 重新 push 后把正文里的 commit/tag 改成新值，并在 MANIFEST 里登记最终 PDF/表格的 hash。

### 12.4 最终 AUDIT_REVIEW 的复核

- §10 三项更正**已落实**：10.1 撤回"审计误判 Prop.3 条件界"（含"该指控不成立"）、10.2 修正 §4.5 机制句、10.3 补挂 diag_and_bound.py/diag.csv 证据。✓
- §11 快照数字抽验：ψ gap +21.41 ✓、FE gap +34.84 ✓、E3 认证 0.9322 ≥ 0.9204 ✓、external +20.44 ✓、Darcy −0.07 ✓；**页数 64 与最终 PDF 65 不一致**（表格补行后页数增加，快照未更新）。
- 残留问题：§0.3/§6.2/§8.1(T1) 仍保留旧的"审计误判/表述错误"措辞，虽被 §10 声明"替换"，但正文没有就地加指向 §10 的注释，读者会读到互相矛盾的两处结论。建议在这三处各加一句"（更正见 §10.1）"。
- §5 评分与 benchmark_verification 的差 1 分问题（Clarity 8 vs 7、Repro 5 vs 6）在最终版仍未统一。

---

## 13. 阶段 2/3 的总判定与处置建议（按严重度）

**P0（投稿前必须修）**
1. Data availability 三处不实 + commit 指向旧快照（12.3）：这是审稿人一查即穿的可复现性问题，必须重发归档并更新 commit/tag。
2. tab_arch 的 RMSE 列整列旧值、rho 列定义混杂/过期（11.3-1/2）：一列 5 个数全部与冻结结果不符，审稿人对照正文"2.5/5.6 倍"时可能发现。
3. 正文/图注/讨论的三处两定义数字互相矛盾（0.012 vs 0.033、eighty vs thirty、450 无源支持）以及 QoI 覆盖 0.9985 vs 1.0000（12.1）：同一段文字内自相矛盾。
4. 场覆盖与场偏差数字（0.9511/0.9508、0.54/0.33、sd 0.0008/0.0006）与冻结 E1/E6 不符（12.1）。

**P1（强烈建议修）**
5. tab_resolution 的 m=784 行与主表矛盾（−9.6 vs −9.99），且 E2 summary 与 aggregate 自相矛盾（11.3-4）。
6. tab_external caption 的 median 措辞与计算不符（11.3-5）。
7. \dispwidth=38.5、\kappasd=0.33、诊断 11%→12.3% 等小偏差（12.1）。
8. AUDIT_REVIEW §11 页数 64→65，以及 §0/§6/§8 旧措辞未加就地指向（12.4）。

**P2（文档卫生）**
9. numbers.tex 的 \runtime{X}、\platetest{700}、\platefa{0.0} 等未使用/占位宏应删除。
10. tab_twoimpl 占位表未被引用，可从 tables/ 移除。
11. tab_arch A5 dispY rho 的 "--" 应配 caption 说明。

---

## 14. 本轮复现说明（阶段 2/3）

    cd D:\Paper\FEM\05_manuscript\audit_v3\independent
    & 'C:\Program Files\Python311\python.exe' s06_stage2.py      # tab_main / tab_arch 的预测级重算（34 个 E1 run）
    & 'C:\Program Files\Python311\python.exe' s06b_stage2.py     # tab_mech / tab_diag / tab_uncertainty 预测级重算 + E1b/E2/E3/E4 源级核对
    & 'C:\Program Files\Python311\python.exe' s08_stage3.py      # numbers.tex/正文 70 条数字、PDF、Data availability、AUDIT_REVIEW

中间结果：out/s06_stage2_part1.json、s06_stage2_part2.json、s08_stage3_final.json、s06_part1/2_table.csv、s08_claims.csv。阶段 2 共 643 条检查（s06a 79 + s06b 564），阶段 3 共 98 条检查（s08）。核验快照 hash 与时间见 §12 开头与 out/v3_snapshot_hashes.json。

**残余限制**：E1b/E2/E3-v3/E4 的逐样本预测不在本地也不在公开仓库，因此这四张表只能做"源级可复现"（表格→冻结 CSV→实验脚本字段）核验，不能做预测级独立重算；阶段 3 的 Data availability FAIL 也正是由这一缺口直接导致。


---

## 15. 外部审稿意见修复项的独立复核（2026-12-01 22:20，目标版本 tag v3.0 / commit d965956）

**复核对象与快照**：lead 指定版本为 tag **v3.0 → commit d9659564401a32f2795a72609f5d9f515c1fe4c7**。我用 GitHub API 核实 tag 指向该 commit，并从该 commit 下载 v3 包（manuscript/、tables/、code/、reproduce_all.sh、manuscript.pdf，共 32 个文件）到 audit_v3/independent/out/commit_v3/，所有下列行号均指该快照的 manuscript.tex（122,743 B）。commit 的 manuscript.pdf 为 **64 页**（sha256 ade5c6bd735401ea…）。

**重要状态说明**：核对时发现本地工作树在 22:17–22:18 又被重建过（manuscript.tex 123,333 B、manuscript.pdf **65 页** 861,087 B、supplement.pdf **9 页**、tab_resolution 已改成 12 行 6 个 psi 单元、supplement 输入 11 张 S 表）。本地工作树**已不等于** tag v3.0 的 22:04 构建。本 §15 的结论针对 tag v3.0（lead 声明的版本）；如果 22:18 的本地修改是最终稿，需要重新 push/re-tag 后再复核一次。

### 15.1 11 项逐条结论（PASS 8 / FAIL 3）

| # | 复核项 | 结论 | 证据（tag 快照） |
|---|---|---|---|
| 1 | κ 二值只有 8.11 与 1.25 | **PASS** | manuscript.tex 中无 11.3/1.75/11.31（正则全查 + PDF 全文）；numbers.tex: \kappaval=8.11、\kapparatio=1.25；8.1114/6.473553=1.2530 舍入 1.25；正文行 412 用 \kappaval，行 238/263/613 用宏，无硬编码 |
| 2 | FE 划分 6000/4000/1000/1000 | **PASS** | e4_summary.json meta: n=6000, n_fit=4000, n_cal=1000, n_test=1000；numbers.tex: \nsamp=6000,\nfit=4000,\ncal=1000,\ntest=1000；正文行 562 用这四个宏描述切分 |
| 3 | 宽度措辞 about half the width | **PASS** | 正文行 381 gives about half the width needed in one case and thirty-eight times ... in the other；\refwidth=0.543；行 428 的 46\% narrower 与 1−0.543=0.457 一致；\dispwidth=37.5 与 thirty-eight times 一致（37.5 舍入到 38） |
| 4 | Prop C(iv) 方向一致 | **PASS** | 正文行 253 if P(e_{j*}>q(α))≥α/2, as site-wise normalisation ...；附录 B.4 行 705 p(α*)≤P(e≤q)=1−P(e>q)≤1−α*/2 under the stated excess-probability condition，方向与 ≥ 假设自洽；全文无残留 ≤α/2 假设（Corollary A.2 的对称性版本 P(|e|>q)=α 是另一条，正确） |
| 5 | 复现链 | **FAIL（部分通过）** | 通过：code/fill_numbers.py、make_figs_layout.py、make_supp_tables.py、verify.py、reproduce_all.sh 都存在；reproduce_all 有 set -e、无 2>/dev/null / 无 || true / 无 set +e；链含 fill_numbers/make_tables/make_figs/_layout/_supp/make_bib/verify。失败：(a) README 手写序列漏掉 make_figs_layout.py 与 make_supp_tables.py；(b) 发布包布局与脚本假设不一致：fill_numbers.py 写 V3/numbers.tex（包内为 v3/manuscript/numbers.tex）、make_tables.py 写 V3/tables（包内为 v3/manuscript/tables）、reproduce_all.sh 在 v3/ 下执行 pdflatex manuscript.tex（包内为 v3/manuscript/manuscript.tex）。实测（源树副本）：fill_numbers 重生成 numbers.tex 的 103 个宏与冻结版 0 处不同；make_tables 重生成 21 张表与冻结版逐字节相同；make_bib 输出 hash 相同。即数据到宏/表/文献的重生成成立，但下载发布包后跑 ./reproduce_all.sh 按包内路径跑不通 |
| 6 | 版本声明自洽（以 tag v3.0 为权威） | **FAIL** | tag v3.0 → d965956 ✓（API）；但 FINAL_REPORT.md 写 v3 主稿（LaTeX 源 + 65 页 PDF），tag 的 manuscript.pdf 是 64 页；INDEPENDENT_V3_EVALUATION.md 仍写 实际 65 页、v3.0 commit 9c6d0b0（旧 commit）；FINAL_REPORT 的备份口径写 _BACKUP_FEM_v3_20261201_204421（20:44 快照），而最新备份 _BACKUP_FEM_v3_FINAL_20261201_212757 的 manuscript.pdf hash=3c373bcf… 也不等于 tag 的 ade5c6bd…，即 tag v3.0 的 22:04 构建没有任何备份。三份文档的页数/commit/备份口径互不一致 |
| 7 | theory_section 旧草稿移出 v3 | **PASS** | v3/ 根目录无 theory_section.tex；草稿在 audit_v3/archive/theory_section_draft_v0.tex（24,280 B）；manuscript.tex 无 \input/\include theory_section；tag 仓库 v3/ 下也无 theory_section 文件（草稿仅本地 audit 保存） |
| 8 | Prop B 渐近二阶项 | **PASS** | 正文行 220 α*_ideal=2L/m−L²/m²+O(m⁻³)、行 222 κ_ideal=m/2−L/4+O(m⁻¹)；附录 B.3 行 695 明确 a=L/m−L²/(2m²)+O(m⁻³) 并给出展开推导（m(−a−a²/2−a³/3+…) 与 e^{−L}=1−L+… 匹配）；两处一致 |
| 9 | E7 诊断宏使用且口径正确 | **PASS** | \diagmae/\diagmaemax 在行 591 使用（mean absolute error of 0.4 coverage points ... largest 0.7）；\diagratiomin/\diagratiomax 在行 593 使用（quantile ratios between 0.28 and 1.16）；值 vs code/out/diag.csv：psi MAE mean 0.3899→0.4、max 0.7173→0.7、dispY ratio 0.2833→0.28 与 1.1644→1.16，全部在显示精度内；within 13% vs 最大偏离 12.33% 一致；空间轴 5 to 8 points vs 4.52–8.07（下沿取整到 5） |
| 10 | tab_resolution 与正文一致 | **FAIL（m=784 已修，psi 行仍有脚本 bug）** | m=784 dispY 行现为 −10.0/−9.1，与主表 −9.99/−9.14 一致 ✓；正文行 491 明确 m=784 的单元是五种子 E1 单元、更粗的单元用三种子协议 ✓；但 tag 快照的 tab_resolution.tex 中 psi 四行 gap 全部为 −9.3（应为 +20.9/+16.8→+17.5/+22.3/+17.9→+17.5）：根因是 code/make_tables.py 的 psi 循环误用上一轮 dispY 循环遗留变量 gd（正确应为 gp），把 A2_CNN dispY m=49 的 −9.3 写进四行；且 caption 仍写 Three seeds per cell，与正文 m=784 五种子矛盾。另：本地 22:17 工作树已把该表改为 12 行（拆分 psi7 subsample/retrain，gap 恢复 +20.9/+16.8/+17.5/+22.3/+17.9/+17.5），但该修复未进 tag d965956 |
| 11 | 文献修正与 0 编造 | **PASS** | manuscript_bib.tex 115 条，正文 115 个 cite key，全部一一对应（0 missing/0 uncited）；79 个 DOI 全部经 Crossref 解析、33 个 arXiv 全部解析，title-cover 相似度全部 ≥0.8（0 处失败）；3 条 URL-only（shafer2008tutorial、holm1979simple、srivastava2014dropout）为真实教程/论文 URL。点名条目：guan2023localized = Biometrika 110 (2023) 33–50（Crossref issued=2022，为 online-first 年份；卷期 2023 正确）、dehaan2006extreme 2 作者 ✓、pickands1975statistical 1 作者 ✓、naeini2015obtaining 3 作者 ✓、stocker2025gentle 4 作者 ✓（Stocker, Małgorzewicz, Fontana, Ben Taieb, arXiv:2511.13608） |

### 15.2 排版复核（tag 快照的 manuscript.pdf，64 页）

- 页数 **64**（与 lead 声明一致；FINAL_REPORT 的 65 与本地 22:18 的 65 都不对应 tag）。
- 图 **14** 张（编号 1–14 连续）、表 **12** 张（编号 1–12 连续）。
- 无 ?? 未定义引用（全文 0 次）、无 placeholder 字符串、无 Markdown 星号。
- Overfull \hbox：在 22:04 构建的 manuscript.log（tag 对应构建）中 6 条，最大 **2.61 pt**，全部 ≤5 pt；supplement.log 0 条 → 无 overfull >5pt。
- 孤立标题：用 pdftotext 分页检查每页最后一行是否为章节标题，0 处。
- 图表 caption：14 个 \includegraphics 目标全部存在；12 张表文件全部存在；所有 caption 的前 28 字符都能在 PDF 文本中找到（格式差异已归一化）→ 无 caption 与内容错配、无图表缺失。
- Supplement：tag 中只有 supplement.tex（无 supplement.pdf），其 \input 的 S1–S7 七张表在 tag 中都存在 → S1–S7 结构 PASS；supplement.pdf 5 页是 22:09 时工作树 22:04 构建的实测值，但 supplement.pdf 没有进 tag v3.0 仓库；本地 22:18 重建后为 9 页（S3a/b、S4a–d 拆分）→ 归档与页数声明需在下次 push 时一并更新。

### 15.3 遗留问题（11 项之外，但会影响审稿）

1. **factor of 450 仍在 tag 正文行 435**（differ by more than a factor of 450）：冻结数据只能支持 >11（QoI 的 90% crossing 在 1e-4 网格点以下，无解），无法支持 450；\twodefratio=450 也仍在 numbers.tex。这是 §12 已报的 P0 残留，tag 未修。
2. Discussion 行 649 more than two orders of magnitude in the level needed：同理只能支持 >11（一个数量级余量），除非把 QoI 所需 level 另行定义并给出依据。
3. tab_resolution 的 Three seeds per cell caption 与 m=784 五种子混排（见 item 10）。
4. Data availability 的 code/verify/* 与逐样本预测缺口（§12.3）本轮未复查是否已补，tag 中是否仍缺需下一轮确认。

### 15.4 复现命令

    python audit_v3/independent/s17_fetch_commit.py
    python audit_v3/independent/s18_commit_checks.py
    python audit_v3/independent/s12_refs.py
    python audit_v3/independent/s14_repro_local.py
    python audit_v3/independent/s15_pkg_test.py

**总判定**：11 项中 **8 PASS / 3 FAIL**（item 5 复现链、item 6 版本声明、item 10 tab_resolution psi 行）；排版 8/8 PASS（64 页、14 图、12 表、无 overfull>5pt、无孤立标题、无 ??、无 placeholder、caption 一致）。若把本地 22:18 的修改（11 张 S 表结构 + tab_resolution 12 行修复 + 65 页 PDF）作为最终稿，必须重新 push、重打 tag v3.0（或 v3.1），并同步 FINAL_REPORT/INDEPENDENT 的页数、commit、备份口径后再复核；否则审稿人拉取的 tag 版本仍含 item 10 的 psi 行数字 bug。


---

## 16. 新 tag（v3.0 = commit ab8bc7d8）复核与"是否可作终版"结论（2026-12-01 23:10）

**目标版本**：GitHub tag **v3.0 → commit ab8bc7d858bc672bf6a1d37eeccd8fb9d03df7a4**（推送时间 2026-12-01T14:52:38Z，即北京时间 22:52），v3 包 283 个 blob，布局已改为与源树同构（v3/manuscript.tex、v3/tables/、v3/figs/、v3/code/、v3/results/、v3/supplement.tex/pdf、v3/reproduce_all.sh；v3/manuscript/ 旧目录已删除）。
**核对方式**：本地 05_manuscript/v3 的 39 个关键文件（manuscript.tex、numbers.tex、manuscript_bib.tex、supplement.tex/pdf、manuscript.pdf、tables/*.tex、code/*.py、reproduce_all.sh、README）与 tag 树的 git blob 逐一相同（39/39，0 差异），因此下列文件级检查等同 tag 检查；被删除的 results/ 目录用本地实验产物的对应文件重建，其中 27 个关键 CSV/JSON 与 tag blob 逐一相同（out/s26 结果），所以重建包对链式测试是忠实的。
（codeload 打包下载实测仅约 23 KB/s，14.4 MB 需 >10 分钟且多次连接重置，故改用上述"本地同构文件 + blob 校验过的 results"重建；这是唯一的方法偏差，不影响任何源码级结论。）

### 16.1 上一轮 3 个 FAIL 的重核

**FAIL 5（复现链）→ 部分修复，仍有 1 个阻塞缺陷（结论：FAIL）**
- 通过：8 个生成脚本（fill_numbers、make_tables、make_figs、make_figs_extra、make_figs_layout、make_supp_tables、make_bib、verify）全部 exit 0；fill_numbers.py 重生成的 numbers.tex 与 tag 版 byte 相同（sha256 3e2c3caf…）；make_bib.py 输出与 tag 版 byte 相同；verify.py 22/22 PASS、exit 0；27/27 图文件存在且文件大小与 tag 一致（fig01 为示意图、不由链生成）；3 遍 LaTeX 全部 exit 0；0 LaTeX error、overfull 最大 2.61 pt（无 >5pt）。
- 失败（关键）：发布包内整链跑通并不会生成正确的表。tag 的 code 里仍有 3 处硬编码的 ROOT/04_prototype/... 路径没有包内回退：
  - code/make_tables.py:165 E2DIR = os.path.join(ROOT, "04_prototype", ..., "E2_resolution", "results")
  - code/make_tables.py:236 E1B = os.path.join(ROOT, "04_prototype", ..., "E1b_ext", "results")
  - code/make_supp_tables.py:141 e6 = rd(os.path.join(E, "E6_stats", "results_v3", "e6_v3_gap_ci.csv"))
  在发布包布局下 ROOT=v3 的父目录，不存在 04_prototype，于是这些输入被静默当空：tab_resolution.tex 变成 +nan/--（仅 784 行用 summary 里的 E1 值），tab_external.tex 变成 0 数据行，s6_uncertainty.tex 变成 0 数据行；3 遍 LaTeX 仍然 exit 0，最终 manuscript.pdf 变成 64 页（tag 是 65 页），正文-表格错位。这正是 set -e 不报错但结果错：rd() 找不到文件只返回空列表，不抛错。
- 修复验证：在重建包中只加 3 行 _first(...) 包内回退（E2DIR、E1B、e6 三处），重跑 make_tables + make_supp_tables + LaTeX 后，23/23 张表与 tag byte 相同、manuscript 65 页、supplement 9 页，且重编译 PDF 的 pdftotext 文本与 tag PDF 完全相等（相似度 1.0），0 error、overfull 仍 2.61 pt。→ 结论：链的修复只差这 3 行，但当前 tag 的发布包仍不能复现自己；同时建议 rd() 对缺失输入改为 fail-fast（至少打印 FAIL 并 exit≠0），否则 set -e 形同虚设。
- 另：README（tag 版）的 Script 序列已补 make_figs_layout.py、make_supp_tables.py ✓，但注释仍写 "supplementary tables S1-S7"（实际 S1–S11），是残留笔误。

**FAIL 6（版本口径）→ 仍有不一致（结论：FAIL）**
- FINAL_REPORT.md：已写 65 页 PDF ✓；commit 写"最终 commit 见 tag v3.0"（以 tag 为准，可接受）；但没有 supplement 9 页的表述（lead 所说的"补充材料 9 页"未写入），也没有 REVIEW_RESPONSE 所称的 §5.1；备份行仍写 _BACKUP_FEM_v3_20261201_204421（20:44 快照）。
- REVIEW_RESPONSE.md（tag 内 audit/REVIEW_RESPONSE.md）：开头仍写 "manuscript.pdf 64 页 + supplement.pdf 5 页；tag v3.0 → commit d9659564"，与当前 tag 的 65 页/9 页/ab8bc7d8 不符；正文"FINAL_REPORT 页数改 64"与 FINAL_REPORT 的 65 页矛盾；"新增 supplement.pdf 5 页（S1–S7）"与实际的 9 页/S1–S11 矛盾；两处引用"FINAL_REPORT §5.1"但 FINAL_REPORT 中不存在该节。
- INDEPENDENT_V3_EVALUATION.md：仍写 tag 指向 9c6d0b0、终版备份 _FINAL_212757 与终版一致；实际 tag=ab8bc7d8，且没有任何备份与 tag 逐字节相同（最新 TERMINAL_225337 备份的 numbers.tex 与 tag 相同 3e2c3caf…，但 manuscript.tex blob 54118fe0… ≠ tag 9423800870…）。
- 结论：三份文档口径仍不一致；FINAL_REPORT 只完成一半更新，REVIEW_RESPONSE/INDEPENDENT 仍是旧版本，建议在重推 tag 前一并修改（尤其 REVIEW_RESPONSE 是公开仓库内的审稿回应记录，审稿人会直接看到 64/5/d9659564 与 65/9/ab8bc7d8 的矛盾）。

**FAIL 10（tab_resolution）→ 数字已修，caption 未改（结论：PASS（数值）/ FAIL（caption 声明））**
- 12 行全部从 E2/E1 源 CSV 复算通过（容差 0.06 pp / 0.02 κ）：
  - dispY：MLP 784/196/49 = −10.0/−9.9/−9.7（784 用 E1 五种子值 −9.994；196/49 用 E2 三种子 −9.887/−9.733）；CNN = −9.1/−9.4/−9.3（−9.140/−9.377/−9.257）。
  - psi：MLP 13 = +20.9（κ 8.26，源 20.873/8.257）、7-subsample = +16.8（6.33，源 16.790/6.334）、7-retrain = +17.5（6.54，源 17.477/6.542）；CNN 13 = +22.3（7.80，源 22.293/7.803）、7-subsample = +17.9（6.04，源 17.893/6.036）、7-retrain = +17.5（6.02，源 17.497/6.020）。
  - 正文行 491 仍明确"m=784 的单元是五种子 E1 单元、更粗单元三种子"，与表结构一致 ✓。
- 残留：tag 的 tables/tab_resolution.tex caption 仍写 "Three seeds per cell."（lead 说"caption 已改"不属实）；应改为"m=784 为 E1 五种子、196/49 为三种子"。

**残留项（twodefratio / orders）→ PASS**
- numbers.tex \twodefratio=45；正文 435 行 "differ by more than a factor of 45"（0.05/1.1e-3=45.45 > 45，用 "more than" 成立）；435/649 行 "factor of eighty-four"（1.000/0.0119=84.0 ✓）；649 行 "more than an order of magnitude"（45.45≈1.66 个数量级，"an order" 成立）；全文无 450 / two orders 残留。

### 16.2 其余 8 项（沿用上轮方法，针对新 tag 重跑）

| # | 项 | 结论 | 证据（新 tag 行号/值） |
|---|---|---|---|
| 1 | κ 只有 8.11/1.25 | **PASS** | 无 11.3/1.75；\kappaval=8.11、\kapparatio=1.25（1.2530 舍入）；正文 238/263/412/613 行用宏 |
| 2 | FE 划分 | **PASS** | e4_summary meta 6000/4000/1000/1000；宏同值；正文 562 行 |
| 3 | 宽度措辞 | **PASS** | 381 行 "about half the width needed"；\refwidth=0.543；428 行 46%=1−0.543 |
| 4 | Prop C(iv) 方向 | **PASS** | 正文 253 行 ≥α/2；B.4 行 705 链 1−P(e>q)≤1−α*/2；无 ≤ 方向残留 |
| 7 | theory_section 移出 | **PASS** | v3/ 无该文件；草稿在 audit_v3/archive/；正文不 input；tag 仓库也无 |
| 8 | Prop B 二阶项 | **PASS** | 正文 220/222 行；B.3 行 695 有 a=L/m−L²/(2m²)+O(m⁻³) |
| 9 | E7 宏 | **PASS** | 591/593 行使用 diagmae/diagmaemax/diagratiomin/diagratiomax；值 0.4/0.7/0.28/1.16 对 diag.csv 显示精度一致；"within 13%"=12.33% |
| 11 | 文献 115 条 | **PASS** | manuscript_bib.tex 与上一 tag 同一 blob（8207d981…），上轮 115/115（79 DOI Crossref + 33 arXiv 全解析、0 题名不符）结论直接适用；点名 5 条已修（guan 2023 卷期、de Haan、Pickands III、Naeini、Stocker 4 作者） |

### 16.3 排版与补充材料

- manuscript.pdf 65 页、supplement.pdf 9 页（本地文件与 tag byte 相同，已验证）。
- 14 图编号 1–14 连续；12 表编号 1–12 连续；0 个 "??"；0 个 placeholder；manuscript.log/supplement.log 0 error、0 undefined；overfull 共 6 条、最大 2.61 pt（无 >5pt）；0 孤立标题（逐页最后一行非章节标题）；14 个图文件全部存在；所有 caption 均可在 PDF 文本中找到。
- 补充材料：PDF 中 Table S1–S11 共 11 张 ✓；正文 664 行 "Tables S1--S11" ✓。
- 但节标题只到 S1–S7（supplement.tex 有 7 个 \section*{S1.…}…{S7.…}），与 11 张表不对齐：S3 节下是 Table S3–S4，S4 节下是 S5–S8，S7 节下是 Table S11。lead 所说"节标题与 S1–S11 一致"不严格成立（表号-正文一致，节标题不一致）；建议把节标题改为不含 S 编号的描述性标题（或改为 "Field resolution (Tables S3–S4)" 之类），并同步 README 的 "S1-S7" 笔误。这是非阻塞排版问题。

### 16.4 最终 PASS/FAIL 清单

| 类别 | 项 | 结论 |
|---|---|---|
| 审稿 11 项 | 1,2,3,4,7,8,9,11 | **PASS（8 项）** |
| | 5 复现链 | **FAIL**（numbers.tex/verify 通过；发布包 3 处硬编码致 3 表静默损坏、PDF 64 页；加 3 行回退后 23/23 表、65/9 页、PDF 文本全同） |
| | 6 版本口径 | **FAIL**（REVIEW_RESPONSE 仍 64/5/d9659564 且引用不存在的 §5.1；INDEPENDENT 仍 9c6d0b0/旧备份；FINAL_REPORT 65 页 ✓ 但缺 9 页/§5.1/新备份） |
| | 10 tab_resolution | **数值 PASS（12/12 复算）、caption FAIL**（仍 "Three seeds per cell"） |
| 残留 | \twodefratio=45、eighty-four、an order of magnitude | **PASS**（0.05/1.1e-3=45.45；1.000/0.0119=84.0） |
| 排版 | 65/9 页、14 图、12 表连续、0 "??"、0 placeholder、0 error、0 undefined、0 overfull>5pt、0 孤立标题、caption 全在 | **PASS（8/8）** |
| | 补充表 S1–S11 与正文一致 | **表格/正文 PASS；节标题 S1–S7 与 11 表不对齐（PARTIAL）** |

### 16.5 是否可作为终版

**内容与 PDF 层面：可以视为终版候选。** 理论 4 项、FE 划分、κ 二值、宽度措辞、E7 宏、文献 115 条、排版全部通过；唯一实质内容缺陷是 tab_resolution 的 caption 一句话（数值已对）。加上"补充节标题/README S1-S11"两处文案，属于 15 分钟级修改。

**发布包层面：暂不能称"可复现终版"。** tag v3.0 的 README 声称 "or run ./reproduce_all.sh, which executes the same sequence"，但按包内布局实际运行会在不报错的情况下损坏 3 张表并产出 64 页 PDF；这对以"可复现"为卖点的投稿是硬伤（审稿人只要跑一次就会看到）。修复只需 3 行 _first 回退 + 把 rd() 的缺文件改为 fail-fast；我已用修改后的副本验证：23/23 表 byte 相同、PDF 65/9 页、文本与 tag PDF 完全一致。另有 3 处文档口径（REVIEW_RESPONSE 的 64/5/d9659564 与不存在的 §5.1、INDEPENDENT 的 9c6d0b0/旧备份、FINAL_REPORT 缺 supplement 9 页与 §5.1）必须同步，否则公开仓库自相矛盾。

**结论**：若目标是投稿 PDF —— PASS，可作终版（建议顺手修 caption 与节标题）。若目标是 "tag v3.0 作为可复现发布包" —— FAIL，需 3 行代码 + 3 处文档 + caption 修完后重新 push/re-tag（建议 v3.0.1 或 v3.1），我可在 10 分钟内对新 tag 复跑本轮全部检查。

### 16.6 复现命令（本轮）

    python audit_v3/independent/s19_probe_tag.py        # tag ab8bc7d8 与树
    python audit_v3/independent/s20_hashcmp.py          # 本地 39 文件 == tag blob
    python audit_v3/independent/s21_ab8_checks.py       # 11 项数值 + 排版
    python audit_v3/independent/s26_blobmap.py          # results 源文件 blob 对拍（27/27）
    python audit_v3/independent/s27_recon_chain.py      # 同构包全链（暴露 3 处硬编码）
    python audit_v3/independent/s33_fix_demo.py         # 加 3 行 _first 后 23/23 表 + 65/9 页 + 文本全同
    python audit_v3/independent/s24_final_probe.py      # 文档口径与残留项


---

## 17. tag v3.0 = commit ab3edeb6 终验（2026-12-01 23:22）与"是否可作终版发布"的最终结论

**目标**：GitHub tag **v3.0 → commit ab3edeb6f641367dafe459da8e1ceb50bccef8f5**（2026-12-01T15:19:05Z，即 23:19 CST），v3 包 283 个 blob。**本地 05_manuscript/v3 的 72 个文件与 tag 树 git blob 逐一相同（0 差异）**，因此下列全部为 tag 实体核验。相对上一 tag（ab8bc7d8）只改动 15 个 blob：code/make_tables.py、code/make_supp_tables.py、tables/tab_resolution.tex、supplement.tex/pdf、manuscript.tex/pdf、README.md、MANIFEST，以及 audit 内 5 个文档与我的核验报告。

### 17.1 本轮 4 项修复的复核

**1) FAIL 5（复现链）→ PASS**
在全新的同构包（本地 == tag 的文件 + 27 个 blob 校验相等的 results 源文件重建；codeload 仍限速，方法已在 §16 注明）中实跑：
- fill_numbers → make_tables → make_figs → make_figs_extra → make_figs_layout → make_supp_tables → make_bib → verify → pdflatex ×2 + supplement，**11 个步骤全部 exit 0**；
- **numbers.tex 与 tag byte 相同**（sha256 3e2c3caf…）；**manuscript_bib.tex 与 tag byte 相同**；
- **23/23 张表与 tag byte 相同（table diffs: 0）**——包括此前损坏的 tab_resolution（12 行 +20.9/+16.8/+17.5 / +22.3/+17.9/+17.5 与 6.33/6.54）、tab_external（8 行）、s6_uncertainty（完整行）；
- **verify.py 22/22 PASS、exit 0**；
- 重编译 manuscript **65 页**、supplement **9 页**；两 PDF 的 pdftotext 文本与 tag PDF **完全相等**；0 LaTeX error、overfull 共 6 条最大 2.61 pt（无 >5pt）。
- 代码修复确认：make_tables.py 的 E2DIR/E1B 均已加 _first(V3/results/…)，make_supp_tables.py 的 e6 同样，OUT 改为 _first(V3/results/lead, code/out)。
- 唯一残留（非阻塞）：fail-fast 只守 E3/E4/E6；E2DIR/E1B/OUT 不在其中。实测把 results/e2 暂时藏起后 make_tables 仍 rc=0 并静默产出 nan 行。建议把这三项加入同一守卫（1 行改动），否则"缺目录 fail-fast"只覆盖了一部分路径。

**2) FAIL 6（版本口径）→ 基本修复，仍有 3 处残留（结论：PARTIAL）**
- FINAL_REPORT：已写"65 页 PDF"与"补充材料（9 页，Tables S1–S11）"✓；新增 §5.1 版本与备份口径（权威=GitHub tag v3.0；本地 07_GitHub 为 staging）✓；但开头备份行写"最新 _BACKUP_FEM_v3_TERMINAL_*（以目录时间戳最新者为准）"——实际与 tag 逐字节一致的是 **_BACKUP_FEM_v3_FINAL2_20261201_231924**（manuscript.tex/numbers.tex/两个 PDF 全部相同），而 TERMINAL_225337 与 tag 不同；建议改为 FINAL2_231924。
- REVIEW_RESPONSE：开头已改"**manuscript.pdf 65 页 + supplement.pdf 9 页；GitHub tag v3.0（commit 以 GitHub 为准）**"，正文"FINAL_REPORT 页数改 65""新增 §5.1""supplement 9 页（Tables S1–S11）"均与现状一致 ✓；不再出现 64/5/d9659564 ✓。
- INDEPENDENT_V3_EVALUATION：§3.6 表格的页数行已改"65（补充材料 9 页）"、commit 行已改"以 GitHub tag v3.0 为准"✓；但仍有 **2 处旧句未改**：(a) §2 第 6 条仍写"refs/tags/v3.0 指向 9c6d0b0..."；(b) §3.6 表格备份行仍写"终版备份 … 212757 与终版一致"（实际 212757 与 tag 不同，FINAL2_231924 才相同）。这两处会与已改行自相矛盾，建议同步。

**3) Item 10（tab_resolution caption）→ PASS**
新 caption 精确为："Field resolution and axis length. … The $m=784$ cells are the five-seed E1 cells; the coarser cells and the seven-step variants use three seeds. …"，与表结构/正文 491 行一致 ✓；12 行数值复算仍全部通过（见 §16.1）。

**4) 补充材料节标题/README → PASS**
supplement.tex 的 7 个节标题现在带表范围：S1 (Table S1)、S2 (Table S2)、S3 (Tables S3–S4)、S4 (Tables S5–S8)、S5 (Table S9)、S6 (Table S10)、S7 (Table S11)；PDF 中 Table S1–S11 齐全；正文 664 行 "Tables S1--S11"；README 已改 "S1-S11"（无 S1-S7 残留）✓。

**5) 最终 PDF → PASS**
manuscript **65 页**、supplement **9 页**；14 图编号 1–14 连续、12 表 1–12 连续；0 个 "??"、0 placeholder、0 LaTeX error/undefined；overfull 6 条最大 **2.61 pt**（无 >5pt）；0 孤立标题；所有 caption 可在 PDF 找到。

### 17.2 其余各项（未受本轮修改影响，重跑均 PASS）

| # | 项 | 结论 | 关键值 |
|---|---|---|---|
| 1 | κ 二值 | PASS | 无 11.3/1.75；\kappaval=8.11、\kapparatio=1.25 |
| 2 | FE 划分 | PASS | 6000/4000/1000/1000（e4 meta 与宏一致；正文 562 行） |
| 3 | 宽度措辞 | PASS | "about half the width"；\refwidth=0.543；46%=1−0.543 |
| 4 | Prop C(iv) | PASS | 正文 253 行 ≥α/2；B.4 行 705 链一致；无错误方向残留 |
| 7 | theory_section | PASS | 已移入 audit_v3/archive，正文/仓库均无旧文件 |
| 8 | Prop B 二阶项 | PASS | 正文 220/222 行；B.3 行 695 有 a=L/m−L²/(2m²)+O(m⁻³) |
| 9 | E7 宏 | PASS | 591/593 行使用；0.4/0.7/0.28/1.16 与 diag.csv 显示精度一致 |
| 11 | 文献 115 条 | PASS | bib blob 与已验证 tag 相同；115/115、79 DOI + 33 arXiv 全解析、0 编造 |

### 17.3 最终 PASS/FAIL 清单

| 类别 | 项 | 结论 |
|---|---|---|
| 审稿 11 项 | 1,2,3,4,5,7,8,9,10,11 | **PASS（10 项）** |
| | 6 版本口径 | **PARTIAL**（FINAL_REPORT/REVIEW_RESPONSE 已一致；INDEPENDENT 仍有 2 处旧句；FINAL_REPORT 备份 wildcard 名不准确） |
| 复现链 | numbers.tex / 23 表 / bib / verify 22/22 / PDF 65+9 / PDF 文本 | **PASS（全部 byte 或文本一致）**；fail-fast 覆盖 E3/E4/E6 而非 E2/E1B/OUT（建议 1 行补全） |
| 排版 | 65/9 页、14 图、12 表、0 "??"、0 placeholder、0 error、0 undefined、0 overfull>5pt、0 孤立标题、caption 全在 | **PASS（8/8）** |
| 补充材料 | Tables S1–S11、正文引用、节标题表范围、README | **PASS（4/4）** |

### 17.4 是否可作为终版发布

**结论：可以。** 本轮 lead 的 5 项声明中，4 项经独立复核成立（复现链 23/23 表 byte 相同 + 65/9 页 + PDF 文本全同；caption；补充节标题/README；PDF 排版）；仅"版本口径"仍有 3 处文字残留（INDEPENDENT 2 处旧句、FINAL_REPORT 备份目录名），全部是 audit 文档内的文字问题，不影响 manuscript.pdf/supplement.pdf、tag 源码树与发布包的可复现性。

因此：**manuscript + supplement + tag v3.0 包本身 = PASS，可作终版投稿/发布**；建议在最终公开前花 5 分钟同步这 3 处 audit 文字（并把 fail-fast 的 3 个目录补进守卫），无须再改正文或重跑实验。若 lead 修完后重新 push 同一 tag 或新 tag，我可再在 10 分钟内复核收尾。

### 17.5 本轮复现命令

    python audit_v3/independent/s35_newtag_probe.py    # tag ab3edeb6、本地 72/72 blob 相同、tag 差异清单
    python audit_v3/independent/s36_final_chain.py     # 同构包全链：23/23 表 + numbers/bib + verify 22/22 + 65/9 页 + PDF 文本相等
    python audit_v3/independent/s37_final_checks.py    # 文档口径、caption、补充节标题/README、排版
    python audit_v3/independent/s38_items.py           # 11 项其余各项 + 备份对比 + fail-fast 覆盖检查
