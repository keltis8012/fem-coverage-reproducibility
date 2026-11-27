# E-M1：site-wise 标准化残差 conformal 分数（五 case × 五 seed）

只读每样本 npz，纯 numpy，不重训、不改稿件。分位数与正文同口径：`k=ceil((n+1)(1-alpha))`, `q=s_[k-1]`（n = n_cal × m_sites，为全部 cal 条目）。
场层区间三种构造：`pooled_const`（mu±q，原基线）、`adaptive_mad`（sigma_j=1.4826·median|e_ij−median e_ij|）、`adaptive_rms`（sigma_j=sqrt(mean e_ij²)）；自适应分数 s_ij=|e_ij|/(sigma_j+eps)，eps=1e-6·median(sigma)，区间 mu_te_j±q_s·sigma_j。QoI 由区间算术 [f(lo),f(hi)] 传播（f=max/mean/p90 均单调）。
直接 QoI conformal 两个基准：`direct@alpha`（同 alpha）与 `direct@AQ=0.10`（正文 90% 基准）。gap_pp = 100×(direct@0.10 − propagated)。交点 alpha* 在 (ln(1−α), ln p) 上线性插值，沿 α 由松到紧找首个 p≤0.90<p_next；无交点记 **not identifiable**。

## 1. alpha=0.05 处五 seed 均值（场层边际覆盖 / QoI 传播覆盖 / gap）

| case | func | field(pooled) | field(adapt_mad) | prop(pooled) | prop(adapt_mad) | prop(adapt_rms) | direct@0.05 | direct@0.10 | gap pooled | gap adapt_mad |
|---|---|---|---|---|---|---|---|---|---|---|
| mnist_psi | max | 0.9506 ± 0.0004 | 0.9475 ± 0.0011 | 0.5794 ± 0.0346 | 0.9875 ± 0.0079 | 0.9320 ± 0.0055 | 0.9539 | 0.9033 | 32.4 ± 3.4 pp | -8.4 ± 0.9 pp |
| mnist_psi | mean | 0.9506 ± 0.0004 | 0.9475 ± 0.0011 | 0.9998 ± 0.0002 | 0.9990 ± 0.0012 | 0.9951 ± 0.0028 | 0.9527 | 0.9029 | -9.7 ± 0.2 pp | -9.6 ± 0.3 pp |
| mnist_psi | p90 | 0.9506 ± 0.0004 | 0.9475 ± 0.0011 | 0.8559 ± 0.0246 | 0.9889 ± 0.0072 | 0.9260 ± 0.0078 | 0.9537 | 0.9035 | 4.8 ± 2.4 pp | -8.5 ± 0.8 pp |
| confined | max | 0.9501 ± 0.0010 | 0.9493 ± 0.0018 | 0.5871 ± 0.0269 | 0.9882 ± 0.0071 | 0.9374 ± 0.0094 | 0.9522 | 0.9002 | 31.3 ± 2.6 pp | -8.8 ± 0.5 pp |
| confined | mean | 0.9501 ± 0.0010 | 0.9493 ± 0.0018 | 0.9998 ± 0.0001 | 0.9994 ± 0.0006 | 0.9974 ± 0.0023 | 0.9511 | 0.9001 | -10.0 ± 0.3 pp | -9.9 ± 0.3 pp |
| confined | p90 | 0.9501 ± 0.0010 | 0.9493 ± 0.0018 | 0.8756 ± 0.0168 | 0.9908 ± 0.0050 | 0.9309 ± 0.0099 | 0.9520 | 0.9018 | 2.6 ± 1.7 pp | -8.9 ± 0.4 pp |
| equibiaxial | max | 0.9516 ± 0.0006 | 0.9526 ± 0.0027 | 0.5295 ± 0.0548 | 0.9885 ± 0.0113 | 0.9376 ± 0.0099 | 0.9550 | 0.9057 | 37.6 ± 5.4 pp | -8.3 ± 1.2 pp |
| equibiaxial | mean | 0.9516 ± 0.0006 | 0.9526 ± 0.0027 | 0.9999 ± 0.0002 | 0.9994 ± 0.0008 | 0.9984 ± 0.0012 | 0.9531 | 0.9051 | -9.5 ± 0.1 pp | -9.4 ± 0.1 pp |
| equibiaxial | p90 | 0.9516 ± 0.0006 | 0.9526 ± 0.0027 | 0.8980 ± 0.0324 | 0.9913 ± 0.0088 | 0.9285 ± 0.0132 | 0.9544 | 0.9063 | 0.8 ± 3.3 pp | -8.5 ± 0.9 pp |
| shear | max | 0.9517 ± 0.0007 | 0.9503 ± 0.0010 | 0.5819 ± 0.0288 | 0.9960 ± 0.0029 | 0.9391 ± 0.0091 | 0.9553 | 0.9073 | 32.5 ± 2.8 pp | -8.9 ± 0.4 pp |
| shear | mean | 0.9517 ± 0.0007 | 0.9503 ± 0.0010 | 1.0000 ± 0.0000 | 0.9998 ± 0.0002 | 0.9988 ± 0.0014 | 0.9539 | 0.9080 | -9.2 ± 0.2 pp | -9.2 ± 0.2 pp |
| shear | p90 | 0.9517 ± 0.0007 | 0.9503 ± 0.0010 | 0.8944 ± 0.0192 | 0.9971 ± 0.0021 | 0.9309 ± 0.0117 | 0.9550 | 0.9076 | 1.3 ± 1.9 pp | -8.9 ± 0.2 pp |
| darcy | max | 0.9507 ± 0.0006 | 0.9510 ± 0.0006 | 0.8999 ± 0.0038 | 0.9115 ± 0.0016 | 0.9495 ± 0.0019 | 0.9528 | 0.8969 | -0.3 ± 0.3 pp | -1.5 ± 0.4 pp |
| darcy | mean | 0.9507 ± 0.0006 | 0.9510 ± 0.0006 | 0.9543 ± 0.0014 | 0.9505 ± 0.0022 | 0.9562 ± 0.0008 | 0.9518 | 0.8988 | -5.5 ± 0.2 pp | -5.2 ± 0.3 pp |
| darcy | p90 | 0.9507 ± 0.0006 | 0.9510 ± 0.0006 | 0.9080 ± 0.0012 | 0.9208 ± 0.0013 | 0.9494 ± 0.0012 | 0.9521 | 0.8962 | -1.2 ± 0.2 pp | -2.5 ± 0.2 pp |

