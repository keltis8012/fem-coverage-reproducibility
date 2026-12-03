# 对外部审计报告《comprehensive_peer_benchmark_evaluation.md》的独立核验与补全

版本：v0.9（骨架，等待各核验代理结论回填）｜ 2026-12-01 ｜ 核验组：lead + theory-verifier + numbers-verifier + benchmark-verifier + exp-* 实验组

---

## 0. 结论摘要（先说结论）

1. **审计的主判定成立**：v2 稿件确属 Major Revision 水平；三条硬门槛（理论解释错误、贡献偏审计型、稳健性/可复现形式不足）**全部属实**。
2. **审计最核心的指控——把 (1-alpha)^m 当作独立情形下最大值覆盖的精确值——经我方独立推导与 Monte Carlo 复核，确认成立**。这是 v2 最严重的理论错误，必须重写。
3. **但审计的两处表述本身不严谨，若照抄会引入新错误**：
   - 审计给出的“精确 m_eff=6.42（m=13, alpha=0.05）”不是“有效独立单元数”，而是“若用错误的 (1-alpha)^m 公式反解出的 m”。正确的说法是：在正确的精确公式下，**理想参照指数 kappa_ideal(13)=6.47**，实测 kappa=11.3 说明该场比“13 个独立单元”参照需要更强收紧（比值约 1.75），而**不是**“有效单元数=6.42”。
   - 审计说 Prop.3 的 1<=kappa<=m “仍可作宽松条件界”，但该上界依赖 p(alpha) >= (1-alpha)^m，该不等式在异方差场下不保证成立；实测场成立只是因为正相依 + 边界情况。v3 需把它改写成“参考/条件”而非“定理”。
4. **审计存在若干系统性遗漏**（详见第 4 节），其中两条是审计没有发现、但比审计列出的问题同样致命的：
   - **切分从未真正固定**：v2 声称“split 用 seed 0 固定、五个种子只变模型”，但代码 w6_smoke.py 里 rng = RandomState(seed); idx = rng.permutation(60000)——每个训练种子都重抽了 40k/20k 切分。v2 的协议陈述与代码不符，审稿人一旦读代码即会发现。
   - **psi 轴的 13 列中前 3 列恒为 0，且 max 100% 落在第 12 列**（实测：col0-2 均值 0，argmax=12 比例 1.000，序列单调不减）。因此“13 步轴”对 max 泛函实际上只有 **1 个支配条目**，“kappa 约 11 在 13 步轴上约等于 11 个有效独立单元”这一解释是**双重错误**（公式错 + 轴结构不支持）。
5. **审计的六维评分（39/60）方向正确，但略偏宽松**：按我方补全的证据（参考文献 36 条 vs CMAME 同类中位 79.5；图 10 vs 中位 14；缺架构族/分辨率/认证实验；协议陈述与代码不符），v2 在 Reproducibility 与 Methodological rigor 上应低于审计给的 6/7。
6. **v3 修订决策**（详见第 6 节）：采纳审计全部 5 条致命弱点 + 最小包；修正其 2 处错误表述；并在此基础上追加审计只在“理想包”里泛泛提及、但 v3 已实际完成的 6 项升级。

---

## 1. 核验方法与证据链

| 核验项 | 方法 | 证据文件 |
|---|---|---|
| 理论命题 | 独立重新推导 + Monte Carlo（numpy，N=4e5） | audit_v3/theory/、audit_v3/theory_verification.md |
| 主表/正文数字 | 从原始 CSV/NPZ 独立重算（不复用 v2 分析脚本） | audit_v3/numbers_verification.md、audit_v3/claims_map.csv |
| 5 篇标杆事实 | 抽取文本逐条核对页数/图数/表数/贡献/代码可得性 | audit_v3/benchmark_verification.md |
| 数据事实（psi 列结构、切分） | 直接读 mechmnist_psi.npz 与 v2 代码 | 本文件第 4.1、4.2 节 |
| 仓库/占位符 | GitHub API 核实公开仓库存在与 commit | 本文件第 3.5 节 |

