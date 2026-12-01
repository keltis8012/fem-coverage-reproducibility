# v2 全文数字与论断独立复核报告（numbers_verification.md）

角色：numbers-verifier（独立验证，task-5）
对象：`D:\Paper\FEM\05_manuscript\Latex\manuscript.tex`（v2 主稿，688 行）与配套 `Supplementary_Tables.tex`
方法：**不 import、不运行 v2 任何分析脚本**；从原始 per-sample npz 与 per-seed CSV 用自己的代码重算。
复算脚本：`05_manuscript/audit_v3/numbers/v01_npz_recompute.py`（npz→覆盖指标）、
`v02_w6_recompute.py`（w6_seed*.csv→Table 3/α*/κ/m_eff/宽度/两定义）、
`v03_controls_provenance.py`（U-Net/自适应/五折/bootstrap/κ 留出/协议/仓库）、
`v04_adaptive_controls.py`（自适应分数从 npz 独立重算）、
`v05_theory_stats_claims.py`（统计与理论数值 + 183 条 claims 自动比对）、
`v06_finalize_claims.py`。
原始输出：`05_manuscript/audit_v3/numbers/out/`；逐条表：`05_manuscript/audit_v3/claims_map.csv`（183 条：**148 PASS / 17 PARTIAL / 18 FAIL**）。

运行环境（本地 Windows）：`C:\Program Files\Python311\python.exe` + numpy 1.26.4 / pandas 2.2.1。
所有命令均在 `D:\Paper\FEM\05_manuscript\audit_v3\numbers` 下执行；下文“证据”给出 文件+命令+数值。

---

## 0. 复核覆盖与总判定

| 对象 | 覆盖方式 | 结果 |
|---|---|---|
| Table 3 四行（prop/direct/gap/宽度比，mean±sd） | 从 `results/w6_seed0..4.csv` 重算 | **全部 PASS**：0.55324±0.02127 / 0.90182±0.00255 / +34.858±2.035；0.98696±0.00288 / 0.89964±0.00305 / −8.732±0.411；mean 两行亦 PASS |
| §4.2 场层校准 | w6_seed*.csv 重算 | PASS：seed0 最大偏差 0.2279 pp，五种子最大 0.2784 pp；ψ 场覆盖 0.95023±0.00082 |
| §4.3–4.4 α*/κ/m_eff/99.07% | w6_seed*.csv 重算 | PASS：α*=9.3003e-3±5.433e-4，κ=11.307±0.667，min 10.463，1−α*=99.070%，收紧 5.376×，m_eff(seed0)=10.378–11.359（ratio 1.094） |
| §4.5 宽度比 | w6_seed*.csv 重算 | PASS：0.05 处 0.600/1.772/4.402/3.009；1e-4 处 2.012/7.733/14.729/13.136 |
| §4.6 两定义 | w6_seed*.csv 重算 | PASS（数值）：0.97176（0.9659–0.9784）、同时覆盖交点 5.416e-4（4.679e-4–6.252e-4）、比值 147.7/128.0；但比值是**下界**（QoI 交点落在网格外），且 m=784 的陈述与代码不符（见 **#5**） |
| §4.7 Darcy 与三工况 | case_darcy / case_variants npz 重算 | PASS（数值全部）：Darcy 0.95069±0.00057、0.89990、0.89690、−0.30、均值 0.95430、p90 0.90800、交点 0.049998/0.055564；三工况 0.58714/0.52950/0.58188，gap 31.31/37.62/32.54；**但步数标注错误（#6）** |
| §4.8 κ 迁移 | kappa_holdout.csv + npz 独立重算 | PASS 主体：30/30（|ratio−1|≤15.4%）、median 1.0125、κ 跨度 1.7318–14.4908、case median 1.8279–13.6857；**设计效应区间 1.4–2.2 错（#8）** |
| §4.9 机制/S2 | npz 重算 + mechanism_diagnostics.csv | PASS（S2 六列 5 行全部复现：psi 0.1202/0.2413/2.03/…/0.9539 等）；**“77.7%”句错（#7）** |
| §4.10 控制 | npz 重算 + adaptive/bootstrap/folds CSV | PASS 数值（自适应 5 case×RMS/MAD、U-Net、五折、bootstrap CI）；**κ 聚合口径不一致（#9）、“0.43–0.84”错（#3）** |
| 附录 A/B | npz + 代码 + 解析/蒙特卡洛 | 数字 PASS（第二实现 0.57944±0.03458，范围 52.64–62.30 等）；**“第二实现独立性”表述过强（#12）；Prop.3/(1−α)^m 理论错误（#2）** |
| 摘要每个数字 | 上述重算 | PASS 7/10；3 条 PARTIAL/FAIL（“restores target-level”、两数量级比值、m=784 相关） |
| 协议陈述 | 代码 + npz 反推切分 | **FAIL 3 条**：切分随种子重抽、“split never redrawn”、§4.6 被说成 seed-0 单次；另 m=784 与代码（1568）不符 |

---

## 1. 最严重的 10 个问题（按严重度）

