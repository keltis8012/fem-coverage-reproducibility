# FACTS.md — 全体子智能体唯一事实源

> 版本戳：v20261126-1657｜95 行｜md5 42dd23c5｜引用本文件时请连同版本戳一起引用，避免按旧快照写作。

> 任何进入稿件的数字，只能取自本文件。与 `paper_draft.md` 冲突时，以本文件为准。
> 数据来源：`04_prototype/results/w6_seeds.csv`（5 种子 × 7 α × 4 组）、`w6_final.csv`（seed 0 参考实现）、`w6_smoke.csv`（seed 0 主表）。

## 1. 核心结果（5 种子均值 ± 标准差）

| 组 | 传播覆盖 @α=0.05 | 直接 CP @α=0.05 | gap (pp) | 宽度比 @0.05 | 宽度比 @1e-4 |
|---|---|---|---|---|---|
| psi \| max（13 加载步） | **0.553 ± 0.021** | 0.902 ± 0.003 | **+34.9 ± 2.0** | **0.60 ± 0.02** | 2.01 ± 0.12 |
| dispY \| max（784 站点） | **0.987 ± 0.003** | 0.900 ± 0.003 | −8.7 ± 0.4 | 1.77 ± 0.11 | 7.73 ± 0.57 |
| psi \| integral | 0.9999 ± 0.0001 | 0.901 ± 0.003 | −9.9 ± 0.3 | 4.40 ± 0.29 | 14.73 ± 0.67 |
| dispY \| integral | 0.9976 ± 0.0003 | 0.903 ± 0.003 | −9.4 ± 0.2 | 3.01 ± 0.06 | 13.14 ± 0.65 |

- 交点 α\* = **9.30e-3 ± 0.54e-3**（ψ|max，对数插值；线性插值差 <0.2%）
- κ = ln(0.9)/ln(1−α\*) = **11.3 ± 0.7**（5/5 种子 >10）
- 所需场层水平 = **99.07%**（α 收紧 5.38×）
- 场层边际覆盖 @α=0.05 = **0.9502 ± 0.0008**
- m_eff（ψ|max，seed 0）= 10.4–11.4，极差比 1.09
- dispY 在整条 α 网格（0.08→1e-4）5/5 种子恒 **≥0.966**（最低：seed 1, α=0.08），始终高于 0.90 目标，**无交点**
- 两定义对照（dispY，**五种子**）：QoI 覆盖在 α=0.08 已 **0.972（0.966–0.978）**；同时覆盖需 **α=5.4e-4（插值，4.7e-4–6.3e-4）**；比值 148×

## 2. 统计

- n_test = 10,000/格；90% 覆盖的 95% 二项区间 = **±0.6 pp**
- 90% vs 92% 需 3,213/组（可分辨）；90% vs 91% 需 **13,495/组**（不可 claim）
- 场层 **7 档**：α = 0.08 / **0.06** / 0.05 / 0.01 / 1e-3 / 5e-4 / 1e-4；nominal 0.92/0.94/0.95/0.99/0.999/0.9995/0.9999；实测 ψ 0.9202/0.9405/0.9503/0.9903/0.9991/0.9996/0.9999；dispY 0.9223/0.9421/0.9519/0.9908/0.9992/0.9996/0.9999
- MLP：**10 epochs / fit 40k / batch 128**；两个场（disp + psi）合计 **约 80 s/种子**（实测 78–82 s），峰值显存 **0.033 GB**
- **禁止**再写 "100 epochs" 或 "(50k samples)"，与 40k/20k/10k 切分冲突

## 3. 禁用值（出现即视为未清理）

0.5741 ｜ 2.05 ｜ 2.19 ｜ 0.047 ｜ 21.28 ｜ 83× ｜ 11.10 ｜ 5.99e-4 ｜ 9.01e-3 ｜ 12,800 ｜ "validated" ｜ "for the first time" ｜ "novel"
（这些是被推翻或未核验的值与词；唯一例外是"勘误/事故链"类内部文档，不得进入稿件。）

## 4. 写作硬规则

1. **句内符号**：不用破折号（—、–），不用冒号引出解释；分号仅在并列项必须时使用。标题不带冒号。
2. **禁止元话语**：不写 "It is worth noting that"、"Importantly"、"Interestingly"、"We would like to emphasize"、"This is the sharpest statement"。
3. **禁止自我评价**：不写 "we provide a novel/strong/comprehensive…"、"to the best of our knowledge"（除非确实检索过并注明范围）。
4. **不递刀**：不主动写"我们只用一个数据集/一个架构/一个种子"式的自我否定清单；局限写在特定段落，用 "A notable limitation is…; this choice, however, allowed…" 句式（118159 §5）。
5. **数字必带条件**：任何覆盖率必须同行给出 n、α、种子口径；任何倍数必须给出比较对象。
6. **时态**：方法与结果用过去时或现在时保持一致（结果用现在时陈述表内事实，动作用过去时）。
7. **语态**：方法与结果以主动为主（We calibrate / We report），被动仅用于对象不明时。

## 5. 目标期刊

- 首选 CMAME（Elsevier，numbered refs，Option C 数据政策强制）
- 备选 EwC（Springer，basic style）
- 规格与红线：`05_manuscript/journal_spec.md`
- 标杆拆解：`05_manuscript/benchmark_analysis.md`（4 篇 CMAME，句法动作库 §2）
- 结构统计：`05_manuscript/benchmark_paper_stats.csv`（35 页/17 图/5 表/134 refs 为 118526）

## 6. 文件约定

