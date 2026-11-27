# 全文一致性终审（定版）— consistency-auditor

审计对象：`05_manuscript/paper_v2.md`
版本指纹：md5 `4f65b4883763c2f5647e83cc4e0eff4e`，307 行，**9,320 词**，参考文献 **27 条**，mtime 17:19。
冻结副本：`audit/snapshot_final_4f65b48.md`（与 `paper_v2.md` `diff` 为 0，可复核）。
数据复核：`04_prototype/results/w6_seed{0..4}.csv` 全部用 Python 重算；口径以 `FACTS.md` 为准。
上一版报告（锚定 26 条引用的中间态）已归档为 `audit/consistency_report_v1_snapshot193870c.md`。

---

# 0. 结论

| 类别 | 结论 |
|---|---|
| 1 数值一致性 | **通过** — 11 个指定量在摘要/§4/§5/§6 全部自洽，CSV 独立重算无一不符；`4f65b48` 版 §4.7 的 `132 s/iter` 与 `990 s×20 次` 硬冲突已在后续版本删除（见 §0b）。 |
| 2 交叉引用 | **通过（2 处瑕疵）** — Table 1–4、Fig. 1–5 全部存在、编号连续、均被正文引用；无 `Table 5`/`Fig. 6`/`Section 2.5` 空引用。瑕疵为 §4.7 从未被引用、Fig. 3 图注与 §4.4 正文对"哪些档位入图"说法不一。 |
| 3 引用编号 | **通过** — 编号 1–N 连续无跳号、每条至少被引一次、严格按首次出现升序、参考文献之后无引用（`4f65b48` 为 27 条，最新版 30 条，两者均通过）。剩余 2 处"论点与文献不匹配"属内容问题，见 §3.2。 |

> 与 team-lead 口径的出入：你来文写"25 条参考文献、0 占位"，实测为 **27 条**，且仍有 2 个占位符（见 §2.3）。

---

# 0b. 漂移增量（本报告落盘后稿件又变了多次，最新指纹 `2960b2b`，9,345 词 / 31 条参考文献）

`paper_v2.md` 在 17:19 之后连续改动：`4f65b48` → `3731978` → `5443c96` → `db3a3a0` → `2960b2b`。正表锚定 `4f65b48`（行号以该版为准）；下表汇总后续变化对结论的影响。最新副本：`audit/snapshot_final_5443c96.md`（前一版）。

| 变化 | 位置 | 影响 |
|---|---|---|
| §4.7 的 `990 s`、`twenty iterations`、`about 140 iterations` **全部删除**，只留 `132 s per iteration` 与 `5 to 6 h` | L206 | **第 1 类唯一硬冲突消失**，数值一致性转"通过" |
| 新增 [24] Lei & Wasserman、[25] Diquigiovanni、[27] Šidák、[31] Rasmussen & Williams | §2.1/§2.2/§2.3/§4.7 | 条数 27→30→**31**；重跑后仍 **31/31 全被引、1–31 连续、首次出现严格升序**，通过 |
| 全文 `alpha` 词形改为 `α`（词形计数 0、符号 83），`alpha*`/`alpha_Q` 同步为 `α*`/`α_Q` | 全文 | 符号内部自洽；但与 `psi`（词形 16 处、`ψ` 0 处）形成"一个量用希腊字母、另一个量用拉丁词"的非对称，见 §5 |
| 参考文献表改为 bibtex 风格，6 条带 LaTeX 转义 | L275/277/281/287/289/307 | **阻断项仍在**：`Cand{\`e}s`、`Boull{\'e}` 会原样印出；[27] `\v{S}}id{\'a}k` 多一个 `}` |
| 正文引用改为纯数字，`[?` 与 `cite:` 计数均为 0 | 全文 | 引用系统已收敛 |

**当前仍待处理（按严重度）**
1. `<REPOSITORY-URL>`、`<DOI>`、`*Authors and affiliations to be inserted.*`（L3、L251 区）。
2. §4.7 `Within the iteration budget it does not converge at that data size` —— 迭代预算的数值已被删掉，此处成了"未定义的预算"，审稿人会问"多少预算"。要么补回预算数，要么删掉 `within the iteration budget`。
3. §1 L21 `spatially adaptive normalisation [15]` —— [15]=Chin 的神经算子 CP，标题来自 arXiv 2606.09923，不支持"空间自适应归一化"；建议只改写该从句为 `neural-operator conformal prediction for physics simulation [15]`，编号与句子顺序均不动。
4. Fig. 3 图注与 §4.4 的入图档位说法不一。
5. 摘要 `psi` 未定义；图注仍写 `ψ` 而正文 `ψ` 计数为 0（图文不一致）。
6. 磁盘上并存三套图文件名（正文 `Figure N` / `figures/figN_*` / `figures/final/*`）。