### #1 切分不是固定的：每个训练种子都重抽 split，且可从归档 npz 直接证明（FAIL）
- 正文 §3.1（行 166）：“From the 60,000 training samples we draw 40,000 for fitting and 20,000 for calibration with seed 0… Five independent trainings are run on this split and it is never redrawn, so a difference between seeds is a difference in the fitted model alone.”；行 169 又说“The split and its resolution are fixed before any model is trained”。
- 代码：`04_prototype/code/w6_smoke.py` L162–163：`rng = np.random.RandomState(a.seed); idx = rng.permutation(len(Xtr)); cal_idx = idx[:a.n_cal]`；`case_mnist_retrain.py` L62–65、`case_variants.py` L89–92、`case_unet.py` L236–237 同样用训练 seed 抽 split。
- 数值证据：`python v03_controls_provenance.py` → `out/provenance.json`：
  - `case_mnist_Ycal_matches_RandomState_seed_permutation = [true,true,true,true,true]`（逐 seed 的 `Y_cal` 精确等于 `RandomState(seed).permutation(60000)[:20000]` 的 psi 真值）；
  - `cal_truth_identical_across_seeds_case_mnist / unet / confined = false`（4 个种子与 seed0 的校准真值样本不同），**只有 Darcy 是固定切分**（`= true`）。
- 影响：五种子离散度**混入了切分噪声**，正文多次把种子 sd 解释为“模型初始化波动”的论证（§3.1、§4.3、附录 A“comes from the initialization stream”）都失去严格依据。brief P3 已指出，本次复核给出可复现证据。

### #2 理论核心错误：(1−α)^m 被当作传播覆盖的精确值（FAIL，理论核验者 task-4 主责，但 §4.4/附录 B 数值口径受影响）
- 位置：§2.2 行 123、§2.3 行 147、§4.4 行 299、附录 B Prop.3（行 540）。
- 数值证据（`python v05_theory_stats_claims.py` → `out/theory_stats.json`）：m=13、α=0.05 时 (1−α)^m = **0.51334**；iid 对称残差下传播事件 −q≤max_j e_j≤q 的精确概率 = (1−α/2)^m−(α/2)^m = **0.71955**（蒙特卡洛 200,000 次：0.71927±0.00100），两者差 **20.62 pp**。
- 直接后果：按错误公式解 (1−α)^13=0.9 得 α*=0.008072、κ=13.0；按正确公式解 (1−α/2)^13−(α/2)^13=0.9 得 α*_ideal=**0.016144**、**κ_ideal=6.474**。实测 κ=11.307 是理想参照的 **1.75 倍**，而不是“13 个有效独立单元”的近似（`m13_measured_kappa_over_ideal = 1.7467`）。§4.4 行 299 “It equals the number of units…” 必须删除并改用 κ_ideal(m) 语言（brief P1/P2；任务书已要求）。
- 附带：m=784 的理想参照 α*_ideal=2.6876e-4、κ_ideal=391.97（供 v3 写“m 增至 784 时理想收紧需求暴涨”）。

### #3 “cross-seed test-point correlations 0.43 to 0.84 on the loading axes” 数值错误（FAIL）
- §4.1 行 204。重算（`out/ctrl_quantities.json`，源 `results/bootstrap/bootstrap_coverage.csv`）：α=0.05、max 下 loading 轴为 ψ 0.4306 / confined 0.4546 / equibiaxial 0.4365 / shear 0.4425 → **0.43–0.45**；Darcy 0.8403。全表所有 cell 中 loading 最大也只有 0.5885，Darcy 最大 0.9302。“0.84 on the loading axes” 应为“0.84 on Darcy”。v3 可直接写 “cross-seed test-point correlations are 0.43 to 0.45 on the loading axes and 0.84 on the Darcy case”。

### #4 “consistency checker regenerates the reported summary numbers” 不实（FAIL）
- §3.3 行 194、§1 行 76、Data and code availability 行 559 均声称 `w6_finalize.py` 重算“正文报告汇总数”并含五项一致性检查。
- 证据：`04_prototype/code/w6_finalize.py` 的断言是
  `abs(psi['gap'] - 32.10) > 0.05`、`abs(disp['gap'] + 8.97) > 0.05`、`alpha_star` 范围等，全部是 **seed 0 第一实现**值（源 `w6_smoke.csv`）；文件内**不含** 5 种子均值 34.86 / −8.73 / 0.5532 / 0.9018（`provenance.json: w6_finalize_mentions_34.86=false, mentions_5532=false`）。
- 影响：审稿人运行该脚本得到 32.10/−8.97，与正文 Table 3 的 34.86/−8.73 不一致，会直接质疑“一致性检查”。v3 必须让脚本校验 5 种子表（或明确写“校验 seed-0 参考表”并把 5 种子汇总另设脚本）。

### #5 场的“m=784”与代码的 1568 不符；§4.6 同时覆盖交点按 1,568 个条目计算（FAIL，定义级）
- 正文 §3.1 行 163：“…analyse one channel, so m = 784 on the spatial axis”；§4.6 行 341：“Simultaneous coverage of all 784 sites…”。
- 代码 `w6_smoke.py`：`Ytr = load_disp(1)` 为 (N,2,784)，`m = prod(shape[1:]) = 1568`；`q = cp_q(|Y_cal - mu_cal|, α)`（1568 个残差池化）；`cov_simultaneous_allpix = inside.all(1).mean()` 也是 1568 列；`marginal_cov_after_calib = inside.mean()` 同为 1568。归档 CSV `w6_seed0.csv` 的 `m_eff_grid=1568`、`qoi_mask_n=784` 佐证。
- 影响：§4.2 的场层覆盖、§4.6 的 0.972/5.4e-4 都是 2×784 联合池化的结果；正文“784 sites”不准确，且同时覆盖 0.90 所需水平若按单通道 784 重算会更松（比值 148 被高估）。**由于 dispY 的 per-sample 预测未归档，此条无法从归档数值复核，只能由代码判定**——这本身也是 #10 的一部分。