## 2. 交点 alpha*（传播覆盖升到 0.90 所需 alpha；五 seed 均值 ± sd）

| case | func | pooled_const | adaptive_mad | adaptive_rms | n identifiable (of 5, mad) |
|---|---|---|---|---|---|
| mnist_psi | max | 0.00980 ± 0.00085 | not identifiable | 0.07300 ± 0.00465 | 0 |
| mnist_psi | mean | not identifiable | not identifiable | not identifiable | 0 |
| mnist_psi | p90 | 0.03693 ± 0.00699 | not identifiable | 0.06889 ± 0.00619 | 0 |
| confined | max | 0.01036 ± 0.00073 | not identifiable | 0.07140 ± 0.00633 | 0 |
| confined | mean | not identifiable | not identifiable | not identifiable | 0 |
| confined | p90 | 0.04162 ± 0.00552 | not identifiable | 0.07108 ± 0.00856 | 0 |
| equibiaxial | max | 0.00934 ± 0.00081 | not identifiable | 0.07336 ± 0.00207 | 0 |
| equibiaxial | mean | not identifiable | not identifiable | not identifiable | 0 |
| equibiaxial | p90 | 0.04914 ± 0.01043 | not identifiable | 0.06791 ± 0.00606 | 0 |
| shear | max | 0.01071 ± 0.00043 | not identifiable | 0.07266 ± 0.00146 | 0 |
| shear | mean | not identifiable | not identifiable | not identifiable | 0 |
| shear | p90 | 0.04742 ± 0.00639 | not identifiable | 0.07166 ± 0.00712 | 0 |
| darcy | max | 0.05010 ± 0.00227 | 0.06008 ± 0.00355 | not identifiable | 5 |
| darcy | mean | not identifiable | not identifiable | not identifiable | 0 |
| darcy | p90 | 0.05556 ± 0.00054 | 0.06524 ± 0.00118 | not identifiable | 5 |

`direct@0.10` 的交点（oracle 参考）: alpha≈0.10，因直接 conformal 在 AQ=0.10 处本就约 90%。

## 3. 是否在 alpha=0.05 恢复 90%（propagated ≥ 0.90 的 seed 数 / 5）

| case | func | pooled_const | adaptive_mad | adaptive_rms |
|---|---|---|---|---|
| mnist_psi | max | 0/5 | 5/5 | 5/5 |
| mnist_psi | mean | 5/5 | 5/5 | 5/5 |
| mnist_psi | p90 | 0/5 | 5/5 | 5/5 |
| confined | max | 0/5 | 5/5 | 5/5 |
| confined | mean | 5/5 | 5/5 | 5/5 |
| confined | p90 | 1/5 | 5/5 | 5/5 |
| equibiaxial | max | 0/5 | 5/5 | 5/5 |
| equibiaxial | mean | 5/5 | 5/5 | 5/5 |
| equibiaxial | p90 | 3/5 | 5/5 | 5/5 |
| shear | max | 0/5 | 5/5 | 5/5 |
| shear | mean | 5/5 | 5/5 | 5/5 |
| shear | p90 | 1/5 | 5/5 | 5/5 |
| darcy | max | 2/5 | 5/5 | 5/5 |
| darcy | mean | 5/5 | 5/5 | 5/5 |
| darcy | p90 | 5/5 | 5/5 | 5/5 |

