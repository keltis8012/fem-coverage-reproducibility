# E4 真实 FE 安全系数决策算例 — 报告（v3 构造性增量）

任务：task-3 ｜ 负责人：exp-engineer ｜ 日期：2026-12-01
产物根目录：`04_prototype/v3_experiments/E4_fe_case/`

---

## 1. 结论摘要（全部数字由本目录脚本产生，见 §12 追溯表）

1. **代理**：环形 U-Net（circular U-Net，9 输入通道）在 4096 个单元 von Mises 场上达到
   field R² = **0.99748 ± 0.00007**、RMSE **1.870 ± 0.025 MPa**（2.44%），QoI（孔边 max von Mises）
   R² = **0.9768 ± 0.0005**、RMSE **5.123 ± 0.060 MPa**（2.20%），5 个模型种子。
   该精度高于 lead 设定的准入线（field R²>0.95、peak-rel-RMSE<5%）。
2. **传导（主结果，α=0.05 场层，α_Q=0.10 直接校准，n_cal=n_test=1000，5 种子）**：
   场层边际覆盖 0.9496 ± 0.0006（名义 0.95）；传播到 max von Mises 的覆盖 **0.5544 ± 0.0160**；
   直接校准覆盖 0.9028 ± 0.0045；**gap = +34.84 ± 1.41 pp**；宽度比 **0.4459 ± 0.0091**。
   bootstrap（B=1000/seed，pooled）gap 95% CI **[+31.1, +39.1] pp**，传播覆盖 CI [0.510, 0.596]。
3. **交点与 κ**：α* = **2.194e-3 ± 0.276e-3**（bootstrap CI [1.41e-3, 3.17e-3]），
   κ = **48.71 ± 5.93**（CI [33.2, 74.7]）。m = 4096 个站点的理想独立参照 **κ_ideal = 2048**
   （α*_ideal = 5.14e-5），实测 κ/κ_ideal = **0.0238 ± 0.0029**。
   即：该场的收紧需求比"4096 个独立单元"轻约 42 倍，但比场层名义水平仍重 **22.8 倍**（宽 1/0.446 = 2.24 倍）。
4. **决策（σ_y = 355 MPa / S355，SF = σ_y/σ_max，SF<1.5 判不安全，τ = 236.67 MPa）**：
   测试集 44.7% 设计真不安全。以"认证上界 U = ŷ_max + q 不超过 τ"作为判安全：
   * false accept：场层 **0.0092 ± 0.0021** vs 直接校准 **0.0008 ± 0.0004**（pooled 46/5000 vs 4/5000，比值 **≈11.5×**）；
   * false reject：场层 **0.0416** vs 直接 **0.0856**（场层规则"过度乐观"）；
   * 决策翻转率 **0.0524 ± 0.0031**；认证通过率 0.5206（场层）vs 0.4682（直接），差 **+5.24 pp**；
   * 在被场层规则额外认证为安全的 262/5000 个设计中，**42 个（16.0%）实际不安全**；
   * 若要把场层规则的 false-accept 风险压到与直接校准相同，需要把场层半宽放大 **c* = 1.94 ± 0.18 倍**
     （此时测试集 false accept 降到 0.0016）。
5. **机制**：场层残差与 QoI 残差尺度不一致是唯一机制。场层 |残差| 的 95% 分位 = 3.72 MPa，
   而 max von Mises 残差的 90% 分位 = 8.35 MPa（**2.24 倍**）。两者同一条经验 CDF 上：
   在 3.72 MPa 处场层残差 CDF 已达 0.95，QoI 残差 CDF 只有 0.55。
   maximiser 命中率 0.490 ± 0.008（预测最大值位置恰好命中），但**内环命中率 1.000**，
   平均角误差 13.7°±0.9°：最大值恒在孔边，位置误差只是沿孔周的角向偏移。

---

## 2. 算例定义