### #6 步数标注错误：confined 与 shear 是 11 步，不是 13 步（FAIL）
- 正文 §4.7 行 372：“The maximum over 13 steps is covered in 0.5871… under confined… under equibiaxial… under shear”；`Supplementary_Tables.tex` S1 第 33 行 “Confined … max over 13 steps”（同一张表第 35 行 shear 又写 11 steps，自相矛盾）。
- 数据：`python v01_npz_recompute.py` → `out/rawdata_checks.csv`：psi 13、confined **11**、equibiaxial 13、shear **11**。主文 §3.1 的“11 to 13 steps”表述是对的，但 §4.7/S1 的行标签错了。数值本身（0.5871/0.5295/0.5819）不受影响。

### #7 “The two differ on 77.7% of Darcy cases” 无依据（FAIL）
- 附录 B.2 行 535：local-at-argmax 记录的是功能性事件 |D|≤q_j*，而“pointwise event |e_J|≤q_j*；The two differ on 77.7% of Darcy cases because the predicted maximiser is not the true maximiser”。
- 重算（`out/mechanism_npz.csv`，`python v01_npz_recompute.py`）：两种覆盖事件在 Darcy 上只有 **0.05%–0.20%** 的样本判定不同；77.7% 恰好 = 1 − 22.3%，而 22.3% 是“预测 maximiser = 真实 maximiser”的命中率（`hit_true_argmax=0.2231`）。该句把 argmax 失配率当成了事件差率。v3 应改为 “the predicted maximiser is not the true maximiser in 77.7% of Darcy cases” 并删除“two differ”从句。

### #8 §4.8 设计效应与倍数区间错误（FAIL/PARTIAL）
- 行 386：“The design-effect estimate m/(1+(m−1)ρ) … gives 1.4 to 2.2 on the sequence axis… it moves the predicted crossing by a factor of five to eight.”
- 重算（`out/ctrl_kappa_holdout_recalc.csv`）：序列轴 meff_corr 实际 **1.587–2.237**（不是 1.4–2.2）；ratio_corr 实际 **4.53–8.45**（有 3/20 个低于 5，“five to eight”偏低）。另“where the measured exponent is 10 to 14”只在用 S1 的 calibration κ 中位数（10.17–13.69）时成立；用第二实现 test-crossing κ 是 9.16–12.03。建议写 “1.59 to 2.24” 与 “a factor of 4.5 to 8.4”。

### #9 U-Net 的 κ=9.98 与 MLP 的 κ=11.31 不是同一聚合口径（PARTIAL/口径不一致）
- 行 428：“Using the same per-seed crossing convention as the MLP baseline, α* = 0.01050 and κ = 9.98.”
- 重算（`out/ctrl_quantities.json`，源 `case_unet/unet_psi_seed*.npz`）：α* = 0.010503（PASS）；**逐 seed κ 的均值 = 10.3085**；而 9.9786 = ln(0.9)/ln(1−mean α*)（`unet_meta_kappa_equals_kappa_at_mean_alpha = true`）。MLP 的 11.31 是逐 seed κ 均值（11.307）。即“same convention”不成立：同一 convention 下 U-Net 应报 10.31，或两处都改报 κ(mean α*)（MLP 为 11.276，差异很小但口径要统一）。

### #10 主空间轴（dispY, 784 sites）的 per-sample 预测没有归档，Table 3 第二行与 §4.5/§4.6 只能靠归档汇总 CSV 复核（可追溯性缺口）
- `out/provenance.json` 的 `npz_inventory`：只有 case_mnist(第二实现 psi)、case_unet(psi)、case_variants(序列)、case_darcy、case_darcy_folds 的 npz；**没有任何 dispY/第一实现主模型的 per-sample 预测**（`dispY_predictions_archived = false`）。
- 影响：Table 3 的 dispY 行、§4.5 的 1.77/3.01、§4.6 的 0.972/5.4e-4 只能从 `w6_seed*.csv`（v2 脚本的二级汇总）复核，无法像 ψ 那样独立到样本级；而 v2 的 DATA_AVAILABILITY 声称归档了“all per-seed prediction archives needed for the reported figures and secondary analyses”（仓库 07_GitHub/DATA_AVAILABILITY.md），与事实不符。v3 必须补归档（E1 计划已要求每样本 npz）或明确承认该行不可逐样本复算。

补充严重问题（第 11–18，见 §2 明细）：§3.2 把 §4.6 说成 seed-0 单次（FAIL）；Darcy 外部算例的“只换数据与边界条件”不实（hidden 512/60 epoch/cosine/weight decay，切分 60/20/20，FAIL）；“restores target-level coverage”实为 93.2–95.0% 过覆盖（PARTIAL，brief P12）；Table 3 mean 行 Verdict “over-covers” 应为 width-only（PARTIAL）；两数量级比值为下界（PARTIAL）；“second implementation independent”过强（PARTIAL）；仓库 URL/DOI 占位符仍在（FAIL，brief P10）；“第二实现”与主实现同 split、同 seed 固定方式，仅 RNG 消耗顺序不同（PARTIAL）。

---

## 2. 逐节复核明细（关键数值；完整 183 条见 claims_map.csv）

