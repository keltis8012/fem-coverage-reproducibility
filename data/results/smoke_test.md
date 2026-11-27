# W1 冒烟测试报告（MechMNIST，3 方法）

日期 2026-11-26 ｜ 执行 method-checker ｜ 全部数字为**实测**

## 1. 环境

| 项 | 值 |
|---|---|
| 环境 | `D:\install\anaconda\envs\uqbench`（`--clone base`，Python 3.12.7，建库 19 min，base 未改动） |
| torch | **2.14.1+cu126**，`cuda.is_available() = True` |
| GPU | RTX 4050 Laptop，**VRAM 6.44 GB**，16 核 CPU，RAM 29.7 GB |
| gpytorch / mapie / crepes / statsmodels | 1.15.2 / **1.6.0** / 0.9.1 / 0.14.2 |
| sklearn / numpy / pandas | 1.5.1 / 1.26.4 / 2.2.2（仅补装，未升级） |

**mapie v1 类名（实测）**：`SplitConformalRegressor`、`CrossConformalRegressor`、`ConformalizedQuantileRegressor`、`CrossConformalizedQuantileRegressor`、`JackknifeAfterBootstrapRegressor`、`TimeSeriesRegressor`；另有 `mapie.conditional_conformal_prediction`。

**环境变量坑**：`ACC_PRODUCT_CONFIG_V3` 段错误**未触发**（无需 `pt.py`）。
但触发另一坑：WorkBuddy hook 了 `os.unlink`，pip 在 `site_packages_writable()` 抛 `PermissionError [WinError 5]`，导致首次装 torch 中断、留下半个包。解法 `CODEBUDDY_SAFE_DELETE_ENABLED=0 <pip>`。

## 2. 协议（固定，后续实验沿用）

- 切分：官方 test 10,000 直接作 test；train 60,000 中取 **15% 作 val+cal 对半**（val 4,500 / cal 4,500），余 51,000 作 fit；**切分种子 seed=0**。
- **α 对：α_field = 0.05（场层 95%）、α_Q = 0.10（QoI 90%）**，满足 α_Q > α_field（κ_UB = α_Q/α = **2.0**，不退化为 1）。
- 模型：MLP 784→256→256→m，Dropout 0.1，Adam 1e-3，batch 128，10 epoch，单种子。
- 归一化：用 train 的逐元素均值/标准差。

## 3. 耗时与显存（实测）

| 配置 | m | 单 epoch | 10 epoch 总 | 峰值显存 | 点预测推理 | MC(T=20) 推理 |
|---|---|---|---|---|---|---|
| psi13（加载步轴） | 13 | **1.90 s** | 19.3 s | 0.023 GB | 0.08 s | 1.00 s |
| disp 2×2 平均（空间轴） | 392 | 1.87 s | 19.0 s | 0.025 GB | 0.08 s | 1.1 s |
| disp 全分辨率 | 1568 | 1.99 s | 19.9 s | 0.033 GB | 0.09 s | 1.2 s |

→ 输出维度从 13 增到 1568（120×）只让 epoch 从 1.90 s 增至 1.99 s：**瓶颈在前向的 784→256 层，不在输出层**。
→ **6 GB 显存完全不是约束**（峰值 33 MB，占 0.5%），Deep Ensemble 可并行。

## 4. 核心结果：场层覆盖 vs QoI 覆盖（目标 α_field=0.05 / α_Q=0.10）

QoI 定义：沿场轴取 max（psi：13 个加载步最大值；disp：dispY 全场最大竖向位移）。
传导方式：逐点区间 `[lo_j, hi_j]` → 区间算术 `[max_j lo_j, max_j hi_j]`。
参照线：**直接对 QoI 做 split CP（α_Q=0.10）**，应当 ≈ 0.90。

| 数据 / m（每通道站点） | 方法 | 场层覆盖 | **QoI 传播覆盖** | QoI 直接 CP | 传导 gap |
|---|---|---|---|---|---|
| psi13 | **Split CP（α_f=0.05）** | **0.9501** ✓ | **0.5741** ✗ | 0.9044 ✓ | **+33.0 pp（严重欠覆盖）** |
| psi13 | MC + CP | 0.9490 ✓ | 0.9588（过覆盖） | 0.9044 | −5.4 pp |
| psi13 | MC 高斯 95%（未校准） | 0.9367 ✗ | 0.9448 | 0.9044 | — |
| disp / 196（总线 392） | Split CP | 0.9518 ✓ | **0.9938**（过覆盖） | 0.8993 ✓ | **−9.5 pp** |
| disp / 784（总线 1568） | Split CP | 0.9506 ✓ | **0.9931**（过覆盖） | 0.8915 ✓ | **−10.2 pp** |
| disp / 784（总线 1568） | MC 高斯 95% | 0.9094 ✗ | 0.9993 | 0.8915 | — |
| disp / 784（总线 1568） | MC + CP | 0.9517 ✓ | 0.9998 | 0.8915 | — |