**已修**：6 条参考文献的 LaTeX 转义与 [27] `\v{S}}id` 的多余 `}` 已在后续版本改为 Unicode 纯文本（`Candès` / `Boullé` / `Šidák`），实测转义行数 0。

---

# 1. 数值一致性

## 1.1 指定量的跨章节写法（逐条核对）

| 量 | 位置 → 写法 | 判定 |
|---|---|---|
| 55.3 | 摘要 L7 `55.3%`；亮点 L11 `55.3%`；§1 L31 `55.3%`；§4.3 L164 `55.3%`；§4.5 L188 `55.3%`；§5 L215 `55.3%`；表3 `0.5532 (0.0213)` | 一致 |
| 34.9 | 摘要 L7 `a 34.9-point deficit`；§4.3 L156/L162 `34.86 (2.04)`；表3 `+34.86`；§5 L219 `+34.86 to −9.92 pp` | 一致（摘要取整，90.2−55.3=34.9 自洽） |
| 8.7 | 摘要 L7、亮点 L12、§1 L31、§5 L225 `8.7 points`；表3 `−8.73`；§4.3 L156/L162 `8.73` | 一致 |
| 99.1 | 摘要 L7、亮点 L14、§5 L215 `99.1%`；§4.4 L172 `99.07%` | 一致（取整） |
| 5.4× | 亮点 L14 `5.4-fold`；§4.4 L172、L178 `5.38` | 一致（0.05/0.0093=5.38） |
| 0.60 | §4.3 L164、§4.5 L184 `0.60 (0.02)`、L186 图注、L190、§5 L217 | 一致 |
| 11.3 | §4.4 L172 `11.3 ± 0.7`（五种子 κ）；L174 `10.38 to 11.36`（seed 0 的 m_eff）；L178 `11.3 of them`；图3 图注 `κ = 11.3 ± 0.7`；§5 L225 `10.4 to 11.4` | 一致（点估计/区间/取整三种角色已分开） |
| 9.3e-3 | §4.4 L170 `9.3e-3 ± 0.5e-3`；图2 图注 `α* = 9.3×10⁻³`；§3.3 L106 引 `6.25e-4`（seed 0） | 一致；**但 e 记法与 ×10⁻ⁿ 记法混用**（正文 e 记法、图注 ×10⁻ⁿ），建议统一 |
| 0.972 | §4.6 L196 `0.972 at alpha = 0.08`；图5 图注 `α = 0.08 (0.972)`；§5 L227 `0.972` | 一致（重算 0.9718，范围 0.9659–0.9784） |
| 5.4e-4 | §3.3 L106、§4.6 L196、§5 L227 `5.4e-4`；图5 图注 `5.4×10⁻⁴` | 一致（记法同上） |
| 0.9999 | 表3 psi-mean 行 `0.9999 (0.0001)`；§4.3 L156；§3.3 L104 与图1 图注指"nominal 0.9999"（不同含义、上下文可辨） | 一致 |

**结论：这 11 个量无一处数值不一致。** 我另用 Python 独立重算了 α\*、κ、m_eff、宽度比、simultaneous 插值，全部与正文相符（含最易错的宽度比 2.01 / 7.7 / 14.7 / 13.1）。

## 1.2 不一致清单

| # | 位置 | 现状 | 应改为 |
|---|---|---|---|
| **1** | §4.7 L206 | `takes 132 s per iteration at 3.61 GB … Extrapolated to 60,000 samples it needs 5 to 6 h, **about twenty iterations at roughly 990 s each** and some 250 times the neural fit` — 132 s/iter 与 990 s/iter 互斥：18,000÷132≈136 次，18,000÷990≈18 次；同一段给了两个迭代成本，读者无法同时接受 | 二选一并只留一套：按 FACTS §7，写 `5 to 6 h, about 140 iterations at that rate`（删去 990 s 与 twenty）；若坚持 60k 规模下 990 s/iter，则须同时删掉"132 s per iteration"，并注明该成本随样本量线性外推，与 8k 子集下的 132 s/iter 不是一个量 |
| 2 | §4.5 L184 | `the same four ratios are 2.01 (0.12), 7.7 (0.6), 14.7 (0.7) and 13.1 (0.7)` — 同一句内有效位数不一致（2.01 三位、7.7 两位） | `2.01 (0.12), 7.73 (0.57), 14.73 (0.67) and 13.14 (0.65)`，或全部降到两位 `2.0, 7.7, 14.7, 13.1` |
| 3 | §4.7 L206 | `1,024 inducing points` 与 FACTS §2 `1k inducing` 一致；但正文未说明 8k 子集与 60k 的关系，导致 #1 的 990 s 看似凭空出现 | 补半句 `the 8,000-sample subset is fixed, so per-iteration cost does not grow with the 60,000-sample budget` |