（各代理完成后本表补齐精确数字与判定。）

---

## 2. 审计主判定是否成立

**成立。** 三条硬门槛逐条确认：

- **门槛 1（理论）**：确认，且比审计描述更严重（见 3.1 与 4.2）。
- **门槛 2（贡献类型）**：确认。5 篇标杆均提供构造性贡献，v2 提供测量与规范。
- **门槛 3（稳健性/可复现形式）**：确认。另加两条审计未见的证据：切分未固定（4.1）、主模型 10 epoch 且 U-Net 亦 10 epoch（3.3 补充）。

---

## 3. 逐条核验（审计论断 vs 独立核验）

### 3.1 理论错误 (1-alpha)^m —— PASS（审计正确）

**独立推导**：独立、对称、等尺度、Delta_j=0 时，传播事件为 -q <= max_j e_j <= q，故

    p = prod_j F(q) - prod_j F(-q) = (1-alpha/2)^m - (alpha/2)^m .

而 (1-alpha)^m 是“全部条目同时被覆盖”（联合覆盖）的概率，且恒有 (1-alpha)^m < p（m>=2）。

**Monte Carlo**（N=4e5，m=13，alpha=0.05，三种分布）：

- 联合覆盖 = 0.5136（理论 0.95^13 = 0.5133）
- 最大值覆盖 = 0.7195（理论 0.975^13 - 0.025^13 = 0.7195）

→ 审计给出的两个数字（0.5133 / 0.7195）**正确**。gauss/t3/laplace 三分布一致。

**但审计的“精确 m_eff=6.42”表述需修正**：6.42 是把 0.7195 代入**错误公式** (1-alpha)^m 反解出的 m。正确的参照量是 kappa_ideal(13)=6.47（v3 正文 Table 2）。结论方向不变（kappa 约 11 不能解释为有效单元数），但**不能用“有效单元数=6.42”写进论文或回复**。

### 3.2 贡献类型偏审计型 —— PASS（审计正确）
（benchmark-verifier 回填逐篇证据：构造性贡献四列表。）

### 3.3 主模型过简/欠训练 —— PASS（审计正确），并补充
- 审计：MLP 10 epoch、无调参/早停。核实：确认（w6_smoke.py 默认 10 epochs；case_unet.py 同为 10 epochs）。
- 补充：**切分未固定**（见 4.1），v2 的“种子间差异=模型差异”陈述不成立（差异里含切分差异）。v3 改为固定切分 + 只变模型种子。
- 补充：v2 的 psi 误差随载荷步增长（step0 sigma 约 0.31 -> step12 约 4.11 物理单位），所以“欠训练”不是唯一解释；**主因是沿轴的异方差残差尺度**。v3 用 5 架构族 + 早停 + 300 epoch 上限证明缺口在收敛模型上依然存在。

### 3.4 实现随机性未固定、headline 有 3 pp 波动 —— PASS（审计正确）
- 核实：第一实现 0.5532 +- 0.0213，第二实现 0.5794 +- 0.0346（架构/协议相同，随机流不同）。
- v3 的处理：**统一随机流 + 逐位复现检查**，并把“两个独立实现”改写为**可复现性证据**（两实现差异 < 1 个种子 s.d.）而不是免责声明。

### 3.5 仓库占位符 —— PASS（审计正确），并补充事实
- 核实：GitHub API 确认 keltis8012/fem-coverage-reproducibility 为**公开仓库**，main 分支最新 commit 2e29ab9e69e40a52f903b30e122060c7586287c4（2026-11-27）。
- 但 PDF 正文仍写 [REPOSITORY URL TO BE INSERTED] / [DOI TO BE INSERTED]。v3 已填真实 URL + commit/tag。

### 3.6 审计的其他论断（第 6 节叙事、第 7 节统计、第 8 节 claim vs verification）
（numbers-verifier 回填：bootstrap CI 误读、mean 行 verdict、Darcy crossing 分辨率等逐条 PASS/FAIL。）