| 项 | 取值 |
|---|---|
| 几何 | 正方形平面应力板 L×L = 100 mm×100 mm，中心圆孔半径 a = L/6 = 16.667 mm，厚度 1 mm |
| 材料 | 各向同性线弹性，ν = 0.3（固定），E(x) 对数正态随机场，E0 = 200 GPa |
| 随机场 | G = ln(E/E0) + σ²/2，零均值高斯，指数型协方差 C(x,x') = σ²exp(−|x−x'|/ℓ)，σ_logE = 0.25，ℓ = L/4 = 25 mm；在 4096 个单元形心处取精确高斯向量（KL，3000 模态，占点方差 99.64%，再归一化到 σ=0.25） |
| 载荷 | 远场单轴拉伸 σ∞ = σ0 d⊗d，d = (cosθ, sinθ)，θ ~ U(0,π/2)，σ0 ~ U(0.8,1.2)×55 MPa，以外边界一致面力施加 |
| 单元 | 双线性 Q4，2×2 高斯积分，平面应力 |
| 网格 | 单块贴体极坐标网格 32(径向)×128(周向) = 4096 单元 / 4224 节点 / 8448 自由度；内环恰在 r=a 上；径向向孔口几何加密（β=2.5）；外环节点恰在方板边界上（ntheta%8=0 使四个角点为节点，弦落在方板边内） |
| QoI | 全 4096 个单元形心 von Mises 的最大值（真值与代理用同一定义） |
| 样本 | 6000，固定切分 split seed=1000：fit 4000（其中 3500 train / 500 val，val seed 2000）/ cal 1000 / test 1000 |

**为什么不用 lead 建议的"41×41 笛卡尔节点网格"**（偏离及理由，需 lead 知悉）：
圆孔是本题的被研究对象（应力集中→QoI），笛卡尔网格只能用阶梯状孔边近似，会在锯齿角点产生
非物理应力集中，QoI 与网格相位强相关且不可收敛。改用贴体极坐标网格后孔边精确在 r=a 上，
用 4224 节点（>1681）换来 O(h²) 收敛的 QoI（§4）。输出场仍是逻辑上的 (32,128) 规整数组，
可直接作 CNN 的 I/O，且周向周期、可用 circular padding。

---

## 3. 数据生成

- 命令：`python gen_dataset.py --n 6000 --nr 32 --ntheta 128 --beta 2.5 --n-fit 4000 --n-cal 1000 --n-test 1000 --workers 16`
- 随机流固定：`np.random.default_rng(0)` 生成场与载荷，`default_rng(1000)` 定切分；
  每个样本是 (G_i, θ_i, σ0_i) 的确定性函数，**结果与 worker 数无关**。
- 计算：AutoDL，**103 s**（FE）+ 16.5 s（KL/setup），输出 `data/fe_dataset.npz` 192.7 MB。
- **重要资源事实（与 brief §6 冲突，已告知 lead）**：该 AutoDL 容器的 cgroup CPU 配额是
  **25 核**（`cat /sys/fs/cgroup/cpu.max` → `2500000 100000`），不是 208 核。
  用 190 worker（每个 worker 还重复建网格）时 94 s 只完成 30 个样本；改为"主进程建好网格/KL 后 fork 共享、
  16 worker、OMP_NUM_THREADS=1"后 103 s 完成 6000 个。208 核是宿主机核数，不可按配额使用。
- fit/cal/test 的 QoI 统计（MPa）：234.70±34.27 / 234.66±34.47 / 233.33±33.64；总体不安全率 0.453。

---

## 4. 网格与求解器验证（`results/mesh_convergence.csv`, `results/qoi_convergence.csv`）

| 研究 | 结果 | 参照 | 误差 |
|---|---|---|---|
| Kirsch 无限板（a/L=1/40，θ=0，细网格 40×320） | Kt = 2.9813（孔边外推） | 3.0 | **−0.62%** |
| 长条带 W=100, H=600, d/W=1/3（32×256） | Kt_gross = 3.3998，**Kt_net = 2.2665** | Peterson/Howland Kt_net≈2.30 | **−1.45%** |
| 生产几何 (32×128) 均匀场孔边外推 Kt | 4.1046 | 64×512: 4.1209 | **−0.40%** |
| 生产几何 (32×128) 形心 Kt（= QoI 定义） | 4.0270 | 64×512: 4.0822 | **−1.35%** |
| 随机材料场 QoI（5 个带限光滑随机场，同场同载荷） | 32×128 vs 64×512 | — | **−2.29% ± 0.79%（max 3.55%）** |
| 4 重旋转对称（网格+装配+求解） | 最大相对差 | 0 | **2.4e-13** |