- 基准稿：`05_manuscript/paper_draft.md`
- 各子智能体产出写入 `05_manuscript/parts/` 或 `05_manuscript/audit/`，**不得直接改 `paper_draft.md`**（由 team-lead 合并）
- 图表输出：`05_manuscript/figures/`

## 7. 核验补充口径（verifier，2026-11-26）

| 项 | 正文必须怎么写 |
|---|---|
| dispY 覆盖下界 | **0.966**（最低 0.9659, seed 1, α=0.08）；α≤0.05 时下界 0.9839 |
| 场层偏差 | 全种子最大 **0.278 pp**（seed 0 为 0.23 pp） |
| α=0.08 处 QoI 覆盖 | seed 0 = 0.978；**5 种子均值 0.9718（0.9659–0.9784）**，必须标"mean over seeds" |
| ψ 交点区间 | 4/5 种子在 1e-2 与 1e-3 之间；**seed 3 在 0.05–0.01**，正文写 "for four of five seeds the crossing lies between 1e-2 and 1e-3" |
| 表 2 第 3 行传播值 | **0.9999**（不是 1.0000）；第 4 行 direct 写 **0.9032**（不是 0.903），否则 −9.4 减不出来 |
| 差距倍数 | 用单比例 CI 0.6 pp 为 14.9×，用两比例差 CI 0.63 pp 为 13.9× → 正文写 **≥13×** |
| 切分与种子口径 | §4.2 七档表与 §4.6 的 0.978/6e-4 都是 **seed 0**，必须标注，不得与"means over seeds"混述 |

## 8. 设计混杂（必须如实处理，不得写成"网络不变"）

`psi` 与 `dispY` 是**两个分别训练的模型**（`w6_smoke.py:151-178`，每个 dataset 各训一个 MLP）。因此：

- ❌ 不得写 "the two rows share the field, the network and the calibration"；
- ❌ 不得写 "neither the field resolution nor the network explains this, because neither changes between rows"（网络确实变了）；
- ✅ 可写："the rows share the split protocol, the calibration rule and the nominal level"；
- ✅ **唯一干净的识别来自同一模型内换泛函**：
  - psi 模型：max 0.553 → mean 0.9999（**符号翻转，模型不变**）；
  - dispY 模型：max 0.987 → mean 0.998（同向，均值型只是更宽）。
- ✅ 结论句改为："the sign depends on the functional and on how the error is correlated along the axis over which it is taken; the axis itself cannot be separated from the target in this design, and we do not claim to."
- 这一条也要写进 Limitations（§5），一句话即可。

## 9. 术语与句法口径（benchmark-critic）

1. **正文一律用 "mean"，不用 "integral"**：`integral` 是代码里的 `functional_type` 值，不是论文术语。表格列名可保留 `type` 值，正文与小节标题写 "mean over steps / mean over sites"。
2. **6e-4 不是网格点**：它是同时覆盖曲线与 0.90 的**插值交点**（seed 0），正文必须写 "interpolated"，不得让读者以为网格里有这一档。
3. **对比连接词是内容需要，不是装饰**：本文的核心是"符号相反"，句法上必须有 `whereas / while / in contrast / instead`。目标：句首连接词占比 8–11%（当前 4.9%，标杆 7.6–12.8%），`while` ≥1.2 次/千词（当前 0.7）。
   - 允许：`whereas`、`while`、`in contrast`、`instead`、`by contrast`
   - 仍禁止：连续的 `Moreover / Furthermore / Additionally` 链（de-ai 规则不变）
4. 引用密度目标：引言与方法合计 ≥3 次/千词（标杆 3.45–14.58）。§2/§3 每引入一个标准构件（split conformal、区间算术、MLP 训练、数据集）都要给 `{cite:key}`。

### 排版符号纪律（2026-11-26 冻结，勿再改动）
- 正文与图内一律使用 **ASCII `psi`**，与 `figures/` 已出的五张图一致（图内 y 轴与图例均为 `psi`）；`ψ` 不经确认不得出现在正文或图注。
- 统计参数用 **α / α_Q / κ**（希腊），数据变量名 `psi` / `dispY` 用罗马字母。
- 转 LaTeX 时映射：α → `\alpha`、κ → `\kappa`（含 `α_Q`、`α*` 特例）；`psi` 若排版需要可写 `\mathrm{psi}`，但须与图内保持一致。

### 第二算例与 κ 留出预测（2026-11-27）
- **Darcy 空间轴**：场层 0.9507 ± 0.0006；α=0.05 时最大值传播 0.8999、直接 0.8969、gap −0.30 pp；α=0.08 为 +4.30，α=0.01 为 −6.86；交点 0.050（max）、0.055（p90）；均值无交点。
- **三边界工况序列轴**（α=0.05）：confined 0.5871（gap 31.31）、equibiaxial 0.5295（37.62）、shear 0.5819（32.54）；均值 0.9998–1.0000。
- **κ 留出预测**：用校准集估 κ 再预言测试集交点，30/30 落在 ±16%，中位比值 1.013；κ 跨度 1.73–14.49（八倍）。
- **负结果**：残差相关代理 m/(1+(m−1)ρ) 给 1.4–2.2，实测 10–14，交点高估 5–8 倍；κ 必须实测。
- **表号**：Table 4 = 两个外部算例；Table 5 = §5 报告清单（原 Table 4）。
- **复现差异**：同协议重训主算例得 0.579 ± 0.036，母稿 0.5532 ± 0.0213，差约 1.2 个种子 s.d.（随机流不同），附录须说明。