## 1.3 已修（相对上一版，无需再动）

`0.9502 ± 0.0008` 已加 "for the psi model"（L104、L137）；"less than a tenth of the deficit" 已改为 "the seed standard deviation of the deficit is 6% of its size"（L162）；§4.4 "kappa = 11.3 lies inside that range" 已改为 seed 0 的 `10.95`（L174）；§4.5 已补 "The gap itself crosses zero at alpha*"（L190），亮点第 3 条由此获得支撑。

---

# 2. 交叉引用

## 2.1 表与图

| 对象 | 位置 | 现状 | 判定 |
|---|---|---|---|
| Table 1 | L45 图注；L43 正文 "Table 1 states the four definitions" | 存在且被引 2 次 | 通过 |
| Table 2 | L118 图注；L116 正文 "Table 2 lists the settings that do not vary" | 存在且被引 2 次 | 通过 |
| Table 3 | L147 图注；L143、L156、L164 正文 | 存在且被引 6 次 | 通过 |
| Table 4 | L229 图注；L33、L227、L241 正文 | 存在且被引 5 次 | 通过 |
| Table 5 | 全文 | 命中 0 | 通过（无空引用） |
| Fig. 1 | L135 图注；L133、L139 正文 | 存在且被引 2 次 | 通过（上一版缺 Fig. 1 已补） |
| Fig. 2 | L145 图注；L143、L168、L180 正文 | 存在且被引 3 次 | 通过 |
| Fig. 3 | L176 图注；L174 正文 | 存在且被引 1 次 | 通过（有瑕疵，见 2.2） |
| Fig. 4 | L186 图注；L184 正文 | 存在且被引 1 次 | 通过 |
| Fig. 5 | L198 图注；L196、L202 正文 | 存在且被引 2 次 | 通过 |
| Fig. 6 | 全文 | 命中 0 | 通过（图已重编号为 1–5） |

## 2.2 小节与瑕疵

| 位置 | 现状 | 应改为 |
|---|---|---|
| §4.4 L174、L180 | `of Section 2.3` / `The diagnostic of Section 2.3` | 通过（`Section 2.5` 已清零，实测命中 0） |
| 全文 | 小节引用仅指向 2.3 / 4.2 / 4.3 / 4.4 / 4.5 / 4.6，全部存在 | 通过 |
| §4.7 L204 | 小节存在，但**正文无任何一处引用它**（§5、§6 均未提），是孤儿节 | 在 §5 局限或 §6 加一句负担对比，或移入附录；否则读者不知它为何在 Results 内 |
| Fig. 3 图注 L176 vs §4.4 L174 | 图注：`Levels below α = 1e-3 are omitted as unresolved or saturated`；正文：只排除 `p = 0.9993`（即 α=1e-4）这一档，α=5e-4 的 m_eff=10.42 仍在 10.38–11.36 区间内 | 二者统一：图注改 `the saturated level at α = 1e-4 is omitted`，与正文同一规则 |
| L45 / L118 / L147 / L229 | 表标题样式不一：Table 1、4 用 `**Table N.**`（粗体），Table 2、3 用 `*Table N.*`（斜体） | 统一为 `**Table N.**` |
| L253 | `## References` 为 H2，而 `# 1.`–`# 6.`、`# Data and code availability` 为 H1 | 改 `# References` |

## 2.3 占位符（team-lead 口径 "0 占位" 不成立）

| 位置 | 现状 | 应改为 |
|---|---|---|
| L3 | `*Authors and affiliations to be inserted.*` | 填入作者与单位，或删除该行 |
| L251 | `archived at <REPOSITORY-URL> under DOI <DOI>` | 填实仓库链接与 DOI |

---

# 3. 引用编号

## 3.1 编号体检（全部通过）

| 检查项 | 结果 |
|---|---|
| 参考文献条数 | 27（`[1]`–`[27]`，L255–L307） |
| 编号连续性 | 1–27 连续，无跳号，无重号 |
| 每条是否被引 | 27/27 均至少被引一次（最少 1 次：[1][2][3][4][11][17][18][25][26][27] 各 1 次） |
| 首次出现顺序 | `[1][2]…[27]` 严格升序，无一处倒序 |
| 参考文献之后的引用 | 无（body 以 `# References` 切分后解析） |
| 区间写法 | `[1-4]` / `[5-7]` / `[8-10]` / `[13-16]` 均展开校验通过 |