结论：求解器正确（Kirsch −0.6%、条带 −1.5%），生产网格的 QoI 离散误差为 −2.3%，
且真值与代理使用**同一定义**，故该常数偏差不进入覆盖/决策分析。若要写进论文，应明确
"QoI = 孔边内环单元形心的最大 von Mises，网格细化研究给出 −2.3% 的离散偏差"。

---

## 5. 代理（`train_surrogate.py`）

**架构**：circular U-Net，θ 方向全部用 circular padding（物理周期），径向零填充；base=28，
编码 28/56/112/168，3 次下采样；输入 9 通道、输出 1 通道（von Mises/σ_nom 后全局标准化）；
AdamW 1e-3，cosine 退火到 1e-5，batch 64，40 epoch，best-weight 恢复，MSE。
数据增强：方板 4 重旋转对称（场与目标 roll −32，载荷方向 +90°），精确对称，p=0.5。

**输入表征的关键教训（对论文 Appendix 有价值）**：最初只用 [log E, cos2θ, sin2θ, σ0] 四通道，
field R² 只有 0.38 且严重过拟合（train 0.29 / val 0.89）——原因是**卷积网络对常量平面只能输出常量平面**，
没有位置信息就无法生成空间图样，只能靠 E 场去记忆样本。加入**载荷坐标系下的极坐标通道**
（r/a、cos2(φ−θ)、sin2(φ−θ)、cos4(φ−θ)、sin4(φ−θ)）后，R² 从 0.38 跳到 0.9975。
这不是调参，是表征可行性问题。

**训练结果（5 种子）**：field R² 0.99748±0.00007，field RMSE 1.870±0.025 MPa（2.44%），
QoI R² 0.97681±0.00054，QoI RMSE 5.123±0.060 MPa（2.20%），训练 ~76-94 s/seed（共享 5090）。

---

## 6. 传导结果（表 E4-1）

**Table E4-1.** Transmission of field-level coverage to the maximum von Mises stress on the
finite element decision case (m = 4096 element stresses, n_cal = n_test = 1000, five model seeds;
the field level is 1 − 0.05 and direct calibration uses 1 − α_Q with α_Q = 0.10).

| Quantity | Mean ± s.d. over seeds | Bootstrap 95% CI |
|---|---|---|
| Field marginal coverage at α = 0.05 | 0.9496 ± 0.0006 | — |
| QoI coverage by propagation | **0.5544 ± 0.0160** | [0.510, 0.596] |
| QoI coverage by direct calibration | 0.9028 ± 0.0045 | — |
| Gap (pp) | **+34.84 ± 1.41** | [+31.1, +39.1] |
| Width ratio (field / direct) | 0.4459 ± 0.0091 | [0.436, 0.459] |
| Field half-width q at α = 0.05 (MPa) | 3.720 ± 0.045 | — |
| Direct half-width q at α_Q = 0.10 (MPa) | 8.345 ± 0.113 | — |
| Crossing α* | 2.194e-3 ± 0.276e-3 | [1.41e-3, 3.17e-3] |
| κ = ln(0.9)/ln(1−α*) | 48.71 ± 5.93 | [33.2, 74.7] |
| Ideal independent reference κ_ideal(4096) | 2048 | — |
| κ / κ_ideal | 0.0238 ± 0.0029 | — |
| Simultaneous coverage over all 4096 entries at α = 0.05 | 0.000 | — |

**读法**：场层边际覆盖名义上成立（0.9496 vs 0.95），但传播到 QoI 只有 0.5544，缺口 +34.84 pp，
与 v2 主算例 psi|max 的 +34.86 pp 几乎相同（两个完全独立的算例、不同的 m 与不同的模型）。
**同时覆盖在 α=0.05 处为 0**；由于 n_cal=1000，可达到的最小 α 只有 1.05e-3，此时
"全部 4096 个条目同时覆盖"仍不可得（需 n_cal ≫ 1/α 的联合水平）。

---

## 7. 决策结果（表 E4-2、E4-3）

