# 独立验证报告（independent_verification.md）

- 角色：independent-verifier（task-8）
- 日期：2026-12-01（阶段 1 完成；阶段 2/3 待 lead 通知后执行）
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

## 10. 阶段 2/3 的预定工作（本轮未做，等 lead 通知）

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