---

## 4. 审计的遗漏与需要修正之处（我方新增发现）

### 4.1 【新增·严重】切分并未固定（协议陈述与代码不符）
04_prototype/code/w6_smoke.py 中：

    rng = np.random.RandomState(a.seed)      # a.seed = training seed
    idx = rng.permutation(len(Xtr))          # 60000
    cal_idx = idx[:n_cal]; fit_idx = idx[n_cal:]

每个训练种子重抽 40k/20k 切分。v2 第 3.1 节写 “we draw 40,000 for fitting and 20,000 for calibration with seed 0 ... Five independent trainings are run on this split and it is never redrawn”——**不成立**。
影响：种子间方差混入了切分方差（数量级较小，约 0.3–0.5 pp，但不为 0），且这是可复现性声明中的硬伤。
v3：固定 split seed=0，只变模型种子；并在附录说明该修正。

### 4.2 【新增·严重】psi 轴结构使“有效单元数”解释双重失效
实测（cache/mechmnist_psi.npz，60,000 训练样本）：

- col0/col1/col2 均值 = 0/0/0；
- 单调不减（diff >= 0 比例 1.000）；
- argmax == 12 比例 = 1.000（全部样本最大值在第 12 列）。

因此“max over 13 loading steps”实际是“取末步值”，支配条目数 = 1；kappa 更不可能是“有效独立单元数”。
v3 处理：第 2.1 节明确列定义（step 0 为零初态）；理论用正确的理想参照 kappa_ideal(13)；机制节给出残差尺度剖面（0.31 -> 4.11，13 倍）。

### 4.3 【新增】参考文献/图表规模显著低于同期刊同类
- v2：36 refs；10 图；4 主表 + 4 补表。
- journal_spec 实测 CMAME 同类：refs 中位 79.5（58–134）；图 中位 14（6–23）；表中位 4（1–9）。
- v3 目标：refs 80–130；图 13–16；主表 6–8。benchmark-verifier 负责 80–130 条**全部核实存在**的文献。

### 4.4 【新增】缺少正式统计检验与多重比较表述
- v2 对 gap 未做两比例检验（只有 bootstrap CI 的描述性引用）；
- alpha*/kappa 无 test-point bootstrap CI；
- 7 档 alpha 网格全部报告但未说明“无选择性报告”。
v3：E6 统一给出 gap 的两比例检验 + bootstrap CI + kappa 的 CI + 可辨识性 bootstrap 判据。

### 4.5 【新增】缺场层“平均覆盖不等于逐条覆盖”的形式化
v2 的“per-entry marginal coverage”是池化平均概念，但负结果被归因于“联合覆盖 vs max 覆盖”。真正的机制链条应是：
池化分位数只保证**平均条目覆盖** >= 1-alpha => 必有条目覆盖 <= 1-alpha => max 由上尾最差、且未被预测间隔“护盾”的条目决定。
v3 的 Prop.1（双侧界）+ Prop.2（理想参照）+ 机制节把这条链条写成可证明、可检验的形式。

### 4.6 【新增】审计“理想包”中列为可选的 6 项，v3 已全部落地或替代

| 审计“理想包”项 | v3 状态 |
|---|---|
| 现代算子/充分训练模型 | E1：5 架构族（MLP/CNN/U-Net/FNO/DeepONet），早停、300 epoch 上限 |
| Darcy 10,000 测试点 + 统计检验 | E1/E6：五折 10k + bootstrap CI |
| 真正实现 stratified local-index 认证 | E3：256/64 站点下可认证；1024 站点给出 selection-shift 边界 |
| bootstrap 版 kappa 可辨识性判据 | E6 |
| 带 safety-factor 的真实 FE 算例 | E4：2D 平面应力带孔板，随机 E 场 + 随机载荷，决策指标（false accept/reject） |
| 场分辨率敏感性 784->196->49 | E2 |
| （审计未提）calibration-only 诊断 | 新增：从校准集 + 无标签预测预测覆盖曲线与交点，MAE 约 1 pp，比值 0.90–1.14 |

