# 独立核验报告

- 数据源：`w6_smoke.csv`（28 行）
- 交叉源：`w6_final.csv`、`w6_crossing.json`、`smoke_result.json`
- 方法差异：本文用**线性插值 + 二分**求交点，与 `w6_finalize.py` 的对数插值独立
- 结果：**37/38 通过**

| 结果 | 检查项 | 详情 |
|---|---|---|
| ✅ | row count | src=28 (expect 28 = 7 alpha x 4 groups) |
| ✅ | alpha grid | [0.0001, 0.0005, 0.001, 0.01, 0.05, 0.06, 0.08] |
| ✅ | groups | [('mechmnist_dispY', 'integral'), ('mechmnist_dispY', 'max'), ('mechmnist_psi', 'integral'), ('mechmnist_psi', 'max')] |
| ✅ | ('mechmnist_psi', 'max') p@0.05 | 0.5808 vs claim 0.5808 |
| ✅ | ('mechmnist_psi', 'max') direct | 0.9018 vs claim 0.9018 |
| ✅ | ('mechmnist_psi', 'max') gap | +32.10 vs claim +32.10 |
| ✅ | ('mechmnist_psi', 'max') gap==100(direct-prop) | +32.10 vs +32.10 |
| ✅ | ('mechmnist_psi', 'max') width_ratio | 0.591 vs claim 0.591 |
| ✅ | ('mechmnist_psi', 'max') a* (linear) | 0.00959311 vs claim 0.009575 |
| ✅ | ('mechmnist_psi', 'max') a* (bisect) | 0.00959311 vs claim 0.009575 |
| ✅ | ('mechmnist_psi', 'max') a* method agreement | 0.00959311 vs 0.00959311 |
| ✅ | ('mechmnist_psi', 'max') kappa | 10.930 vs claim 10.95 |
| ✅ | ('mechmnist_dispY', 'max') p@0.05 | 0.9914 vs claim 0.9914 |
| ✅ | ('mechmnist_dispY', 'max') direct | 0.9017 vs claim 0.9017 |
| ✅ | ('mechmnist_dispY', 'max') gap | -8.97 vs claim -8.97 |
| ✅ | ('mechmnist_dispY', 'max') gap==100(direct-prop) | -8.97 vs -8.97 |
| ✅ | ('mechmnist_dispY', 'max') width_ratio | 1.755 vs claim 1.755 |
| ✅ | ('mechmnist_dispY', 'max') no crossing | linear=None bisect=None |
| ✅ | ('mechmnist_psi', 'integral') p@0.05 | 1.0 vs claim 1.0 |
| ✅ | ('mechmnist_psi', 'integral') direct | 0.8979 vs claim 0.8979 |
| ✅ | ('mechmnist_psi', 'integral') gap | -10.21 vs claim -10.21 |
| ✅ | ('mechmnist_psi', 'integral') gap==100(direct-prop) | -10.21 vs -10.21 |
| ✅ | ('mechmnist_psi', 'integral') width_ratio | 4.229 vs claim 4.229 |
| ✅ | ('mechmnist_psi', 'integral') no crossing | linear=None bisect=None |
| ✅ | ('mechmnist_dispY', 'integral') p@0.05 | 0.9976 vs claim 0.9976 |
| ✅ | ('mechmnist_dispY', 'integral') direct | 0.9061 vs claim 0.9061 |
| ✅ | ('mechmnist_dispY', 'integral') gap | -9.15 vs claim -9.15 |
| ✅ | ('mechmnist_dispY', 'integral') gap==100(direct-prop) | -9.15 vs -9.15 |
| ✅ | ('mechmnist_dispY', 'integral') width_ratio | 2.953 vs claim 2.953 |
| ✅ | ('mechmnist_dispY', 'integral') no crossing | linear=None bisect=None |
| ❌ | psi m_eff range | 10.38-11.36 |
| ✅ | psi m_eff ratio | 1.094 |
| ✅ | psi m_eff(0.05) | 10.59 |
| ✅ | CI half-width (for note) | 0.59 pp at 95%; 0.300 pp is 1SE |
| ✅ | n for 90 vs 92 | 3213 per group |
| ✅ | n for 90 vs 91 | 13495 per group (cannot claim) |
| ✅ | smoke alpha=0.10 marginal | 0.9019 (nominal 0.90) |
| ✅ | crossing file present | 4 groups |

## 供正文引用的核验结论

- psi α* 三种方法（对数插值 / 线性插值 / 二分）差异 < 0.5%，取值 9.5–9.6e-3
- κ = ln(1−α_Q)/ln(1−α*) ≈ 10.9–11.0
- 统计功效：90% vs 92% 需约 3213/组（可做）；90% vs 91% 需约 13495/组（不可做）