## 3.2 内容匹配问题（编号正确、论点错配）

| # | 位置 | 现状 | 应改为 |
|---|---|---|---|
| 1 | §5 L239 | ~~`Adaptive or locally weighted scores [12,15]`~~ → 最新版已改为 `[12]`（已消除错配；如需补第二篇，用 [20] Gopakumar《Calibrated physics-informed UQ》，不要再挂 [15]） | 无需动作，或补为 `[12,20]` |
| 2 | §1 L21 | `residual scores over the mesh [13]`（[13]=Mabtoul，CP for **mesh-based simulations** ✓）、`domain-fraction criteria [14]`（Stent ✓）、`spatially adaptive normalisation [15]`（[15]=Chin《Conformal prediction for neural operators: distribution-free UQ in physics simulation》，标题与摘要均未涉及"空间自适应归一化"，✗）、`variants written for simulation outputs [16]`（Gopakumar MLST ✓）。**13 与 16 的对应是正确的，只有 15 这一处论点与文献不匹配。** | 不必重排句子，只需把第三个从句改写成 Chin 那篇真正做的事，编号 13,14,15,16 自然保持升序：`… residual scores over the mesh [13], domain-fraction criteria [14], neural-operator conformal prediction for physics simulation [15] and variants written for simulation outputs [16].`；若要保留"空间自适应归一化"这一论点，正确归属是 [20] Gopakumar《Calibrated physics-informed uncertainty quantification》，但那会破坏首现升序，故不推荐 |

---

# 4. 必改 TOP（定版，按严重度）

| 排名 | 位置（以最新版为准） | 现状 | 改为 |
|---|---|---|---|
| 1 | L3、L251 区 | `*Authors and affiliations to be inserted.*`、`<REPOSITORY-URL>`、`<DOI>` | 填实后再送审 |
| 2 | §4.7 | `Within the iteration budget it does not converge at that data size` —— 迭代预算数值已随 990 s 一并删除，此处成了未定义的预算 | 补回预算数，或删去 `within the iteration budget` |
| 3 | §1 L21 | `spatially adaptive normalisation [15]`，而 [15]=Chin 的神经算子 CP，非空间自适应归一化 | 保留编号、改写论点：`neural-operator conformal prediction for physics simulation [15]` |
| 4 | Fig. 3 图注 | `Levels below α = 1e-3 are omitted`，与 §4.4 只排除 α=1e-4 一档不一致 | `The saturated level at α = 1e-4 is omitted` |
| 5 | §4.7 | 小节在正文中零引用 | §5 或 §6 加一句成本对比，或移入附录 |
| 6 | §4.5 L184 | `2.01 (0.12), 7.7 (0.6), 14.7 (0.7) and 13.1 (0.7)` 有效位数不齐 | `2.01, 7.73, 14.73, 13.14`（s.d. 同步 0.12/0.57/0.67/0.65） |
| 7 | 全文 | `α`（希腊，83 处）+ `psi`（拉丁词，16 处，`ψ` 已清零）：一个参数用符号、一个对象用词，非对称；图注仍写 `ψ` | 二选一并全文一致；若保留 `psi`，首次出现处写成 "psi (ψ)" 并说明它是数据集变量名，同时把图注改 ASCII |
| 8 | 打包 | 磁盘并存三套图名：正文 `Figure 1–5`、`figures/fig1_*`、`figures/final/*` | 投稿打包前收敛为一套，文件名与图号同号 |

---

# 5. 说明

- 本轮只做只读核查，未改动 `paper_v2.md`；唯一写入是 `audit/` 下的本报告与四份快照。
- 稿件在 16:56→17:2x 间至少变动 9 次：`e9d6173`→`6db0fe0`→`193870c`→`44b4f52`→`8e5ed75`→`eeeb8ea`→`4f65b48`→`3731978`→`5443c96`→`db3a3a0`→`2960b2b`。正表锚定 `4f65b48`，增量见 §0b。**每次核查都会得到不同条数（27→30→31），所以任何"第 N 条"的结论都必须带指纹。**
- 未改动的已知小项（不影响判定，供可选处理）：§4.3 L160 与 §4.5 L192 的 `exact`（实为 valid / never under-covers）；§4.6 L202 "equivalent" 实为实测重合；§4.4 L178 "the model … fixed in Table 3" 跨两个模型，宜加 "within a row of"。