---

## 5. 审计六维评分的复核

（benchmark-verifier 回填后给出最终表。当前初步意见：）

| 维度 | 审计分 | 复核意见 | 建议分 |
|---|---:|---|---:|
| Novelty | 5/10 | 同意；若计入“kappa_ideal 参照 + 双侧界 + 诊断”可略高 | 5–6 |
| Significance | 6/10 | 同意 | 6 |
| Methodological rigor | 7/10 | **偏高**：切分未固定、协议与代码不符、缺充分训练、缺分辨率/local-index | 5–6 |
| Statistical rigor | 7/10 | 同意其“优于标杆”判断，但缺正式检验与 kappa 的 CI | 6–7 |
| Clarity | 8/10 | 同意 | 8 |
| Reproducibility | 6/10 | **偏高**：占位符 + 随机流未固定 + 实现漂移 | 5 |
| 合计 | 39 | | 35–38（仍为 Major Revision） |

---

## 6. 基于核验的 v3 修订决策

### 6.1 完全采纳（审计正确且必须改）
1. 重写第 2.2/2.3/4.4 节与 Prop.3 的理论（去掉 (1-alpha)^m 的错误解释）；
2. 填仓库 URL/commit；
3. 固定随机流 + 双实现一致性；
4. 补充分训练/架构族证据；
5. Prop.2 边界前移（“restores” -> “at or above target”；局部索引认证边界）；
6. 压缩 Introduction/Conclusion，补路线图；
7. 统计措辞加固（bootstrap 边界、mean 行 verdict、Darcy crossing 插值、alpha*/kappa 的 CI）。

### 6.2 修正审计的两处错误表述
1. “精确 m_eff=6.42” -> 不写“有效单元数”，改写为 kappa_ideal(13)=6.47 参照与 kappa/kappa_ideal=1.75；
2. “Prop.3 的 1<=kappa<=m 仍可作宽松界” -> 改为条件命题（需 p >= (1-alpha)^m），并给出 kappa 可超过 m 的构造性说明。

### 6.3 超出审计的升级（v3 新增贡献）
1. 双侧普适界（不依赖独立性）+ 理想精确参照 + kappa 的正确参照系；
2. 5 架构族 x 2 目标 x 5 种子（证明符号稳健、幅度随模型）；
3. 场分辨率 784/196/49（证明 kappa 不是维度计数）；
4. stratified local-index 认证（给出可认证与不可认证两例）；
5. 真实 FE 带孔板安全系数决策算例（把 coverage 翻译为决策错误率）；
6. calibration-only 诊断（把机制变成可用工具）；
7. 参考文献 36 -> 80–130（全部核实）；图 10 -> 13–16；叙事重构（Intro 1432 -> 约 800 词 + Related Work；Conclusion 去重）。

---

## 7. 尚未验证/仍有风险的项

1. 5 篇标杆的页数/图数等统计（benchmark-verifier 回填）；
2. 审计第 8 节 “claim vs verification” 表中每条判定的精确复算值（numbers-verifier 回填）；
3. E4 新算例的数值结论（若代理学习/决策指标与预期不符，v3 第 4.10 节需按实际结果改写）；
4. E1/E2/E3 的最终数值已冻结并写入 v3 正文（见第 11 节最终数值快照）；
5. Zenodo DOI：本轮无法为 v3 mint（无 Zenodo 凭据）；以 GitHub 仓库 + tag + commit hash 作为 Option C 的归档，并在数据可得性声明中如实写明。

---

## 8. 核验组回填（2026-12-01 18:55）

### 8.1 theory-verifier 的补充发现（审计未覆盖）

