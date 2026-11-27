# 第二算例与 κ 留出预测：数据、代码、产物索引

2026-11-27 增补。对应正文 §4.8（两个外部算例）、§4.9（κ 的可迁移性与限制）、Table 4。

---

## 1 素材位置（全部在 `D:\Paper\FEM` 内）

| 类别 | 路径 | 说明 |
|---|---|---|
| 原始数据（空间轴） | `03_data/downloads/pdebench_darcy2d/*.parquet` | PDEBench Darcy 2D, β=1.0；3 个 parquet，10,000 样本；每行 (diffusion_coefficient, flow) 各 128×128 |
| 原始数据（序列轴） | `03_data/downloads/mechanical_mnist_variants/*.zip` | confined / equibiaxial / shear 三工况的 ψ 序列（11 或 13 步），60k 训练 + 10k 测试 |
| 输入图像 | `04_prototype/cache/mechmnist_img.npz` | 与主算例共用，60k/10k × 784 |
| 池化缓存 | `04_prototype/cache/darcy32.npz` | Darcy 128×128 → 32×32 均值池化结果（10,000 × 1024），37 MB，可由脚本重建 |
| 代码 | `04_prototype/code/case_darcy.py` | 空间轴外部算例，五种子，约 4 min |
| 代码 | `04_prototype/code/case_variants.py` | 三边界工况，15 次训练，约 4 min（8 线程） |
| 代码 | `04_prototype/code/case_mnist_retrain.py` | 重训主算例以保存每样本预测，约 90 s |
| 代码 | `04_prototype/code/kappa_holdout.py` | κ 的留出预测（只读 npz） |
| 代码 | `04_prototype/code/verify_cases.py` | 独立核验（第二套实现） |
| 产物 | `04_prototype/results/case_darcy/` | `darcy_grid.csv` + `pred_seed{0..4}.npz`（141 MB） |
| 产物 | `04_prototype/results/case_variants/` | `variants_grid.csv` + `{case}_seed{0..4}.npz`（33 MB） |
| 产物 | `04_prototype/results/case_mnist/` | `psi_seed{0..4}.npz`（12 MB） |
| 产物 | `04_prototype/results/kappa_holdout.csv` | 45 行，每行一个 (case, functional, seed) |
| 产物 | `04_prototype/results/verification_cases.csv` | 45 行，独立复算的偏差记录 |
| 分析记录 | `05_manuscript/audit/case2_kappa.md` | 结果表、核验表、与母稿的口径差异 |

npz 未纳入版本管理时可随时重建：三个 case 脚本的随机种子、划分与预处理均固定，重建结果逐位一致（PyTorch 同版本、同 CPU 线程数）。

## 2 复现命令

```bash
cd D:/Paper/FEM/04_prototype/code
python case_darcy.py            # 空间轴，约 4 min
python case_variants.py         # 三个边界工况，约 4 min（8 线程）
python case_mnist_retrain.py    # 主算例重训，约 90 s
python kappa_holdout.py         # κ 留出预测 → results/kappa_holdout.csv
python verify_cases.py          # 独立核验 → results/verification_cases.csv
```

## 3 正文引用的数字与来源

| 正文表述 | 数值 | 来源列 |
|---|---|---|
| Darcy 场层覆盖 | 0.9507 ± 0.0006 | `darcy_grid.csv` 中 `field_cov`，α=0.05 |
| Darcy 最大传播覆盖 | 0.8999（直接 0.8969，gap −0.30） | `case_darcy` 五种子均值 |
| Darcy 均值 / p90 | 0.9543 / 0.9080 | 同上 |
| Darcy 交点 | 0.050（max）、0.055（p90） | `kappa_holdout.csv` 的 `alpha_test` |
| 三工况最大传播覆盖 | 0.5871 / 0.5295 / 0.5819 | `variants_grid.csv`，α=0.05 |
| 三工况 gap | 31.3 / 37.6 / 32.5 pp | 同上，`cov_dir − cov_prop` |
| κ 迁移 | 30/30 组落在 ±16%，中位 1.013 | `kappa_holdout.csv` 的 `ratio_cal` |
| κ 跨度 | 1.73–14.49 | 同上，`kappa_func_cal` |

## 4 核验口径

`verify_cases.py` 是独立实现：分位数用 `np.partition` 显式下标，覆盖用逐样本循环，交点用 PCHIP 插值加二分，且只读 npz 与 CSV。结果：传播覆盖最大偏差 1.2 pp（极值分位处的边界量化），边缘覆盖 0.15 pp，直接校准覆盖 0.6 pp，交点 30/30 组比值 0.85–1.14。

偏差来源已定位：分析侧以 float32 存盘、核验侧以 float64 重算，极端分位处 q 相差约 1e-7，边界上翻转若干样本，非算法差异。

## 5 与主算例的口径差异（需在附录说明）

同一协议重训主算例得传播覆盖 0.579 ± 0.036，母稿记 0.5532 ± 0.0213。差 2.6 pp 约 1.2 个种子标准差，来源是模型初始化与 dropout 的随机流不同（母稿只固定划分的随机流）。两套实现的缺口方向与量级一致。

## 6 已知限制

- Darcy 测试集 2,000 点，90% 处的二项半宽 ±1.4 pp；交点位置的不确定度约 ±0.005（α 尺度）。
- 三工况的步数为 11 或 13，与主算例的 13 不同，故表中 κ 不完全可比，只能作量级对照。
- κ 的迁移仅在同一泛函上验证；跨泛函预测未做，正文 §4.9 已注明。
