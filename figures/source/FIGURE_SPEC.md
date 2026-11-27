# 主文 10 图规格与图注（终稿编号）

结论：**10 张主图足够，但前提是“10 个证据单元”，不是 10 张单图。** 本套共 **22 个 panel**，信息密度与标杆 17–23 图的正文相当。若拆成单 panel，10 张不够；若保持现在的多 panel，10 张是合适的。

编号已按**正文首次出现顺序**排列，不是设计文件名顺序。

| 图 | 文件 | panel | 唯一 claim | 数据源 |
|---|---|---:|---|---|
| Fig 1 | `fig01_study_design` | 2 | 场级保证约束的是场；传播区间与直接区间是同一预测上的两个对象 | `case_mnist/psi_seed0.npz`, `cache/mechmnist_img.npz`, `cache/mechmnist_disp.npz` |
| Fig 2 | `fig02_calibration` | 2 | 场层校准到 ±0.23 pp，缺口不是校准伪影 | `w6_final.csv` |
| Fig 3 | `fig03_coverage_crossing` | 2 | 交点只在加载步轴存在；空间轴全程不过 0.90 | `w6_seed{0..4}.csv` |
| Fig 4 | `fig07_kappa` | 2 | κ 只在可识别时报；阈值稳健 | `w6_final.csv`, `kappa_threshold_sensitivity.csv` |
| Fig 5 | `fig05_width_frontier` | 2 | 覆盖是用宽度买的；失败构型恰是最窄的 | `w6_seed{0..4}.csv` |
| Fig 6 | `fig06_two_definitions` | 1 | 同一预测、两个判据，所需场层差两阶 | `w6_seed{0..4}.csv` |
| Fig 7 | `fig08_external` | 2 | 符号依赖层级而非轴；三工况复现缺口 | `darcy_grid.csv`, `variants_grid.csv` |
| Fig 8 | `fig04_mechanism` | 3 | 缺口来自 q_pool 与 argmax 处 q_j 的尺度错配 | `case_mnist/psi_seed0.npz`, `case_darcy/pred_seed0.npz`, `mechanism_diagnostics.csv` |
| Fig 9 | `fig09_adaptive_controls` | 3 | 修复有效但非普适；MAD/RMS 随架构翻转，U-Net MAD 2/5 | `adaptive_scores.csv`, `case_unet/unet_psi_seed*.npz` |
| Fig 10 | `fig10_uncertainty` | 3 | 头条数字是抽样；bootstrap 与 seed s.d. 不是同一量 | `bootstrap_coverage.csv`, `w6_seed*.csv`, `case_mnist/psi_seed*.npz` |

数据断言脚本：`verify_fig_data.py`，当前 **23/23 PASS**。

## 图注（终稿短版）

**Figure 1.** Two calibration targets on one fitted surrogate. (a) A representative failing test case: input digit, FE displacement field, surrogate, and predicted psi series with the pooled 95% interval; orange marker, predicted peak. (b) Propagated and directly calibrated intervals for the same peak; black line, true peak. The propagated interval is narrower and misses it.

**Figure 2.** Field-level calibration at seven nominal levels for the psi and displacement models (seed 0; n = 10,000 per level). (a) Empirical against nominal coverage; the dashed line is the identity. (b) Signed deviation; the band is the ±0.6 pp binomial resolution. Both models stay inside the band.

**Figure 3.** Propagated coverage of the maximum against α for the two axes (five seeds; bands, seed range; n = 10,000). (a) The loading-step peak crosses 90% near α = 9.3×10⁻³; the spatial peak stays above it. (b) Zoom; ticks, per-seed crossings; dashed line, their mean.

**Figure 4.** Identifiability of the coverage-curve exponent for the psi peak. (a) m_eff against α for the reference seed; bars are two binomial standard errors, the dashed line is κ = 11.3, and the band is ±1 s.d. (b) Range ratio against the saturation cut; the dashed line is the 1.3 criterion.

**Figure 5.** Width cost of propagation (five seeds; n = 10,000). (a) Width ratio against α; error bars are seed s.d. and the dashed line is equal width. (b) Coverage against width ratio for the two maximum functionals; the failing psi configuration is the narrowest at α = 0.05.

**Figure 6.** Two coverage criteria on identical displacement predictions (five seeds; bands, seed range; n = 10,000, 784 sites). Propagated QoI coverage reaches 0.972 at α = 0.08, whereas simultaneous coverage of all sites reaches 0.90 only near α = 5.4×10⁻⁴.

**Figure 7.** External cases at α = 0.05 (five seeds; bands, seed range). (a) Darcy pressure field: the gap between direct and propagated coverage changes sign near α = 0.05. (b) Three loading protocols: all three maximum curves cross near α = 0.01. Test sizes are 2,000 for Darcy and 10,000 for the protocols.

**Figure 8.** Mechanism of the transmission gap at α = 0.05. (a) Residual sequence for a failing psi case; q_pool is the pooled half-width and q_j the site-wise half-width at the predicted maximiser j*. (b) Darcy residual field; circle, predicted maximiser. (c) Site-wise to pooled half-width ratio across the five cases; bars, seed means; dots, seeds.

**Figure 9.** Controls on the scoring rule and architecture (five seeds; bands, seed range). (a) MLP and (b) U-Net coverage for pooled, MAD and RMS; target 90%. (c) Fraction of seeds with a crossing; U-Net MAD crosses in two of five.

**Figure 10.** Uncertainty of the reported gaps. (a) Paired test-point bootstrap 95% intervals for the loading cases at α = 0.05, second implementation (B = 2,000). (b) The same for Darcy, on a separate scale. (c) Per-seed psi coverage under the first and second implementations; dashed lines are means.

## 表的分工（避免图表重复）

**主文 4 表 + 补充 4 表。** 图承担趋势/机制，主表承担定义、设置、主结果与报告规则；精确的外部案例、机制诊断、controls 和 κ 阈值表移入 Supplementary Tables S1–S4。正文不再逐项复述表内数字；每条图注只保留 1 个 verdict。

| 表 | 作用 |
|---|---|
| Table 1 | 四种 coverage 定义 |
| Table 2 | 固定设置（split、n、seeds、α 网格） |
| Table 3 | 主结果快照（α=.05，四行） |
| Table 4 | reporting checklist |
| Supplementary Table S1 | 外部案例精确值（对应 Fig. 7） |
| Supplementary Table S2 | 机制诊断精确值（对应 Fig. 8） |
| Supplementary Table S3 | controls 精确值（对应 Fig. 9） |
| Supplementary Table S4 | κ 阈值敏感性（对应 Fig. 4b） |

## 视觉规则

- 190 mm 双栏 / 90 mm 单栏；Arial 8 pt；无图内标题、无图内说明段。
- Okabe–Ito 色盲友好：blue `#0072B2`、orange `#D55E00`、green `#009E73`、purple `#CC79A7`；同一图内 ≤3 色相。
- 每条曲线双重编码（颜色 + 线型/标记），灰度打印仍可区分。
- panel 标签 `(a)(b)` 置于坐标区外；多 panel 共享轴时只保留必要刻度。
- 图注 39–54 words；对象/panel 清单 → 编码 → 一个 verdict；数值只在必要时出现。
- 不使用“surprisingly / obviously / notably”等评价词。