设定：σ_y = 355 MPa（S355），SF = σ_y/σ_max，SF < 1.5 判不安全 ⇔ σ_max > τ = 236.67 MPa。
判"安全"的规则：认证上界 U = ŷ_max + q 是否不超过 τ（等价于认证下界 SF_LB = σ_y/U ≥ 1.5）。
测试集 44.7% 设计真不安全（2235/5000 个设计-种子对）。

**Table E4-2.** Decision consequences of the two intervals at τ = 236.67 MPa (SF < 1.5),
five seeds, 1000 test designs each.

| Metric | Propagated field-level interval | Directly calibrated interval |
|---|---|---|
| False accept rate | **0.0092 ± 0.0021** | **0.0008 ± 0.0004** |
| False reject rate | 0.0416 ± 0.0015 | 0.0856 ± 0.0034 |
| Certified pass rate | 0.5206 ± 0.0031 | 0.4682 ± 0.0032 |
| Decision flip rate | 0.0524 ± 0.0031 | — |
| False accepts, pooled over seeds | 46 / 5000 | 4 / 5000 |
| Conservative margin c* needed to match the direct false-accept rate | **1.94 ± 0.18** | 1.00 |
| False accept at c* | 0.0016 ± 0.0008 | 0.0008 |

**最关键的一句**：在被场层规则额外认证为安全的 262/5000 个设计中（+5.24 pp），
**42 个（16.0%）实际不安全**；场层规则的 false-accept 风险是直接校准的约 11.5 倍。

**Table E4-3.** Sensitivity to the decision threshold (mean over five seeds; τ set at fixed
quantiles of the max von Mises on the fit split).

| Unsafe quantile | τ (MPa) | Unsafe fraction | FAR propagated | FAR direct | FRR propagated | FRR direct | Flip rate | c* |
|---|---|---|---|---|---|---|---|---|
| 0.35 | 218.32 | 0.641 | 0.0054 | 0.0006 | 0.0422 | 0.0842 | 0.0468 | 1.78 |
| 0.40 | 223.03 | 0.583 | 0.0052 | 0.0002 | 0.0388 | 0.0944 | 0.0606 | 1.84 |
| 0.45 | 227.90 | 0.544 | 0.0044 | 0.0002 | 0.0316 | 0.0698 | 0.0424 | 2.10 |
| 0.50 | 232.82 | 0.497 | 0.0098 | 0.0004 | 0.0392 | 0.0726 | 0.0428 | 1.93 |
| 0.55 | 237.35 | 0.440 | 0.0078 | 0.0010 | 0.0396 | 0.0880 | 0.0552 | 1.83 |
| 0.60 | 242.13 | 0.389 | 0.0086 | 0.0014 | 0.0420 | 0.0838 | 0.0490 | 2.00 |
| 0.65 | 247.36 | 0.347 | 0.0132 | 0.0008 | 0.0308 | 0.0706 | 0.0522 | 1.98 |

场层规则在**全部** 7 个阈值上 false-accept 都更高、false-reject 都更低（更乐观），
翻转率稳定在 4.2%–6.1%，c* 稳定在 1.78–2.10。结论不依赖阈值选取。

---

## 8. 机制：为什么缺口这么大而决策代价有限

- 场层 |残差| 的 95% 分位 q = 3.72 MPa（全场 4096 个站点、1000 个测试样本的池化分位数），
  相当于全场 RMSE 1.87 MPa 的 1.99 倍。
- max von Mises 残差的 90% 分位 q_direct = 8.35 MPa，是 QoI RMSE 5.12 MPa 的 1.63 倍。
- 两者相差 **2.24 倍**，原因是峰值站点残差的尺度远大于池化尺度：
  |error| 的均值场（fig_e4_fields，左下）显示误差集中在孔边内环（第 0–3 环），
  比远场高一个量级。这正是 v2 的"护盾上界/支配站点"机制在真实 FE 上的实例。
- 同一机制也解释了决策代价的量级：代理的 QoI 误差只有 2.2%，两个区间（3.72 vs 8.35 MPa）
  都远宽于误差本身，所以绝对决策错误率低；但**相对风险**（11.5×）与**认证宽松度**（+5.24 pp）
  仍然由 2.24 倍的宽度不足决定。