### 2.1 Table 3（行 258–274）— 全部 PASS
| 行 | 正文 prop / direct / gap | 复算 (5 seed mean ± sd) |
|---|---|---|
| ψ \| max | 0.5532 (0.0213) / 0.9018 (0.0025) / +34.86 (2.04) | **0.55324±0.02127 / 0.90182±0.00255 / +34.858±2.035** |
| dispY \| max | 0.9870 (0.0029) / 0.8996 (0.0031) / −8.73 (0.41) | **0.98696±0.00288 / 0.89964±0.00305 / −8.732±0.411** |
| ψ \| mean | 0.9999 (0.0001) / 0.9008 (0.0026) / −9.92 (0.26) | **0.99994±0.00009 / 0.90076±0.00256 / −9.918±0.259** |
| dispY \| mean | 0.9976 (0.0003) / 0.9032 (0.0025) / −9.44 (0.23) | **0.99756±0.00027 / 0.90320±0.00248 / −9.436±0.233** |
证据：`python v02_w6_recompute.py` → `out/w6_table3.csv`（逐 seed：ψ 0.5808/0.5634/0.5371/0.5575/0.5274；gap 32.10/33.76/36.44/34.84/37.15）。
表注“四个 direct 值相差在 0.4 pp 内”= 0.356 pp，PASS；“90% vs 91% 需 13,495/组”= 13,494.97（双侧 5%、80% power 的合并方差公式），PASS（但正文未给 power 假设）。

### 2.2 §4.2 场层校准（行 228–243）
- seed0 最大偏差 0.2279 pp（dispY, nominal 0.92）≈ 正文 0.23 pp PASS；五种子最大 0.2784 pp（seed1, dispY, 0.92）PASS；seed0 全水平偏差为正，最小 +0.00385 pp（α=1e-4）≈“0.004 pp”PASS。
- ψ 场覆盖 0.95023±0.00082，与 0.9502±0.0008 PASS。
- “shrinks as the level tightens”：dispY 单调（0.228→0.206→0.190→0.077→0.019→0.012→0.004 pp），ψ 不严格单调（0.018→0.052→0.031→0.025→0.007→0.008→0.004）→ PARTIAL（措辞应限定为 dispY）。
- 注意：14 个点同时落在 ±0.6 pp 内的“同时”断言严格说需要多重性调整（单点 band ≈ ±0.59 pp，14 点同时约 ±0.7 pp），但最大偏差 0.278 pp 远小于任何合理同时 band，结论不受影响。

### 2.3 §4.3–4.4 交点与 κ
- 逐 seed α*：0.0095752 / 0.0090684 / 0.0092691 / **0.0100189**(seed3) / 0.0085697 → 均值 **9.3003e-3 ± 0.5433e-3**（正文 9.3e-3±0.5e-3 PASS；“四种子在 1e-2–1e-3、seed3=0.01002”PASS）。
- κ 逐 seed：10.9507/11.5656/11.3141/10.4634/12.2418 → **11.307±0.667**，min 10.4634（正文 11.3±0.7、min 10.46 PASS）。
- 99.07%、收紧 5.376×、α_Q/α*=10.752（与 κ 差 4.9%）PASS。
- m_eff(seed0) 10.378–11.359、range ratio 1.094、交点值 10.9507 落在区间内 PASS；饱和点 α=1e-4、p=0.9993、m_eff=7.002 PASS。
- “linear interpolation 0.3% away”：线性于 α 的均值 0.0093311，偏 0.332% PASS；逐 seed 最大偏 0.718% ≈ 0.72%，略超“0.7%”→ PARTIAL。
- S4 表六行（0.980/0.990/0.995/0.999/0.9995/0.9999 → levels/ratio/overlap）**逐格复现** PASS（`out/w6_quantities.json: s4_sensitivity`）。

### 2.4 §4.5 宽度比（行 318–336）— PASS
0.05 处 0.600±0.018 / 1.772±0.113 / 4.402±0.286 / 3.009±0.055；1e-4 处 2.012±0.115 / 7.733±0.569 / 14.729±0.669 / 13.136±0.652，均与正文一致。

### 2.5 §4.6 两定义（行 339–354）
- dispY QoI@0.08 = **0.97176**（0.9659–0.9784）PASS；同时覆盖交点 **5.416e-4**（4.679e-4–6.252e-4）PASS；比值 147.7 / seed0 128.0 PASS 数值。
- 但：正文称“the two required levels”之比 ≈150：QoI 覆盖在 α=0.08 已 0.972>0.90，其 0.90 交点位于网格之外（更松），因此 148 是**下界**而非“所需水平之比”→ PARTIAL。
- ψ 同时覆盖 = QoI 覆盖逐 seed 逐档完全相同（最大差 0.0）PASS。
- m=784 vs 1568 问题见 #5。

### 2.6 §4.7 外部算例（行 357–375）
- Darcy（2,000 test, 5 seed）：场 0.95069±0.00057、max prop 0.89990±0.00380、direct 0.89690±0.00353、gap −0.300±0.326；mean 0.95430 / direct 0.89880 / gap −5.55；p90 0.90800 / 0.89620 / −1.18；α=0.08 gap +4.30、α=0.01 −6.86；交点 max 0.049998、p90 0.055564；n=2,000 二项半宽 1.315 pp。全部 PASS（`out/npz_agg.csv`、`out/npz_crossing.csv`）。
- 三工况：confined 0.58714±0.02691（gap 31.31±2.60）、equibiaxial 0.52950±0.05476（37.62±5.40）、shear 0.58188±0.02882（32.54±2.83）；direct 0.90024/0.90568/0.90726。PASS；步数标注 FAIL（#6）。
- Fig.7 caption“三条曲线都在 α≈0.01 穿越”：0.0101/0.0089/0.0105 PASS。
- 外部算例协议差异（行 359 “change only the data and the boundary condition”）：`case_darcy.py` 实际 hidden=512、epochs=60、CosineAnnealingLR、weight_decay=1e-6，切分 6000/2000/2000（60/20/20，而非 40/20/10）→ FAIL（见 #11）。