## 4. 场层边际覆盖有效性（五 seed 均值，alpha=0.05 / 1e-4）

| case | pooled@0.05 | adapt_mad@0.05 | pooled@1e-4 | adapt_mad@1e-4 |
|---|---|---|---|---|
| mnist_psi | 0.9506 ± 0.0004 | 0.9475 ± 0.0010 | 0.9999 ± 0.0000 | 0.9999 ± 0.0001 |
| confined | 0.9501 ± 0.0009 | 0.9493 ± 0.0016 | 0.9999 ± 0.0000 | 0.9999 ± 0.0001 |
| equibiaxial | 0.9516 ± 0.0005 | 0.9526 ± 0.0025 | 0.9999 ± 0.0000 | 0.9999 ± 0.0001 |
| shear | 0.9517 ± 0.0007 | 0.9503 ± 0.0010 | 0.9999 ± 0.0000 | 0.9999 ± 0.0001 |
| darcy | 0.9507 ± 0.0005 | 0.9510 ± 0.0005 | 0.9997 ± 0.0001 | 0.9997 ± 0.0001 |

## 5. 跨架构交叉验证（U-Net ψ，max QoI，五 seed 均值）

把同一 site-wise 分数套到 `results/case_unet/unet_psi_seed{0..4}.npz`（结构与主算例相同，只读），证明区间构造效应跨架构成立。交点口径与 §2 相同（逐 seed 求交再均值）。

| method | prop@0.05 | gap@0.05 (pp) | alpha* |
|---|---|---|---|
| pooled_const | 0.6186 ± 0.0611 | 28.16 ± 5.66 | 0.0105 ± 0.0022 |
| adaptive_mad | 0.9385 ± 0.0462 | -3.83 ± 4.21 | 0.0458 ± 0.0013 |
| adaptive_rms | 0.9595 ± 0.0123 | -5.93 ± 1.64 | not identifiable |

pooled_const 的 0.6186 / +28.16pp / α*=0.0105 与 E-M2 独立结果一致；换 site-wise 分数后 gap 同样翻转为负。最优尺度估计器随架构翻转：**MLP 上 RMS 最佳（α*=0.0727）、MAD 过度保守；U-Net 上 MAD 最佳（α*=0.0458）、RMS 过度保守（α*=not identifiable）**。机制上对应残差尾部/空间相关结构随模型精度改变，sigma_j 估计器需与之匹配。

## 6. 结论

- 原 pooled 常宽基线在力学四 case 的 max QoI 上确实严重欠覆盖：alpha=0.05 时传播覆盖仅 0.5695（五 seed×四 case 均值），远低于直接 conformal 的约 0.90；这与正文 gap 31–38 pp 一致。
- site-wise 标准化改变了这一结论，但**尺度估计器的选择很关键**：RMS 尺度在 alpha=0.05 给出 max 传播覆盖 0.9365，交点 alpha* 由 pooled 的 0.0101 移到 0.0727（更接近名义 alpha）；而稳健 MAD 尺度在同一网格上过度扩张 max 区间，最松的 alpha=0.08 处覆盖仍达 0.9831，故 §2 中其交点多记为 not identifiable —— 这是**全程高于 0.90**（过度保守），不是数据缺失。
- mean 型 QoI 是线性泛函，区间算术传播给出 mean(mu)±mean(宽度)，三种构造在 alpha=0.05 的传播覆盖均约 0.9899（普遍过度保守），交点基本 not identifiable。site-wise 加权对线性泛函帮助有限，此处应以直接 QoI conformal 为准。
- 场层边际覆盖在 pooled 与自适应两种构造下都约为 1−alpha（§4），说明 site-wise 标准化保持了 split-conformal 的边际有效性；差别只来自逐 site 宽度形状，而非校准水平。
- 因此：不能再说「只测了 naive pooled 常宽规则」——本组实验同时给出 MAD/RMS 两种自适应分数及其失败/成功模式。尺度估计器没有全局最优：主算例（MLP）宜用 RMS，U-Net（§5）宜用 MAD；若不做逐案诊断，至少应把 MAD/RMS 两条曲线都报告，而不是只报 pooled 常宽一种。
- 限制：QoI 覆盖基于 2000–10000 个测试样本，90% 处二项半宽约 0.4–1.4 pp；交点沿用 `seed_summary.py` 的 (ln(1−α), ln p) 线性插值，改用 log-alpha PCHIP 会有小差异；sigma_j 仅用 cal 残差估计，未做 site 间平滑，稀疏 site 上可能有噪声。

产物：`code/case_adaptive_scores.py`（纯 numpy）；`results/adaptive/adaptive_scores.csv`（逐 seed/alpha/case/method/functional）；本文件。