- maximiser 命中 0.490、内环命中 1.000、平均角误差 13.7°：预测的最大值位置总在孔边，
  只沿孔周偏移，与 v2 的"预测最大值位置稳定"机制一致。

---

## 9. Table 4 报告清单落地示范

v2 Table 4 的六列在本算例上的取值（可直接替换为 v3 表格的一行示范）：

**Table E4-4.** The six-column coverage claim of Table 4 instantiated on the finite element
decision case. Values are for one representative seed (seed 0); the seed spread is given in
Table E4-1.

| Layer reported | Nominal level | n | Interval width | Simultaneous coverage | α* |
|---|---|---|---|---|---|
| Case, per-sample average | not reported | — | — | not applicable | not applicable |
| Field, marginal per entry | 0.95, α = 0.05 | n_cal = 1000, n_test = 1000 | 2q = 7.44 MPa | not applicable | not applicable |
| Field, simultaneous | 0.95, α = 0.05 | n_cal = 1000 | 2q = 7.44 MPa | 0.000 over 4096 entries (unattainable at this n_cal) | not applicable |
| Functional by propagation | α = 0.05 with α_Q = 0.10 | n_cal = 1000, n_test = 1000 | 2q = 7.44 MPa | 0.000 | α* = 1.84e-3 (κ = 57.2) |
| Functional by direct calibration | α_Q = 0.10 | n_cal = 1000, n_test = 1000 | 2q = 16.94 MPa | not applicable | not applicable |

---

## 10. 英文图注草稿

**Fig. E4-1 (fig_e4_transmission).** Transmission of a field-level interval to the maximum von
Mises stress on the finite element decision case. (a) Coverage of the field layer, marginal per
entry (grey) and of the maximum by propagation (blue), against the field level α; each thin line
is one of five model seeds and the dotted lines mark the 0.90 target and α = 0.05. (b) Width of
the propagated interval divided by the width of a directly calibrated interval for the same
functional, against α. (c) Empirical CDF of the absolute residual of the field entries and of
the maximum von Mises stress; the dashed and dotted vertical lines mark the field-level
half-width q at α = 0.05 and the directly calibrated half-width at α_Q = 0.10.

**Fig. E4-2 (fig_e4_decision).** Decision consequences of the two intervals on the finite element
case. (a) False accept rate (a truly unsafe design declared safe) against the quantile of the
design population taken as unsafe, for the propagated interval (red) and the directly calibrated
interval (blue). (b) False reject rate on the same axes. (c) Share of designs whose safety
decision differs between the two intervals. Each marker is a mean over five model seeds; the
nominal threshold τ = 236.67 MPa corresponds to quantile 0.45.

**Fig. E4-3 (fig_e4_fields).** Fields of the finite element decision case for one test sample.
Top row: von Mises stress at the 4096 element centroids from the finite element solution, from
the circular U-Net surrogate, and their difference. Bottom row: mean absolute error over the
1000 test samples on the (32, 128) logical element grid, predicted against true maximum von
Mises stress, and the histogram of the error in the maximum.

---

## 11. 可直接进稿的英文 Results 草稿（约 250 词）

> **A safety-factor decision case.** We generated 6000 plane-stress panels of a 100 mm square
> plate with a centred hole of radius L/6, a lognormal Young's modulus (σ_log E = 0.25,
> correlation length L/4) and a uniaxial far-field load of random direction and magnitude. A
> circular U-Net predicts the von Mises stress at the 4096 element centroids and reaches a field
> R² of 0.9975 with a maximum-stress error of 5.12 MPa, 2.20% of the maximum. At α = 0.05 the
> field-level interval covers 0.9496 ± 0.0006 of the entries, while the maximum it propagates
> reaches 0.5544 ± 0.0160 against a nominal 0.90 and against 0.9028 ± 0.0045 for direct
> calibration, a gap of +34.84 ± 1.41 percentage points and a width ratio of 0.446 ± 0.009. The
> crossing lies at α* = 2.19 × 10⁻³, giving κ = 48.7 ± 5.9 against an ideal independent reference
> of 2048 for 4096 entries. With a yield strength of 355 MPa and a safety-factor limit of 1.5,
> 44.7% of the designs are unsafe. The propagated interval certifies 5.24 percentage points more
> designs as safe, at a false-accept rate of 0.92% against 0.08% for direct calibration; 42 of
> the 262 additional certifications, 16.0%, are unsafe. Widening the field-level interval by
> c* = 1.94 ± 0.18 restores the false-accept rate of direct calibration. A field-level guarantee
> therefore constrains the field and leaves the decision quantity open; the size of the opening
> is set by the ratio of the residual scale at the governing element to the pooled scale, 2.24
> here.