### 2.7 §4.8 κ 迁移（行 378–389）
- 30/30、median 1.0125、range 1.73–14.49、S1 case median 1.83–13.69 全部 PASS（`out/ctrl_kappa_holdout_recalc.csv`；与归档 `kappa_holdout.csv` 的 max|Δκ| 等已在脚本中比对）。
- 设计效应区间与倍数区间见 #8。
- 口径提醒：归档 `kappa_holdout.py` 的“measured crossing”用 **log10(α)** 插值，而 Table 3/§4.4 的 α* 用 **ln(1−α)–ln p** 插值；两者混用但 16% 边界内不影响结论，v3 应统一并注明。

### 2.8 §4.9 机制诊断与 S2（行 392–410、Supplementary S2）
从 npz 独立重算（第二实现，5 seeds）：
- ψ：q_pool 0.1202、max_j q_j 0.2413、ratio 2.033、prop=joint=arg=0.5794、local 0.9539；
- confined 0.1465/0.2837/1.949/0.5871/0.9522；equibiaxial 0.1089/0.2122/1.998/0.5295/0.9550；shear 0.1333/0.2440/1.849/0.5819/0.9553；
- Darcy 0.0450/0.0972/2.160/0.8999/0.7107/0.9531。
→ **S2 全表 6 列 × 5 行全部复现**（PASS）。`out/mechanism_npz.csv`。
- “pooled 半宽比 final-step 小 1.85–2.03 倍”：case 均值 ψ 2.033 / confined 1.949 / eq 1.998 / shear 1.849（若“three loading axes”仅指三工况，则区间应为 1.85–2.00；含 ψ 才到 2.03）→ PARTIAL（措辞）。
- “top-two predicted gap 0.73–0.82（per-seed 0.714–0.841）”：case 均值 0.730/0.766/0.818/0.750，per-seed 0.7137–0.8406 PASS。
- “local-at-argmax 恢复 0.9522–0.9553”：0.9522/0.9539/0.9550/0.9553/0.9531 PASS。
- Darcy：prop 0.8999、arg 0.9040、joint 0.7107、top-two gap 0.000658、命中真实 max 22.31%、“无 stratum 达 50 校准样本”（最大 46，34–46）全部 PASS。
- **“two differ on 77.7%”FAIL（#7）**。
- 附：ψ 轴的真值 argmax 100% 落在最后一列（列 0/1/2 均值 0/1e-6/1e-4，单调性 100%，`out/rawdata_checks.csv`）→ brief P4 成立：对 max 型泛函该轴实际只有 1 个支配条目，v3 必须在 §3.1 写明 step-0 约定并据此修正理论。

### 2.9 §4.10 控制（行 413–434）
- 自适应分数：从 npz 独立重算（`python v04_adaptive_controls.py` → `out/ctrl_adaptive_recalc*.csv`）：
  - α=0.05 RMS 覆盖 0.93204/0.93738/0.93758/0.93910/0.94950（正文 0.9320/0.9374/0.9376/0.9391/0.9495 PASS）；gap −2.874/−3.714/−3.190/−3.184/−5.260（正文 −2.87/−3.71/−3.19/−3.18/−5.26 PASS）；MAD 全部过覆盖（0.9875–0.9960）。
  - pooled 基线 0.57944/0.58714/0.52950/0.58188/0.89990 与正文一致。
  - RMS 交点：loading 0.0714–0.0734（正文“about 0.07”PASS）；MAD 无交点 PASS。
- U-Net：field 0.94969、prop 0.61858±0.06110、direct 0.90016、gap +28.158±5.664、width ratio 0.6290、α* 0.010503、参数 57,309 —— 全部 PASS；MAD 2/5 seed 过 0.90（0.04678/0.04488，均值 0.04583）、RMS 0/5 —— 与正文“two of five”PASS；但 κ 口径见 #9。
- 五折 Darcy：从 10 个 npz 池化成 10,000 test/seed，再对 2 seed 取平均：max 覆盖 **0.85480 / 0.90090 / 0.96495**（α=0.08/0.05/0.01），direct 0.90025，gap **+4.545 / −0.065 / −6.470**；gap 过零交点 mean 0.050455、range 0.04667–0.05481。正文 0.8549/0.9010/0.9650、0.9004、+4.55/−0.07/−6.47、0.0505（0.0467–0.0548）→ 数值 PASS，prop 与 direct 有 1e-4 级差异（PARTIAL，不影响结论）。
- 配对 bootstrap：B=2000；ψ gap 95% CI **[31.822, 32.966]**（正文 [31.82,32.97] PASS）；Darcy **[−0.430, −0.190]**（正文 [−0.43,−0.19] PASS）；ψ 交点 CI [0.00931,0.01022]；Darcy 交点 CI [0.04288,0.05824]。正文对“条件于 5 个已拟合模型、非总不确定度”的措辞**正确**，PASS（建议 v3 保留该 caveat 并补 E6 的总不确定度）。

