# E-M4 审计笔记：§4.7 GP 成本基线的根因处置

## 结论（先行）

**REMOVE（移除 §4.7 全部 GP/SGPR 成本注记），不要 CONVERGE。**

理由一句话：所谓"GP 基线"是一次 6 迭代、loss 仍在下降的 GPyTorch SVGP 冒烟测试，既没有收敛、也从未被当作可用模型；把它外推成"60k 需 5–6 h、约 NN 的 250 倍"并自称为"feasible lower bound on cost rather than as a converged baseline"，是双重无依据外推 + 引用错配，且 §5 已亲口承认"nothing in the coverage comparison above depends on it"。保留它比移除更伤稿：它把一个非载荷性旁注变成审稿人最容易攻击的方法论漏洞。更关键的是，**团队此前已经做出移除决定并执行了大半**（见下"根因"），当前 `paper_v2.md` 只是合并时的陈旧残留；因此 REMOVE 是补齐一个已定决策，不是新方向。

---

## 1. 证据链：这不是"未收敛基线"，而是冒烟测试被误用为基线

| 来源 | 事实 |
|---|---|
| `04_prototype/code/gp_smoke.py:1-5` | 脚本自述"目的（仅报数）: 训练时长、峰值显存、是否可行。**不做网格、不做调参**"；`ITERS = 6`，训练子集 8,000，PCA-32，1,024 inducing，batch 512 |
| `04_prototype/results/run_gp.log:5-11` | `it1/6 ... it6/6`，loss `0.0991 → 0.0398`（**仍在下降**）；`per_iter_mean=131.83s`，`peak_gpu=3.613GB`，`train_total=791s` |
| `04_prototype/results/w6_smoke.md:85-96` | 明确写"6 迭代… loss 0.0991 → 0.0398（**未收敛**）"；"外推 **20 迭代** ≈44 min（8k 子集）；full-data 60k ≈5–6 h/次" |
| `FACTS.md:30-32,74` | NN 为 **10 epochs / 40k / batch 128 ≈ 80 s**（禁止再写 100 epochs）；GP 220–280×、正文写 250× |

因此 §4.7 的"132 s per iteration"是 **6 个未收敛 epoch 的均值**；"5–6 h"是把迭代数**假定为 20** 的外推（loss 在第 6 步仍在下降，无从得知 20 步是否收敛）；"250×"又叠加了 NN 预算从内部笔记的 100 epochs 改为 10 epochs 的 4 倍放大（内部笔记据此写的是 60–80×，见 `w6_smoke.md:95`）。三层数字没有一层是实测的收敛成本。

## 2. 引用错配

`paper_v2.md:427` 的 [36] Rasmussen & Williams (2006) 是通用 GP 教材，**不覆盖** inducing-point 变分稀疏 GP，更不覆盖 minibatch 随机变分训练。本稿实现是 GPyTorch `VariationalStrategy` + `CholeskyVariationalDistribution` + `VariationalELBO`（`gp_smoke.py:51-88`），对应文献应为：

- Titsias, M. (2009). *Variational Learning of Inducing Variables in Sparse Gaussian Processes*. AISTATS 2009, PMLR/JMLR W&CP 5:567–574.（变分稀疏 GP / inducing points 的原始出处）
- Hensman, J., Fusi, N., Lawrence, N.D. (2013). *Gaussian Processes for Big Data*. UAI 2013, pp. 282–290, arXiv:1309.6835.（minibatch 随机变分 GP，对应 batch 512 训练）

若保留 GP 成本段，[36] 必须换为此二者之一/之二；但在 REMOVE 方案下 [36] 直接消失。

## 3. 根因：移除决定已做，但合并产物陈旧 + 残留未清

- `05_manuscript/_remove_gp_baseline.py` 已存在，其第 1 步正是删除 `## 4.7 Cost of the reference implementations`，第 3 步重排引用。
- `parts/results_fixed.md`：**已无 §4.7**（全库 grep 无 "Cost of the reference" / SGPR / 132 s）。
- `parts/references.md:25,100`：**已是** `braun2025standardized → [36]`，Rasmussen 已被删除。
- `merge_checklist.md:20`：已勾选 "The non-converged GP cost note was removed from the manuscript."
- 但 `paper_v2.md:204-206` 仍完整保留 §4.7、`:427` 仍是 [36] Rasmussen、`:429` 仍是 [37] Braun → **paper_v2.md 是从未清理的旧 parts 合并出的陈旧产物**。
- 残留未清：`parts/intro_discussion.md:51` 仍保留 "The cost gap between the two baselines is large, but nothing in the coverage comparison above depends on it."；`FACTS.md:31-32,74` 仍有 GP 成本行；`Latex/README.md:10` 写 37 references 而 `:47` 写 36 numbered entries（自相矛盾）。

---

## 4. REMOVE 的逐句/逐号同步清单（供 team-lead 执行，本笔记不改稿）