| 编号 | 发现 | 证据 | 严重度 |
|---|---|---|---|
| T1 | 审计"Prop.3 的 1≤κ≤m 仍可作宽松条件界"**判断错误**：κ 两端都可能越界。κ 可 > m（m=13 稀疏单侧构造 κ=13.4854，普适上界 U(13,0.1)=13.6441），可 <1（shielded 过覆盖构造 κ=0.0410），且 κ=1 与 m 无关（m=2 与 m=784 共同残差均 ≈1） | theory_verification.md；s03_kappa_propC.py；results/ | 高（审计误判） |
| T2 | 审计完全未发现：v2 Prop.2 的 capped quantile k_j=min(ceil((n_j+1)(1-α)), n_j) 在 n_j<(1-α)/α 时**覆盖率只有 n_j/(n_j+1) < 1-α**（n_j=3, α=0.1 → 0.75），正确做法是 q=+∞ | 同上；推导 + MC | 高（形式错误） |
| T3 | 审计完全未发现：v2 Prop.2 只认证**点态残差**事件，QoI 覆盖需 hit rate h，正确下界是 P(QoI) ≥ h - α（Darcy h=0.223 → 下界仅 0.12）。这使 v2 的 "certified" 措辞不成立 | 同上 | 高 |
| T4 | v2 PDF 的 Appendix B **逐字出现 markdown 星号**（"**Proposition 3 ...**"，manuscript.tex L521/529/540/551），pdftotext 可证 | theory_verification.md | 中（排版事故） |
| T5 | 审计把 κ 的"精确参照"写成 m_eff=6.42（错误公式反解），正确量为 κ_ideal(13)=6.473553；渐近式 κ_ideal = m/2 - |ln(1-α_Q)|/4 | 同上 | 中（表述错误） |

### 8.2 numbers-verifier 的补充发现（18 条 FAIL，摘要）

| 编号 | 发现 | 严重度 |
|---|---|---|
| N1 | **切分随训练种子重抽**：Y_cal 逐 seed 精确等于 RandomState(seed).permutation(60000)[:20000]；仅 Darcy 固定。v2 "never redrawn" 陈述 FAIL | 高 |
| N2 | (1-α)^m 理论错误（20.6 pp 偏差），与 T5 一致 | 高（已由 T 系列覆盖） |
| N3 | "cross-seed test-point correlations 0.43 to 0.84 on the loading axes" 错：loading 轴实为 0.43-0.45，0.84 是 Darcy | 中 |
| N4 | v2 声称的 consistency checker（w6_finalize.py）实际只校验 seed-0 值 32.10/-8.97，**不校验**正文 Table 3 的 34.86/-8.73/0.5532 | 中（可信度） |
| N5 | 场层 q 与同时覆盖按 **1568**（双通道）计算，正文写 m=784；§4.6 的 5.4e-4 属 1,568 条目 | 高（定义级） |
| N6 | confined/shear 实为 **11 步**，正文与 S1 写 13 步 | 中 |
| N7 | "two differ on 77.7% of Darcy cases" 是 argmax 失配率，不是事件差率（事件差 0.05-0.20%） | 中 |
| N8 | 设计效应 1.59-2.24（非 1.4-2.2）、倍数 4.5-8.4（非 5-8） | 低 |
| N9 | U-Net κ=9.98 是 κ(mean α*)，MLP 11.31 是逐 seed κ 均值；同口径 U-Net 应为 10.31 | 低 |
| N10 | dispY 主结果无 per-sample npz 归档（不可逐样本复算）→ v3 已要求 E1 归档每样本预测 | 中 |
| N11 | 外部算例"只换数据与边界条件"不实（Darcy 用 hidden 512 / 60 epoch / cosine / 6k-2k-2k） | 中 |
| N12 | "second implementation independent" 过强（同 split、同种子固定方式，仅 RNG 顺序不同） | 低 |

**对 v3 的影响**：N1/N5/N6/N10/N11 都是 v3 用新实验设计直接规避的（固定切分、单通道 m=784、按真实步数标注、E1 归档每样本预测、E1/E2 统一协议）。N4/N12 由 v3 的 consistency checker 与附录重写解决。N3/N7/N8/N9 是 v2 文字错误，v3 已不沿用。