### 2.10 附录 A（行 506–511）
- 第二实现（`case_mnist/psi_seed*.npz`）：ψ|max @0.05 = **0.57944 ± 0.03458**（正文 57.9%、sd 3.5 PASS）；逐 seed 0.5264/0.5798/0.5801/0.5879/0.6230 → 范围 **52.64–62.30**；第一实现 52.74–58.08（正文 52.6–62.3 / 52.7–58.1 PASS）；“deficit 28–37 in both”：第二 27.70–37.36、第一 31.92–37.26 PASS（27.70 四舍五入 28）。
- “headline is one draw from a distribution about three points wide; 55.3% read as 55 to 58%”：第二实现 sd 3.46 pp、两实现均值 55.3/57.9 PASS。
- **表述问题**：正文称第二实现“written independently”，但 `case_mnist_retrain.py` 是 76 行、与 `w6_smoke.py` 同架构/同 10 epoch/同 split 规则的近似复制；两实现都显式 `torch.manual_seed(seed)`+`np.random.seed(seed)`，同一 seed 下 split 完全相同（已用 Y_cal 逐 seed 验证），差别仅来自 RNG 消耗顺序（DataLoader 与 randperm 等）。建议 v3 改写为“a second training run with an independent random stream on the same split and architecture”，不要把“独立实现”作为可复现性证据（brief P10 的意图是双实现交叉验证，而现证据只支持“重跑一致”）。

### 2.11 摘要（行 43）与结论（行 498–503）
- 10,000 test、5 seeds、55.3%/90.2%、−8.7 pp、within 6 points、99.1%、+28.2 pp、10k 五折、两数量级：均 PASS/可复现（“两数量级”为下界，PARTIAL）。
- “A site-standardized adaptive score restores target-level coverage in all five settings”：实测 93.2–95.0%，比 90% 目标高 3.2–5.0 pp → **应改 “restores coverage at or above the target”**（brief P12）。
- “a second equation places its crossing at 0.05”：交叉点是插值值且 n=2,000 时 ±1.3 pp 不可分辨，建议摘要写 “an interpolated crossing near 0.05”（正文 §4.7 已有 caveat，摘要缺）。

---

## 3. 协议/代码一致性核查汇总（正文陈述 vs 代码/数据）

| 正文陈述（行号） | 判定 | 证据 |
|---|---|---|
| split 用 seed 0 固定、五种子只变模型（166, 169） | **FAIL** | w6_smoke.py:162–163；provenance.json：Y_cal 逐 seed 等于 RandomState(seed) 排列，且 case_mnist/unet/confined 的 Y_cal 跨 seed 不同 |
| §4.6 两定义对照是 seed 0 单次运行（177） | **FAIL** | §4.6 自身报“average over the five seeds… seeded range”；w6_seed*.csv 复算 0.97176（0.9659–0.9784） |
| 主 MLP：784-256-256-m、10 epoch、batch 128、lr 1e-3、无早停（177） | PASS | w6_smoke.py / meta json（n_fit=40000, n_cal=20000, epochs=10） |
| U-Net 也是 10 epoch（brief P5 提到） | PASS | unet_grid_meta.json `epochs: 10` |
| 五 seeds 真 5 个 | PASS | w6_seed0..4.csv + 各 npz seed0..4 |
| ψ 13 列、col0 为零初态 | PASS | cache/mechmnist_psi.npz：col0 全零、单调 100%、argmax 恒 12 |
| 场输出“一个通道、m=784”（163、341） | **FAIL** | w6_smoke.py 用 1568 列池化 q 与同时覆盖（#5） |
| 外部算例“只换数据与边界条件”（359） | **FAIL** | case_darcy.py: hidden=512、60 epoch、cosine、weight decay、切分 60/20/20 |
| 第二实现“独立编写”、两者只差初始化/ dropout 流（508） | PARTIAL | case_mnist_retrain.py 与 w6_smoke.py 同构同 split；两者都固定 seed，差异仅 RNG 消耗顺序 |
| w6_finalize.py 重算正文报告数（76, 194, 559） | **FAIL** | 断言 seed-0 值 32.10/−8.97；无 5 种子均值（#4） |
| 仓库已在数据可用性中给出（559） | **FAIL** | 正文仍是 [REPOSITORY URL TO BE INSERTED]/[DOI TO BE INSERTED]；本地 07_GitHub 有推送成功日志 |

## 4. 统计措辞核查

1. **±0.6 pp 分辨率使用正确**：n=10,000 时 1.96√(0.9·0.1/10^4)=0.588 pp ≈ ±0.6；n=2,000 为 1.315 pp ≈ ±1.3；两比例半宽 0.6285 pp；8.732/0.6285=13.89 ≥13。PASS。
2. **3,213 / 13,495**：用双侧 5%、80% power、合并方差公式复算 3212.9 / 13494.97 → PASS；但正文未写 power 假设，v3 应补“two-sided 5%, 80% power”。
3. **bootstrap 适用条件表述正确**：正文明确“conditional on the five fitted models … not a total interval over retraining and resampling, or for the Table 3 gap”；脚本亦按测试点配对重采样、q 固定。PASS（这是 v2 里少见的严谨处，v3 应保留并升级为 E6 的总不确定度）。
4. **该做而未做的显著性检验**：全文没有对 gap 做正式检验（两比例 z / 配对 McNemar）。按 v2 自己的分辨率规则，8.73 pp 远大于噪声（两比例半宽 0.63 pp），结论稳健；但 v3 应补 E6 的 z 检验/配对检验（brief E6）。
5. **过/欠覆盖表述**：mean 行“over-covers”与“restores target-level coverage”两处需按 brief P12 改写（width-only；at or above target）。
6. **“±0.6 pp resolution”与“最小差距 8.73 pp 至少 13 倍”自洽**；Table 3 caption“direct 值差 <0.4 pp 不作区分”也自洽。PASS。
7. **“The sign is a property of the axis in five seeds out of five”（行 285）** 与“cross-axis contrast is not identified（行 73/458）”措辞冲突，建议改为“the sign is stable across the five seeds within each axis”。