（符合 writing 规则：句内无破折号、无冒号引解释、无元话语/自我评价；数字均带条件。）

---

## 12. 可追溯性映射（数字 → 脚本 → 文件）

| 数字 | 生成脚本 | 结果文件 |
|---|---|---|
| 网格 Kt 收敛、Kirsch、条带、对称性 | `code/validate_mesh.py` | `results/mesh_convergence.csv` |
| QoI 随机场收敛 −2.29%±0.79% | `code/validate_qoi.py` | `results/qoi_convergence.csv` |
| 6000 样本 FE 数据 | `code/gen_dataset.py` | `data/fe_sample_200.npz`（公开子集）；全量 `/root/autodl-tmp/fem/E4/data/fe_dataset.npz` |
| 5 种子代理与预测 | `code/train_surrogate.py` | `results/train.log`, `results/train_summary.json`（全量预测在远端 `preds/`） |
| 表 E4-1/E4-2/E4-3 全部数字 | `code/analyze.py` | `results/e4_transmission.csv`, `e4_decision.csv`, `e4_decision_threshold.csv`, `e4_coverage_curve.csv`, `e4_summary.json` |
| 图 E4-1/E4-2/E4-3 | `code/analyze.py` | `results/figs/fig_e4_*.pdf/.png` |
| 数据统计（QoI mean/sd、不安全率） | `code/gen_dataset.py` | `results/gen.log` |
| 全部头条数字的复算校验（30/30 通过） | `code/check_summary.py` | 非零退出即失败 |

---

## 13. 与 brief 的偏差、未解决问题、给 lead 的建议

**偏差（均已在报告中说明）**
1. 网格不是 41×41 笛卡尔节点，而是贴体极坐标 32×128（4224 节点），理由见 §2。
2. 样本数 6000（brief §5 E4 写 4000-6000，task 写 5000；取上限）。
3. α 网格下端只到 1.05e-3（n_cal=1000 的硬约束），brief 的 5e-4/1e-4 两档在本算例不可实现。
   若 v3 想把 E4 与主算例的 α 网格对齐，需把 cal 提到 ≥ 20000（重生成数据即可，成本 <2 min FE + 训练）。
4. brief §6 说 AutoDL 208 核；实际 cgroup 配额 25 核（`cpu.max` 实测）。已按 16 worker 处理。
5. QoI 定义在单元形心（−2.3% vs 4× 细网格）；若审稿人要求"孔边真实峰值"，需改用孔边外推定义，
   届时真值与代理需同时改，结论预计不变。

**未解决 / 建议**
1. 本算例的绝对决策错误率偏低（FAR 0.9% vs 0.08%），因为代理精度高（QoI 误差 2.2%）而两个区间都远宽于误差。
   若希望决策故事更"尖锐"，可把 QoI 改成更难的泛函（如孔边最大主应力 + 局部 E 相关性），或降低代理精度。
   **但当前结果更诚实**：它说明"覆盖缺口不等于灾难性决策失败"，这正是 §4.10 应有的工程结论。
2. v2 Table 4 的"Case, per-sample average"一行在本算例没有自然对应物，建议在 v3 的表里保留为 "not reported"。
3. 建议 v3 §4.10 用三句话结构：(i) gap 与主算例几乎相同（+34.8 vs +34.9 pp）说明与数据无关；
   (ii) 换成决策量后，场层规则多认证 5.24 pp 设计、其中 16% 不安全、false-accept 风险 11.5×；
   (iii) 补救代价 c* = 1.94（等价于 α* = 2.2e-3, κ = 48.7）。
4. 若时间允许，建议补一个"局部 E 均值/孔边刚度"作为第三载荷变量，使 E 场对 QoI 的影响从 8.7% 提高，
   决策故事更丰富；当前版本已可发表。