---

## 9. benchmark-verifier 回填（18:57）

### 9.1 对审计报告的三处事实性修正（我方核验结论）

| 编号 | 审计/我方 brief 原说法 | 核验结果 | 处置 |
|---|---|---|---|
| B1 | 审计 §6："Introduction 约 1432 词，是标杆 2–2.5 倍" | **错**。标杆 Introduction 实测 1193–1365 词（中位 1283；三套口径互证：_pdf_extract5 全文解析、审计自带 _arch.json、data-fem/_intro_*.txt）。目标稿 1415–1462 词只长 9–14% | 审计 Clarity 维度"Intro 超长 2–2.5 倍"的支撑事实不成立；v3 仍主动压缩到约 900 词 + Related Work 约 450 词（总长与标杆可比），但这是写作选择，不是纠错 |
| B2 | brief/审计："CMAME 同类参考文献中位 79.5" | **不可复现**。按 journal_spec 自身 6 行样本算出 81（8 行 CSV 为 82，5 篇标杆为 74）。正确区间 **58–134，中位 81（五篇基准 74）** | v3 目标 80–130 不变；**v2 只有 36 条，与标杆差 >2 倍，这是审计漏掉的最大系统性差距**（已列入 AUDIT_REVIEW §4.3） |
| B3 | 审计："图数 10 与 B3 的 23、B1 的 17 相比并不弱" | **偏宽松**。5 篇标杆图数中位 15，v2 为 10 | v3 图 14 张，进入 13–16 目标区 |
| B4 | 审计页数比较：目标 40 页 vs 标杆 21–33 页 | **口径混用**：目标用全 PDF（含参考文献/附录），标杆用"至结论"页数；同口径下目标约 30–31 页，与标杆可比 | 审计的页数论据不成立 |

### 9.2 审计六维评分的最终复核（结合全部核验）

| 维度 | 审计分 | 独立复评 | 说明 |
|---|---:|---:|---|
| Novelty | 5/10 | 5 | 同意 |
| Significance | 6/10 | 6 | 同意 |
| Methodological rigor | 7/10 | **5–6** | 与"10-epoch 主模型 / 两实现差 3 pp / 随机流未统一 / 切分未固定"不相容，宜降 1 分 |
| Statistical rigor | 7/10 | 6–7 | 缺正式检验与 κ 的 CI |
| Clarity | 8/10 | 7–8 | 支撑事实（Intro 超长）有误，但文字质量确实最好 |
| Reproducibility | 6/10 | **5** | 占位符 + 随机流未固定 + 实现漂移 + consistency checker 不实 |
| **合计** | **39** | **37（区间 36–38）** | 仍为 Major Revision |

### 9.3 审计验证中确认的事实（不需修正的部分）

- 5 篇标杆 DOI/题名/作者/卷/页/参考文献数全部与 Crossref 一致；
- 图/表/摘要词数/代码可得性与审计描述全部相符；
- v2 的四组"可疑"arXiv 编号（2608.28515 / 2606.09923 / 2610.02487 / 2609.25430）**全部真实存在**且题名/作者与 v2 一致（arXiv API，首发日期 2026-08-28 / 06-07 / 10-01 / 09-21）；
- v2 的 36 条参考文献**无编造、无错误 DOI**；
- 标杆被引 12–49 次（审计未提）。

### 9.4 参考文献库

v3 参考文献库：**115 条，全部经 Crossref/arXiv/publisher 核实**（refs_verified.md；36 条 v2 复核 + 79 条新增，7 个类别）。
v3 正文当前引用 115/115 条（make_bib.py 自动对齐）。

---

## 10. 对本文档自身的独立核验与更正（independent-verifier，阶段 1）

独立验证角色对 AUDIT_REVIEW.md 逐条复核（53 条：48 PASS / 0 PARTIAL / 2 FAIL + 3 处需更正），以下更正**替换**前文相应表述。

### 10.1 更正：审计对 Prop.3 的判读其实是准确的（我方 §3.1/§9.1(T1) 过判）