## 5. 偏差汇总与必改清单（按严重度排序）

**P0（必须改，否则可复现性/正确性受质疑）**
1. 行 166/169/177：删除“split 固定/从未重抽/§4.6 单 seed”陈述；按 brief §5 固定 split seed=0 重跑，或如实报告“split 随训练种子重抽”并重算种子 sd（E1 已按固定 split 设计，v3 应使用 E1 结果）。
2. §2.2/§2.3/§4.4/Prop.3 的 (1−α)^m 用法（#2）——由 theory-verifier 出正式替代文本；数值口径改用 κ_ideal(m)：m=13→6.474，m=784→391.97。
3. §3.3/§1/Data availability 的 w6_finalize 表述（#4）：脚本必须能校验 5 种子均值（或改写并新增脚本）。
4. 补归档 dispY/第一实现的 per-sample 预测，或如实声明该行不可逐样本复算（#10）。
5. m=784 vs 1568（#5）：二选一——(a) v3 把场层限制到单通道 784 重算 §4.2/§4.6（推荐，与正文叙述一致）；(b) 明确写“both channels pooled (1,568 entries)”并重算 5.4e-4/比值。

**P1（数值错误/口径不一致）**
6. 行 204：0.43–0.84 → “0.43 to 0.45 on the loading axes and 0.84 on the Darcy case”（#3）。
7. 行 535：77.7% 句（#7）。
8. 行 386：1.4–2.2 → 1.59–2.24；five to eight → 4.5–8.4；10–14 需注明口径（#8）。
9. 行 428：U-Net κ 9.98 → 统一口径（建议报 mean per-seed κ=10.31，或同时给 κ(mean α*)=9.98；MLP 对应 11.28/11.31）（#9）。
10. 行 372 与 S1：confined/shear 步数 13 → 11（#6）。
11. 行 359：Darcy 训练协议差异必须披露（hidden 512、60 epoch、cosine、weight decay、6k/2k/2k）（#11）。

**P2（措辞/限定条件）**
12. 摘要/§4.10“restores target-level” → “at or above target”；Table 3 mean 行 Verdict → “width-only; not transmission evidence”（brief P12）。
13. “the two required levels”比值 → 明确为下界（QoI 交点位于网格外）。
14. 行 285“sign is a property of the axis”与识别限制的冲突。
15. 附录 A“second implementation”表述（#12）。
16. 行 76/559 的仓库 URL/DOI 占位符（若 v3 用 GitHub 仓库，直接写 https://github.com/keltis8012/fem-coverage-reproducibility 并核实公开可访问；brief P10）。
17. §4.8 与 §4.4 混用两种交点插值口径（log10 α vs ln(1−α)–ln p），v3 统一。
18. §4.2 “shrinks as the level tightens”限定为 dispY（ψ 非单调）。

## 6. 未解决/受数据限制的问题
1. **无法逐样本复算第一实现（Table 3 的 ψ/dispY 两 max 行）**：归档只有 `w6_seed*.csv` 汇总；但 ψ 行可由第二实现 npz 交叉复核（0.5794±0.0346 与 0.5532±0.0213 的关系已验证），dispY 行无 npz。建议 v3 的 E1 产物必须含每样本 npz（brief §5 已要求）。
2. **自适应分数的 per-sample 预测未归档**：本次只能从 npz + 文档定义独立重算（与归档 CSV 完全一致，故可信）；但“U-Net MAD 2/5 交点”等来自 adaptive_summary.md 的二次汇总，我用 npz 重算复核通过（0.04583、2/5）。
3. **Darcy 外部算例的 2,000 test 中 q(α=1e-4) 不可行**（k=ceil(2001·0.9999)=2001>2000 → q=∞，覆盖 1.0）；v2 的 α 网格在 Darcy 上最低可行水平约 5e-4，v3 若要报 α=1e-4 需扩 cal 或说明。
4. **brief P1/P2 的理论修正对 κ 数值的影响**：κ=11.3 本身是实测曲线指数，不因公式错误而无效；但“κ≈有效单元数”“99.07% 与 13 步”之类的解释必须重写（见 #2）。
5. 本报告未复核图件（PDF 图内的数值标注）、未复核参考文献真实性与字数（其他角色负责）。

## 7. 对 v3 正文的具体英文建议（可直接用）

**（a）协议句（替换 §3.1 行 166 与 169）**
> “The 60,000 training samples were partitioned once, with fixed seed 0, into 40,000 fitting samples and 20,000 calibration samples, and the official 10,000 test samples entered neither step. Five training seeds vary only the model initialization and optimization stream, so a seed-to-seed difference is a difference in the fitted model alone. Field calibration and the simultaneous-coverage control were computed on the same partition.”