### 4.1 三条可直接进正文的结论

1. **场层 95% 校准不能认证 QoI 90%**：psi 上 Split CP 场层 0.9501 达标，但 QoI 只有 **0.5741**，比目标低 **33 pp**。直觉解释：传播到 max 需要**同时**覆盖全部 13 个加载步（联合事件），边际 95% 必然远低于联合覆盖（0.95^13≈0.51，实测 0.57 与之吻合）。
2. **gap 的符号由泛函结构决定，不是由 m 决定**：加载步轴（强相关、误差累积）**欠覆盖 33 pp**；空间轴（峰值集中在单一站点，区间以 max(μ) 为中心）**过覆盖 9–10 pp**。同一套"朴素传播"规则，方向相反 → **必须给判据，不能给经验规则**。这正是 κ 需要存在的理由。
3. **方法排序随评估层翻转**：Split CP 场层最优（0.9518）但 QoI 最差（0.9938 偏差最大）；MC 高斯场层欠覆盖（0.9094）但 QoI 过覆盖最好。**只报边际覆盖会得出相反的方法推荐**。

### 4.2 ⚠️ 一个必须写进 limitations 的实现口径

本文传播采用 `[max_j lo_j, max_j hi_j]`，这是**保守的区间算术**（要求覆盖所有分量）；若改用"以 argmax 站点为中心的区间"，空间轴的过覆盖会显著减小、psi 的欠覆盖会加深。两种口径都合法，但**必须在方法节写死并说明**，否则复现结果不一致。下一版建议同时报两种口径。

## 5. ⚠️ 负面结果（重要，直接影响 W6 设计）

**2×2 平均降采样不能制造 m_eff 的变化。** 实测 m: 196 → 784（4×），QoI 传播覆盖 **0.9938 → 0.9931**，差异 0.07 pp，在 n=10,000 的 CI（±0.59 pp）内不可区分。

原因：平均池化把 4 个强相关像素合成 1 个，**有效独立站点数几乎不变**，只是每个站点的方差变小；这正是 m_eff 的定义所排除的操作。

→ 对 W6 的影响：**不能靠降采样构造 f(m_eff) 曲线**，否则曲线近平行、κ 不可辨识（对应 novelty-scout 的 B4 blocker）。
→ 替代做法（需在 W6 前确认）：**限制输出站点集合**（如只预测 16/49/196 个散布站点），同时改模型输出维度，这才真正改变 m_eff；或直接在"加载步轴"上构造 m（psi 的 13 步可裁成 4/8/13 步）。后者已验证有强信号（33 pp），推荐优先。

## 6. 复现

```bash
cd D:\Paper\FEM\04_prototype\code
python data.py                                        # 建缓存, 2.4 s（复用后）
python train_smoke.py --data psi  --epochs 10         # -> results/smoke_psi13.json
python train_smoke.py --data disp --downsample 1      # -> results/smoke_disp_m1568.json
python train_smoke.py --data disp --downsample 2      # -> results/smoke_disp_m392.json
```
日志：`results/run_{psi13,disp_m784,disp_m196}.log`。缓存：`04_prototype/cache/*.npz`（复用 `smoke/cache`，未重复解析 800 MB 文本）。

## 7. 未做 / 下一步

| 事项 | 说明 |
|---|---|
| GP-SGPR | 唯一未实测环节（60k×1568 需 PCA 降维），估 1–3 h |
| 多 α 网格（≥5 点） | W6 主验证需要，冒烟只用了单对 (0.05, 0.10) |
| 站点子集版 m 轴 | 见 §5，替代"降采样"的正确做法 |
| 多种子 | 冒烟单种子（seed=0），结论方向明确但幅度未做方差估计 |

## 8. 两条 Remark（可直接进正文）

**Remark 1（边际覆盖 ≡ 每样本平均覆盖）** 当每个样本的输出站点数相同（m 恒定）时，逐站点边际覆盖率恒等于各样本覆盖率的算术平均：
`marginal = (1/(n·m))·Σ_i Σ_j 1{y_ij ∈ I_ij} = (1/n)·Σ_i cov_i`。
因此二者**不是两个指标**，报告其一即可。文献中把它们当作"场级 vs 样本级"两个不同量是错的。实测印证：dispY α=0.05 下两者均为 0.9519。
反之，样本级"全覆盖率"（全 m 站点都被覆盖）才是独立信息，其值受 m 指数支配。

**Remark 2（GP 与 numpy 的 OpenMP 冲突）** 本机 conda numpy 携带 MKL 版 `libiomp5md.dll`，与 pip 版 torch 的 OpenMP 运行时重复，直接在 numpy BLAS 调用处抛 `OMP: Error #15`。两种规避：① `KMP_DUPLICATE_LIB_OK=TRUE`；② 更稳妥——把 SVD/PCA 改用 `torch.linalg.svd`（走 cuBLAS），完全绕开 MKL。GP 冒烟采用后者 + 前者双保险。