- 我方此前的表述："审计说 Prop.3 的 1≤κ≤m '仍可作宽松条件界' 判断错误"——**该指控不成立**。
- 独立复核（含证明与 400 条随机可容许曲线的反例搜索，0 反例）：条件命题
  "(1−α)^m ≤ p(α) ≤ 1−α 在网格上成立 ⇒ 1 ≤ κ ≤ m" **数学正确**；并且 v2 的 psi 实测曲线在全部 7 档确实满足该假设、κ=10.76 ∈ [1,13]。
- 因此正确的说法是（v3 正文已按此改写）：**该条件界成立，但它的假设不是构造的推论**（条目残差尺度不等时 (1−α)^m ≤ p 可能不成立），且 κ 不能解释为有效独立单元数。审计原文的判读是准确的，不应被列为"审计误判"。
- v3 理论节的相应表述已改为："An earlier study stated a conditional bound ... That implication is correct as stated, but the assumption behind it is not a consequence of the construction."

### 10.2 更正：§4.5 机制句的数学错误

- 前文 §4.5 写"池化分位数只保证平均条目覆盖 ≥ 1−α ⇒ 必有条目覆盖 ≤ 1−α"——**错误**。
  反例：m=2，两个条目的覆盖均为 0.96，平均 0.96 > 0.95，没有任何条目低于 1−α。
- 正确链条是：池化分位数保证**平均**条目覆盖；它**不**对任何单个条目给出保证；而最大值覆盖被 Proposition A 的上界
  p ≤ min_j P(e_j ≤ q+Δ_j) 控制，即由"最坏护盾条目"的**上尾**决定。两者之间的连接是上界，不是"必有条目低于名义水平"。
- v3 正文（§2.1/§2.2）已按上界表述，不含该错误推断。

### 10.3 待补证据：calibration-only 诊断的 MAE≈1 pp / 比值 0.90–1.14

- 独立验证指出：AUDIT_REVIEW 中该数值在 audit_v3/ 与 v3_experiments/ 下**没有对应证据文件**（当时是 lead 的临时 POC，未落盘）。
- 处置：v3 的 §4.11 诊断结果由 `05_manuscript/v3/code/diag_and_bound.py` 在 E1/E1b 归档预测上正式产出，输出 `code/out/diag.csv` 与 `mech.csv`，随仓库发布；正文数字以该 CSV 为准（数值冻结后回填）。

### 10.4 独立验证的通过项（阶段 1）

| 验证线 | 条数 | PASS | PARTIAL | FAIL |
|---|---:|---:|---:|---:|
| 理论命题数值（(1−α)^m、κ_ideal、U/L 界、capped quantile 反例、Prop A/B/C/D） | 78 | 77 | 1 | 0 |
| E3 从 npz 重算（finite/cert mass、bound、selection shift） | 96 | 96 | 0 | 0 |
| E6 从 npz 重算（gap、CI、α*、κ、m_eff、配对 bootstrap） | 95 | 94 | 1 | 0 |
| 文献 115 条全查 + 30 条详查（Crossref/arXiv） | 115 | 114 | 1 | 0 |
| AUDIT_REVIEW 逐条复核 | 53 | 48 | 0 | 2 |

要点：115 条文献 **0 编造、0 题名不符**（79 条 DOI + 33 条 arXiv 全部解析成功；4 个"可疑" arXiv 编号全部真实且日期吻合）；仅 holm1979simple 因 JSTOR 反爬无法 API 核实（文献表自标 PARTIAL，可接受）。
E6 的 m_eff 可辨识性结论依赖 level-set 约定：预注册 level set 下 P(range ratio>1.3)=0.314（声称 0.32），逐 replicate 饱和剔除下为 0.175——v3 正文已显式写明约定。

---

## 11. 最终数值快照（v3 定稿，2026-12-01）