1. `paper_v2.md:204-206`：删除整个 §4.7（标题 + 段落）。重跑 `merge.py` 即可自动完成，因 `parts/results_fixed.md` 已干净。
2. `paper_v2.md:292` 末句：**删除** `The cost gap between the two baselines is large, but nothing in the coverage comparison above depends on it.`；同步删除 `parts/intro_discussion.md:51` 的同句（这是唯一漏网的源残留）。
3. `paper_v2.md:427`：删除 `[36] Rasmussen & Williams...`；`paper_v2.md:255` 的 `[37]` 改为 `[36]`，`paper_v2.md:429` 的 `[37] Braun...` 改为 `[36]`。（重合并后由 `parts/references.md` 的 `braun2025standardized → 36` 映射自动完成；`parts/results_fixed.md:122,142` 的 `{cite:braun2025standardized}` 会正确解析。）
4. `FACTS.md:31-32,74`：删除三条 GP 成本行；`:25` 标题 `## 2. 统计与成本` 改回 `## 2. 统计`（`_remove_gp_baseline.py` 已尝试但当前文件仍残留）。
5. `Latex/README.md:10,47`：统一为 **36** references。
6. 无需改动：Appendix A（`:300-302`）与 availability（`:353`）中的 "reference implementation / two implementations" 指的是**两个神经网络实现**，与 GP 无关；`paper_v2.md:7,33,276` 的 "cost" 指 width cost，与 GP 无关。

移除后全文不再出现 SGPR / inducing / GP cost / 250× / Rasmussen，引用总数 37 → 36， Braun 由 [37] 变 [36]。

---

## 5. 若强制 CONVERGE：可执行方案（不推荐）

1. **改引用**：用 Titsias 2009 + Hensman et al. 2013 替换 [36]，并在方法中声明使用随机变分稀疏 GP（SVGP），而非笼统写 "SGPR [36]"。
2. **改实验协议**：扩展 `gp_smoke.py`，设置明确的收敛判据（ELBO 变化 < 1e-3 或梯度范数阈值，并设最大迭代上限），在**全 40k 拟合集**上以 minibatch SVGP 训练；报告收敛时的**实测** wall-clock、迭代数、最终 ELBO/loss 与峰值显存，**禁止**从 6 迭代外推到 60k。
3. **成本口径**：NN 固定 10 epochs / 80 s / 0.033 GB（FACTS.md 硬规则）；GP 只报收敛实测值，不再写 250× 或 "lower bound on cost"。
4. **本机可行性评估**：本机仅 RTX 4050 Laptop **6 GB**（`nvidia-smi`），已实测 GP 6 迭代占 **3.613 GB**（卡容量的 56–59%）；全量 40k + 1,024 inducing + 784 维 ARD 在 6 GB 卡上极可能 OOM，须降到 minibatch SVGP 并可能减少 inducing 数/输出维，导致与已报 132 s/3.61 GB 不可比。即便跑通也需数小时，且**不改变本文任何覆盖结论**——收益为零、风险与成本极高。结论：CONVERGE 在工程上不划算，在科学上不必要。

---

## 6. CMAME 方法论文对"成本基线未收敛但用于外推"的容忍度

**核查结果：未找到。** 对本地 73 篇 CMAME 全文抽取后，以 `not/did not/failed to converge|without convergence` × `cost/extrapolat/baseline/time/budget` 及 `extrapolat × cost/baseline/training/iterations` 两组模式检索，命中项全部是**模型外推**（时间/空间/数据外推）或 MCMC 的一般性说明，没有一篇把"未收敛基线外推"当作成本比较来报告。相反，可引用以下 3 条**反面规范证据**（成本一律绑定已收敛/固定预算 + 实测 + 重复）：

1. **CMAME 2024, 117698**, *Simultaneous and Meshfree Topology Optimization with Physics-informed Gaussian Processes*（同为 GP 方法论文，最贴近本稿情形）：设 `0.001 optimality tolerance and 200 maximum iterations`（明确收敛判据），并写 `The median of final objective function value and computational cost across 10 repetitions are reported`（成本与收敛后的最终目标值并列，跨 10 次重复）。
2. **CMAME 2025, 117748**, *Learning the physics-consistent material behavior from experimentally measurable data via PDE-constrained optimization*：`With the maximum number of iterations set to 100, all three models achieved loss values around 1 × 10−6` —— 固定迭代预算的正当性由**已证明收敛到 1e-6** 给出，而非假定。
3. **CMAME 2025, 117888**, *Kolmogorov-Arnold PointNet: Deep learning for prediction of fluid fields on irregular geometries*：报 `average training time of 14.28542 seconds per epoch` 与 `8.85618 seconds per epoch`，在**参数量近似相等**下得出 `approximately 1.614 times greater` —— 成本比由同口径实测每 epoch 时间构造，而非从未收敛点外推。

（补充：CMAME 2025, 117785 VINO 先写 `convergence to a steady state` 再报 `The computational time taken for the training part is 1282 s`，同属先收敛后报成本。）

→ 目标期刊的实际规范是**收敛后报实测成本**；本稿 §4.7 的做法不仅无先例可援引，反而与最贴近的 GP 类论文（117698）做法相反。

---

## 7. 给 team-lead 的一句话建议

执行 REMOVE：重跑 `merge.py`（parts 已干净），再手工清 `parts/intro_discussion.md:51` 的 cost-gap 句、`FACTS.md` 三条 GP 行与 `Latex/README.md` 的 37/36 矛盾；不要试图收敛一个 6 迭代冒烟测试来支撑一个本文根本不依赖的数字。