（若沿用当前“每 seed 重抽 split”结果，则改为：“The partition was redrawn for each training seed with the same permutation rule, so the seed-to-seed spread reported below contains partition variation as well as model variation; the main comparison is replicated on a fixed partition in Section 4.x.”）

**（b）场对象句（替换 §3.1 行 163 或 §4.6）**
> “The step-12 displacement output carries two channels of 784 entries. The peak functional is taken over the vertical channel only (m = 784). The field-level interval and the simultaneous-coverage curve are reported for that same channel (784 entries), so m is the same in the field-level and the functional-level statements.”
（若保留双通道池化，则必须写：“both channels are pooled, giving 1,568 entries for the field-level construction, whereas the peak is over the 784 vertical-channel sites.”）

**（c）步骤数句（替换 §4.7 行 372 与 S1 标签）**
> “The maximum over 11 loading steps is covered in 0.5871 of test cases under confined loading and 0.5819 under shear, and the maximum over 13 steps in 0.5295 under equibiaxial loading, against 0.90 to 0.91 for direct calibration; the gaps are 31.3, 37.6 and 32.5 points.”

**（d）自适应分数结果句（替换摘要与 §4.10 的“restores”）**
> “A site-standardized adaptive score moved propagated peak coverage from 0.58, 0.59, 0.53, 0.58 and 0.90 to 0.93, 0.94, 0.94, 0.94 and 0.95 on psi, confined, equibiaxial, shear and Darcy, at or above the 90% target in all five settings, at the cost of over-covering by 3 to 5 points.”

**（e）Table 3（保留数值，只改 caption/Verdict）**
> Verdict 列：max 两行 “under-covers” / “over-covers”；mean 两行 “width-only (no transmission content)”。
> 表注追加：“Gap = 100 × (direct − propagated); positive means propagation loses coverage. Mean rows are given for width accounting only.”

**（f）机制句（替换行 535 的 77.7% 句）**
> “The local-at-argmax column records the functional event |D| ≤ q_j*, not the pointwise event |e_J| ≤ q_j*. On Darcy the predicted maximiser is not the true maximiser in 77.7% of test cases, so the 0.9531 is an empirical functional-coverage diagnostic rather than the finite-sample residual guarantee of Proposition 2.”

**（g）U-Net κ（替换行 428 末句）**
> “With the same per-seed crossing convention as the MLP baseline, α* = 0.01050 and the mean of the per-seed exponents is κ = 10.31; evaluating κ at the mean α* gives 9.98. The sign and order of magnitude survive the architecture change (U-Net +28.16 points against the MLP +34.86).”

**（h）外部算例协议披露（加在 §4.7 首段）**
> “The Darcy surrogate is a 1,024–512–512–1,024 perceptron trained for 60 epochs with a cosine learning-rate schedule and weight decay 1e-6 on 6,000 fitting, 2,000 calibration and 2,000 test samples. The loading-step cases use the 256–256 perceptron and the 10-epoch protocol of Section 3.2.”

**（i）一致性检查（Data and code availability）**
> “The archive contains `code/w6_finalize.py`, which regenerates the seed-0 reference table and asserts its crossing location, identifiability ratio, absence of a crossing on the spatial axis, triviality of the mean functional and the four gap values; a separate script regenerates the five-seed means of Table 3. Both exit non-zero on mismatch.”

**（j）统计句（补 power 与检验）**
> “At n = 10,000 a two-sided 5% test with 80% power resolves 90% from 92% with 3,213 samples per group and 90% from 91% with 13,495; the design provides the former and not the latter, and no distinction below about 1 point is interpreted. A two-proportion test on the smallest gap (8.73 points, half-width 0.63 points) rejects equality at p < 0.001.”

## 8. 复算产物索引（全部本角色生成，可重跑）
| 文件 | 内容 |
|---|---|
| `numbers/v01_npz_recompute.py` → `out/npz_metrics.csv, npz_agg.csv, npz_crossing.csv, mechanism_npz.csv, darcy_folds_*.csv, rawdata_checks.csv, split_checks.csv` | 5 类 npz 的覆盖/交点/机制/五折重算 |
| `numbers/v02_w6_recompute.py` → `out/w6_table3.csv, w6_field_dev.csv, w6_quantities.json` | Table 3、§4.2–4.6 重算 |
| `numbers/v03_controls_provenance.py` → `out/ctrl_unet_*, ctrl_adaptive_*, ctrl_folds_*, ctrl_bootstrap_*, ctrl_kappa_holdout_recalc.csv, ctrl_quantities.json, provenance.json` | 控制实验 + 协议/仓库核查 |
| `numbers/v04_adaptive_controls.py` → `out/ctrl_adaptive_recalc*.csv, leftovers.json` | 自适应分数从 npz 独立重算 |
| `numbers/v05_theory_stats_claims.py` → `out/theory_stats.json, out/claims_map.csv` | 统计/理论数值 + claims |
| `numbers/v06_finalize_claims.py` → `claims_map.csv`（183 行，11 列） | 最终逐条映射表 |

一键重跑：`cd D:\Paper\FEM\05_manuscript\audit_v3\numbers; python v01_npz_recompute.py; python v02_w6_recompute.py; python v03_controls_provenance.py; python v04_adaptive_controls.py; python v05_theory_stats_claims.py; python v06_finalize_claims.py`。