v3 主稿的全部数字由归档预测与脚本产生（`v3/code/analysis_main.py`、`make_tables.py`、`diag_and_bound.py`、`analysis_adaptive.py`；E1/E1b/E2 由 exp-arch 的 analyze 脚本；E3/E6 由 exp-certified 脚本），并经 E6 v3 与 exp-arch analyze 独立对拍（14 组 max |gap diff| = 6.8e-6、max |κ diff| = 1.4e-6）。

| 量 | v2 | v3（定稿） |
|---|---|---|
| psi 峰 gap（参考 MLP） | +34.86 ± 2.04 pp | **+21.41 ± 1.34 pp**（95% CI [20.94, 21.87]） |
| psi 峰传播覆盖 @0.95 场层 | 0.5532 | **0.6883** |
| psi 直接校准覆盖 | 0.9018 | 0.9023 |
| dispY 峰 gap | −8.73 pp | **−9.99 ± 0.65 pp**（prop = 1.0000） |
| psi κ | 11.31 | **8.12**（95% CI [7.74, 8.53]）；κ_ideal(13)=6.47 → 1.25× |
| psi α* | 9.30e-3 | **1.29e-2** |
| 所需场层 | 99.07% | **98.71%**（α 收紧 3.88×） |
| 架构族（5 个）psi gap | — | **+20.89 … +22.18 pp**（5/5 同号；κ 7.48–8.41） |
| 场分辨率（784/196/49） | — | gap 与 m 无关（−9.57/−9.89/−9.73 pp）；joint coverage 0.0125→0.1299→0.4428 |
| 外部算例 gap | +31.3/+37.6/+32.5；Darcy −0.30 | **+20.44/+22.78/+20.91；Darcy −0.07**（α*=0.0562） |
| FE 带孔板 gap | — | **+34.84 ± 1.41 pp**；宽度比 0.446；决策：false accept 0.92% vs 0.08%（11.5×）；c*=1.94 |
| local-index 认证 | — | **64 站点：cert mass 0.9322 ≥ 0.9204；256 站点 0.6057 ≥ 0.5933；1024 站点有限质量仅 17.2%（不可认证）** |
| site-standardised 修复 | — | psi 峰覆盖 0.689 → RMS 0.945 / MAD 0.969；dispY 宽度比 19.2 → 3.7 / 2.4 |
| calibration-only 诊断 | — | 加载轴 MAE 0.4 pp（max 0.7），交点比 0.90–1.06；空间轴无交点时正确返回 no-crossing |
| 文献 | 36 | **115（全部 Crossref/arXiv 核实，正文引用 115/115）** |
| 图 / 表 | 10 / 4 | **14 / 12（含静态定义表与清单表）** |
| 正文页数 / 词数 | 40 / ~11.5k | **65 页（含 115 条文献与 3 个附录）/ 正文 ~11.5k 词** |

**可复现性**：GitHub 仓库 `keltis8012/fem-coverage-reproducibility` 已推送 v3 包（tag `v3.0`，commit `fe2c3d5`），包含主稿源码、14 图、12 表、全部结果 CSV、分析/绘图脚本、审计报告与 200 样本 FE 数据子集；每样本预测保留在 AutoDL 归档（可复现生成）。

**对审计的最终回应**：审计的五项致命弱点全部处理；其两处表述错误（κ 参照、条件界判读）已更正；其未发现的三项系统性问题（切分未固定、m=1568/784 不一致、psi 轴结构）已在 v3 协议中根除。v3 相对 v2 的主要升级是：理论（双侧界 + 理想参照 + κ 的正确解释）、证据（5 架构/3 分辨率/4 外部轴/FE 决策算例/认证规则/诊断）、规范（115 文献、12 表 14 图、可复现包）。

---

## 12. 外部审稿意见与逐项处理

外部 AI 审稿意见（6 阻塞 + 5 非阻塞 + 排版问题）的逐项独立核验、真实性与修复记录见 REVIEW_RESPONSE.md；修复后的独立复核见 independent_verification.md §15–§16 与 consistency_report.md 第 4–5 轮。
