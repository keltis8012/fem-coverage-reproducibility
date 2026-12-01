# v2 理论核验与 v3 理论节报告（task-4, theory-verifier）

- 任务：task-4（理论核验 + v3 理论节重写）
- 写权范围：05_manuscript/audit_v3/theory/**、05_manuscript/audit_v3/theory_verification.md、05_manuscript/v3/theory_section.tex
- 日期：2026-12-01
- 结论一句话：v2 的 Prop.1 本身正确，但 §2.2/§2.3/Prop.3 的核心概率陈述**错**（把联合覆盖 (1−α)^m 当作最大值覆盖），κ 的"有效独立单元数"解释**不成立**；v2 的 Prop.2 另有两处未被 brief 记录的数学错误（capped quantile 在 n_j < (1−α)/α 时失效；证明的是 pointwise 残差事件而非 QoI 事件），Prop.4 不是命题而应降级为启发式注记。v3 的四个新命题 A/B/C/D 已独立推导、严格证明并用 Monte Carlo 验证（19 个设计、4×10^6 次抽样、逐样本事件包含违反数 = 0）。
- 本文所有数字均由本目录脚本现场运行产生，落盘在 results/；复现命令见 §9。

---

## 1. 总判定表

| 编号 | 对象 | 判定 | 摘要 |
|---|---|---|---|
| P1-1 | v2 §2.2 句 "the propagated coverage reduces to (1−α)^m" | **FAIL** | 精确值为 (1−α/2)^m−(α/2)^m；m=13, α=0.05 时 0.71955 vs 0.51334（比值 1.4017） |
| P1-2 | v2 §2.3 句 "the maximum would be covered with probability (1−α)^m" | **FAIL** | 同上；(1−α)^m 是"全部条目同时被覆盖"的联合覆盖，是 p 的严格下界（m≥2） |
| P1-3 | v2 §2.3/§4.4/Conclusion 的 "κ 为有效独立单元数" | **FAIL** | 理想参照 κ_ideal(13,0.1)=6.4736≈m/2，不是 m；κ 无上下界 1≤κ≤m；m_eff(α) 在理想情形也不是常数（m=13 时 5.3955→6.4984） |
| Prop.1 | maximal-residual identity | **PASS（小修）** | 等式与"联合⇒覆盖"均正确；需补 q>0、并把 "converse fails" 写成存在性陈述；该命题不能推出 (1−α)^m |
| Prop.2 | local-index validity | **FAIL（两处新错误）** | (a) k_j=min(⌈(n_j+1)(1−α)⌉,n_j) 在 n_j<(1−α)/α 时给覆盖率 n_j/(n_j+1)<1−α，正确做法是 q=+∞；(b) 命题证明的是 P(|e_J|≤q_S(J))≥1−α，不是 QoI 覆盖；QoI 需 hit event，P(QoI)≥h−α |
| Prop.3 | κ bounds | **FAIL（两端都错）** | 假设 p≥(1−α)^m 与 p≤1−α 均非普适；反例：κ=13.4854>m=13（m=13 稀疏单侧设计）与 κ=0.0410<1（shielded 过覆盖设计）；正确普适上界 κ≤U(13,0.1)=13.6441，条件性下界 κ≥0.4722 |
| Prop.4 | smooth-Gaussian reference | **PARTIAL** | 只是 EEC 启发式，不是命题，无证明，且只描述上尾、缺假设（零均值/单位方差/协方差光滑/非退化），应降级为 Remark |
| §4.4 句子 | "It equals the number of units..." | **FAIL** | κ=11.31 vs κ_ideal=6.4736，放大 1.75 倍；"α_Q/α*=10.75 是第二条路线"实为同一公式的一阶近似 |
| §4.9 句子 | "Using the site-wise half-width ... restores 0.9522–0.9553" | **PARTIAL** | psi 轴 hit rate=1.000，本地规则可认证；Darcy hit=0.215–0.235，P(QoI)≥h−α=0.12，0.9531 只是经验诊断，不是证书 |
| §2.3 识别性 | m_eff 稳定性判据 | **PARTIAL** | 定义可保留，但 "effective sites" 命名与解释应改；提出可证伪的 power-law 局部指数表述 |
| 审计报告 | audit 声称 "Prop.3 的 1≤κ≤m 仍可作宽松条件界" | **错** | 两端均被反例推翻；audit 其余算术（0.8856/0.9412 等）复核正确 |
| 格式（新发现） | v2 PDF Appendix B | **FAIL** | manuscript.tex 第 521/529/540/551 行的 markdown 粗体 **Proposition ...** 未转成 \textbf，PDF 正文逐字显示星号（pdftotext 证据见 §3.8） |

---

## 2. 记号与设定（与 theory_section.tex 一致）

- 固定预测器 f，预测场 ŷ= f(x)∈R^m，真场 y，残差 e_j = y_j − ŷ_j。
- 场层规则：常数半宽 q（pooled split-conformal），区间 [ŷ_j−q, ŷ_j+q]；pooled 水平定义 (1/m)Σ_j P(|e_j|≤q)=1−α。
- T(y)=max_j y_j；j*=argmax_j ŷ_j；Δ_j=ŷ_{j*}−ŷ_j≥0；传播区间 I_q(ŷ)=[max_j ŷ_j−q, max_j ŷ_j+q]。
- p(q)=P(−q≤max_j(e_j−Δ_j)≤q)；C_joint(q)=P(∀j |e_j|≤q)；A={max(e−Δ)≤q}，B={max(e−Δ)<−q}。
- κ = ln(1−α_Q)/ln(1−α*)，α* 解 p(α*)=1−α_Q；κ_ideal 用 Proposition B 的精确 p 解同一方程。

---

## 3. v2 逐条审计

### 3.1 ★P1：§2.2 与 §2.3 的 (1−α)^m（FAIL）

**原句（manuscript.tex:123）** "In the ideal case Δ_j=0 for all j and independent entries with common coverage 1−α, the propagated coverage reduces to (1−α)^m [29]."

**原句（manuscript.tex:147）** "If the m entries were independent, tied in predicted value and equal in residual scale, the maximum would be covered with probability (1−α)^m [29], so reaching a functional level 1−α_Q would require (1−α)^m at least 1−α_Q."

**错误**：设 P(|e_j|≤q)=1−α 且对称，则 P(e_j≤q)=1−α/2，故
p = P(−q≤max_j e_j≤q) = (1−α/2)^m − (α/2)^m（Proposition B）。
(1−α)^m = P(∀j |e_j|≤q) 是联合覆盖，只满足 C_joint ≤ p；只有当 m=1 时两者相等。v2 把"充分事件的下界"当成了"精确值"。

**证据 = 文件 + 命令 + 数值**：
- 脚本 s02_ideal_propB.py；结果 results/propB_exact_vs_joint.csv、propB_mc_check.csv。
- 命令：& 'C:\Program Files\Python311\python.exe' s02_ideal_propB.py
- 数值：m=13, α=0.05 → (1−α)^m=0.513342，精确 p=0.719548（比值 1.4017）；MC 200,000 次：p̂=0.720630，z=+1.43；联合覆盖 MC=0.514830。
- m=49, α=0.05 → 0.080995 vs 0.289219（3.57 倍）；m=196, α=0.05 → 4.30e−5 vs 6.997e−3（162.6 倍）；m=784, α=0.01 → 3.78e−4 vs 1.9647e−2（51.9 倍）。
- 另一方向的极端反例：v2 的 dispY 轴 m=784, α=0.05 时 (1−α)^m=3.43e−18、精确独立值 2.40e−9，而 v2 实测传播覆盖 0.987，说明"独立参照"与实际依赖结构可差天文数字，唯一起作用的是依赖与尺度结构。

**修正**：v3 用 Proposition A（双侧普适界）+ Proposition B（精确独立参照）替换；正文任何地方不得再把 (1−α)^m 写成传播覆盖。

### 3.2 Prop.1（PASS，小修）

**原句（manuscript.tex:521）** "Proposition 1 (maximal-residual identity). ... Then T(y) belongs to I_q(ŷ) if and only if −q≤max_j(e_j−Δ_j)≤q. The joint event that every entry satisfies |e_j|≤q implies coverage of T(y), but the converse fails whenever some other entry has Δ_j>0."

**复核**：恒等式正确（T(y)=ŷ_{j*}+max_j(e_j−Δ_j)）；"联合事件⇒覆盖"正确（max(e−Δ)≤max e≤q，且因 Δ_{j*}=0 有 max(e−Δ)≥e_{j*}≥−q）；反例构造正确（取 e_j=q+δ，δ∈(max(0,Δ_j−2q),Δ_j)，其余残差 0，则 max=0 或 q+δ−Δ_j∈(−q,q)）。**没有发现数学错误**。

**需小修的三点**：(i) 明确 q>0；(ii) "the converse fails whenever..." 是对事件的几何可能性陈述，应写 "there exists a realisation"；(iii) 该命题只是 event identity，**不含任何概率界**，v2 §2.2 由它跳到 (1−α)^m 是非法推断（这正是 P1 的错误链）。

**数值证据**：results/propA_designs.csv 中 19 个设计逐样本检查 "joint ⇒ prop" 违反数 = 0（见 §4.1）。

### 3.3 §2.3 的 m_eff / κ 解释（FAIL）

**原句（manuscript.tex:147）** "We replace m by an exponent read off the measured curve, m_eff(α) = ln p(α)/ln(1−α) ... Kappa is the effective count only in the reference case."

**问题**：(a) 定义本身可用；(b) "replace m" 与 "count" 暗示 m_eff 是单元数，但即使理想独立情形 m_eff(α) 也随 α 变（m=13：α=0.5 → 5.3955；α=0.05 → 6.4167；α=1e−3 → 6.4984），且极限为 m/2 而非 m；(c) κ_ideal(13,0.1)=6.4736，与 11.3 的正确比较是放大 1.75 倍，不是"≈13 个单元"。

**证据**：results/propB_meff_ideal.csv、propB_kappa_ideal.csv（脚本 s02）。理想 m_eff 表：0.5→5.3955，0.2→6.1381，0.1→6.3289，0.05→6.4167，0.01→6.4837，1e−3→6.4984；κ_ideal=6.473553。

### 3.4 Prop.2（FAIL，两处 brief 未记录的错误）

**原句（manuscript.tex:529）** "Let k_j = min(⌈(n_j+1)(1−α)⌉, n_j) and let q_{S(j)} be the k_j-th order statistic ... with q_{S(j)}=+∞ if n_j=0. ... then P(|e_J|≤q_S(J)) ≥ 1−α."

**错误 1（capped quantile）**：正确的 conformal 规则是 k_j=⌈(n_j+1)(1−α)⌉ 且当 k_j>n_j 时取 q=+∞。v2 把 q 截断为第 n_j 个次序统计量，此时覆盖率只有 n_j/(n_j+1)。有限宽度可行的充要条件是 n_j ≥ (1−α)/α。
- 证据：results/propD_feasibility.csv（脚本 s04）。α=0.10, n_j=3, k_j=4>3：正确规则区间无限（覆盖率 1，宽度无限），v2 capped 规则覆盖率 0.7500，MC 0.75425；α=0.05, n_j=9：capped 0.9000（MC 0.9020），正确规则 +∞。
- 影响：只要某些 stratum 的 n_j < (1−α)/α（1024 站点、2000 校准点、α=0.05 时阈值 19，平均每层仅 1.95），v2 的式子就无法给 1−α 认证。实测 Darcy 636–647/1024 个 stratum 为空，n_j≥19 的 stratum 只占 0.8%–1.5%。

**错误 2（证书对象）**：命题证明的是 P(|e_J|≤q_S(J))≥1−α，即"预测 argmax 处点态残差"的覆盖；而区间 [ŷ_J−q, ŷ_J+q] 覆盖 T(y) 的充要条件是 |max_j(e_j−Δ_j)|≤q（Lemma 1），二者仅在 J=argmax_j y_j 时相同。v2 自己在 Appendix B.2 承认这点，却在 §4.9/§4.8 把 0.9531 当作 "restored coverage"。正确结论（Proposition D）：P(QoI covered) ≥ h−α，h=P(J=true argmax)；当 h=1 时才是 1−α 证书。

**证据**：results/propD_validity.csv（脚本 s04）：分离设计（h=1.000）pointwise 0.89938、QoI 0.89938（α=0.10）；确定性错误索引设计（h=0.000）pointwise 0.89984、**QoI 0.00000**。

**另**：v2 句子 "Averaging over j preserves the bound" 本身没错，但必须补 hit event；"selection-induced covariate shift" 用词也不准确，同分布 iid 下按 J 分层不破坏 exchangeability，破坏它的是 cal/test 分布漂移，或对 pooled q_j 误用（需要 index invariance）。

### 3.5 Prop.3（FAIL，两端都错）

**原句（manuscript.tex:540-543）** "If (1−α)^m ≤ p(α) ≤ 1−α on the tested range, then 1 ≤ κ ≤ m. ... If p(α)=(1−α)^κ0 exactly, κ is independent of α_Q."

**错误**：
1. 假设 p ≥ (1−α)^m 不普适。反例 construction：m 个条目中同一时刻至多一个违反 |e_j|>q，每个位置概率 α，则 C_joint=p=1−mα<(1−α)^m（m=5, α=0.05：0.7504<0.7738）。证据：results/propA_designs.csv 行 disjoint_violations_m5（脚本 s01，p=0.750355，C_joint=0.750355，1−mα=0.75）。
2. 假设 p ≤ 1−α 不普适：pooled 规则下单个主导条目的残差尺度可小于 pooled 尺度，使 p>1−α（"过覆盖"正是论文 dispY 的情形）。
3. 结论 1≤κ≤m 两端均被显式反例推翻：
   - κ>m：m=13 稀疏单侧主导设计，κ=13.4854（上界 U=13.6441>m），results/propC_designs.csv；
   - κ<1：m=13 shielded 过覆盖设计，κ=0.0410；
   - κ=1 与 m 无关：全相关共同残差场 p=1−α，m=2 时 κ=1.0027、m=784 时 κ=0.9925（MC 插值误差内同为 1）。
4. 正确的普适结论（Proposition C，见 §4.3）：对 pooled 规则 0 < κ ≤ U(m,α_Q)=ln(1−α_Q)/ln(1−α_Q/m)，U(13,0.1)=13.6441；在"site-wise 对称校准 + 未屏蔽 argmax"下 κ ≥ L(α_Q)=ln(1−α_Q)/ln(1−2α_Q)=0.4722，且该下界可达（构造 κ=0.4730）。
5. "If p=(1−α)^κ0 exactly, κ is independent of α_Q" 也不严格：只有幂律曲线在两点之间成立才成立；且 α_Q 改变时交叉点可能不存在。应写成"幂律是充分非必要条件"。

### 3.6 Prop.4（PARTIAL）

**原句（manuscript.tex:551）** "Proposition 4 (smooth-Gaussian reference, not fitted). For a twice-differentiable Gaussian residual field e(s) ... Under the Gaussian kinematic formula its probability is approximated by the expected Euler characteristic ..."

**问题**：不是命题（无精确结论、无证明）；"twice-differentiable Gaussian" 缺零均值、单位方差、协方差光滑且非退化等假设；EEC 只给上尾近似，而 QoI 覆盖 p=P(−q≤sup(e−Δ)≤q) 还含下尾；"Hermite polynomials in q" 应写成标准化阈值 (q−Δ(s))/σ(s) 的多项式；tilt 非常数时 excursion level 逐点变化，EEC 的"平移"表述不严谨。
**修正**：v3 应写成 Remark（启发式极值读法，明确 asymptotic/high-threshold、不作计算依据），正文中 Prop A 才是严格结论。理由还在于：Proposition A 已证明上界只依赖边缘与 tilt、不依赖依赖结构，因此"相关结构通过几何起作用"只是对 C_joint/A 项的定性解释。

### 3.7 §4.4、§4.8、§4.9、Conclusion 中的连带错误

- manuscript.tex:299 "It equals the number of units that would have to be covered jointly only in the ideal independent, equal-scale case" → 错（应为 κ_ideal=6.4736，且是"收紧指数"不是单元数）。
- 同段 "The first-order approximation α_Q/α* gives 10.75, within about 5% of κ, so the two routes to the same exponent agree." → 两者是同一公式的近似（α_Q/α* vs |ln(1−α_Q)|/|ln(1−α*)|），不是独立路线。
- 同段 "so no seed sits in the regime where the effective count would collapse towards a single unit" → 应改为"所有种子都高于理想独立参照 6.4736 至少 1.6 倍"。
- manuscript.tex:302 "The count can be checked inside a seed..." → "The exponent can be checked..."。
- manuscript.tex:312 "Its value near 11 on an axis of 13 steps records..." → 11/13≈0.85 是错误比较；正确比较是 11.31/6.4736=1.75。
- manuscript.tex:410 "It is not a literal count of jointly covered entries outside the ideal reference case" → 即使在理想情形也不是 count（κ_ideal≈m/2）。
- manuscript.tex:452 "The effective count follows it as well" → "The calibration-only exponent follows it as well"。
- manuscript.tex:500 Conclusion "the exponent reduces to a count of independent units only in the ideal equal-scale case" → 应为"理想独立参照为 κ_ideal(m,α_Q)，约为 m/2，实测值相对它是放大倍数"。
- manuscript.tex:315 "Pooling the two axes into one amplification factor would average an identifiable count against an unidentifiable one" → "exponent"。

### 3.8 新发现：v2 PDF 中的 LaTeX 格式事故（FAIL，格式）

manuscript.tex 的 Appendix B 是 markdown 残留：第 521、529、540、551 行以 **Proposition N (...).** 形式存在（markdown 粗体），pdflatex 会在正文逐字输出星号。
**证据**：命令 pdftotext -f 34 -l 36 manuscript.pdf - 的输出行首为 **Proposition 3 (bounds and limiting cases).**（pdftotext 23.02.0）。
**修正**：v3 手写 tex 用 \textbf{Proposition 3 (...)} 或 amsthm 环境；同时检查 "twicedifferentiable"（缺连字符）、unicode Δ 等转换残留。

### 3.9 对 audit 报告的复核（brief 要求"不得迷信"）

- audit §5.1 的算术全部复核正确：m=13, α=0.05 时 (1−α)^m=0.5133、精确 0.7195；α=0.0093 时 0.8856 vs 0.9412；"精确 m_eff"=6.42 与本文 m_eff(0.05)=6.4167 一致。
- **audit 的一处误判**：§5.1 影响列表写 "Prop.3 的 1≤κ≤m 仍可作宽松条件界，但不能支撑≈13 个有效单元"。该"条件界"的假设（p≥(1−α)^m 且 p≤1−α）并不普适，结论两端都有反例（§3.5），因此不能保留为条件界，必须整体重写为 Proposition C。此点已与 brief P1 的"上界不成立/需重新推导"一致，但 brief 未指出下端 κ≥1 也不成立、且假设本身有反例。

---

## 4. v3 核心理论（独立推导 + MC 验证）

完整陈述与证明见 05_manuscript/v3/theory_section.tex（英文，LaTeX 编译通过，10 页 preprint，0 error / 0 overfull；见 §9 编译命令）。此处给证明要点与数值验证。

### 4.1 Proposition A（双侧普适界）

对任意联合分布、任意 Δ_j≥0、任意固定 q>0：

  C_joint(q) ≤ p(q) ≤ P(∩_j{e_j ≤ q+Δ_j}) ≤ min_j P(e_j−Δ_j ≤ q)

且 p=P(A)−P(B)，A={max(e−Δ)≤q}，B={max(e−Δ)<−q}，B⊆A。
证明：(i) 联合事件 ⇒ 传播事件（用 Δ_{j*}=0）；(ii) A⟺所有 e_j≤q+Δ_j；(iii) A\B=传播事件。
推论 A.1：C_joint ≥ 1−Σ_j P(|e_j|>q)，pooled 规则下 = 1−mα（mα<1 时非平凡）。
推论 A.2：p ≤ P(e_{j*}≤q)（Δ_{j*}=0）；对称且 P(|e_{j*}|>q)=α 时 p≤1−α/2。
Remark A.3（紧性）：下界由"互斥违反"构造达到；单条目上界由单侧主导+屏蔽达到；分离极限 Δ_j ≥ q+ess sup e_j (j≠j*) 时 p=P(|e_{j*}|≤q) 精确成立；理想 iid 时 p=(1−α/2)^m−(α/2)^m。

**MC 证据**（s01_bounds_propA.py → results/propA_designs.csv、propA_checks.json）：19 个设计、每设计 200,000 抽样；**逐样本事件包含违反数 = 0**（joint⊆prop、prop⊆A、prop⊆{e_j−Δ_j≤q}、B⊆A），即所有不等式不是"统计上成立"而是路径级成立。

| 设计 | m | p | C_joint | min_j 上界 | 1−mα | 结论 |
|---|---:|---:|---:|---:|---:|---|
| iid_gauss_m13 | 13 | 0.7206 | 0.5154 | 0.9743 | 0.35 | p=精确公式 0.71955 |
| iid_gauss_m49 | 49 | 0.2887 | 0.0814 | 0.9742 | <0 | 独立场 p 迅速塌缩 |
| equicorr0.9_m13 | 13 | 0.9262 | 0.8630 | 0.9746 | 0.35 | 正相关显著抬高 p |
| equicorr0.99_m784 | 784 | 0.9399 | 0.9014 | 0.9748 | <0 | 高相关下 p 仍高 |
| iid_separated_m13 | 13 | 0.9496 | 0.5128 | 0.9748 | 0.35 | 分离极限 p=1−α=0.95 |
| hetero_psi_like_tied | 13 | 0.6751 | 0.3506 | 0.6751 | 0.35 | 单条目上界取等 |
| hetero_psi_like_shielded | 13 | 0.3498 | 0.3498 | 0.6750 | 0.35 | 屏蔽后 p=C_joint |
| one_sided_minbound | 5 | 0.9495 | 0.9495 | 0.9495 | 0.75 | min_j 上界取等（0.9495 vs 1−α=0.95） |
| disjoint_violations_m5 | 5 | 0.7504 | 0.7504 | 0.9495 | 0.75 | 下界取等（=1−mα） |
| shield_overcover_m784 | 784 | 1.0000 | 0.0000 | 1.0000 | <0 | 过覆盖极端（依赖使其 p=1） |
| common_residual_m2 | 2 | 0.9499 | 0.9499 | 0.9752 | 0.90 | 全相关 p=1−α |
| common_residual_m784 | 784 | 0.9506 | 0.9506 | 0.9750 | <0 | 同上，m 无关 |
| t3_iid_m13 | 13 | 0.7184 | 0.5119 | 0.9744 | 0.35 | 重尾下公式仅由独立+对称决定 |

### 4.2 Proposition B（理想精确参照）

独立、对称、等尺度、Δ_j=0、P(|e_j|≤q)=1−α 时
p(α,m)=(1−α/2)^m−(α/2)^m，C_joint=(1−α)^m，且 (1−α)^m ≤ p，等号仅 m=1；m=1,2 时 p=1−α。
κ_ideal 解 (1−α*/2)^m−(α*/2)^m=1−α_Q，κ_ideal=ln(1−α_Q)/ln(1−α*)。
渐近：设 L=−ln(1−α_Q)，α*_ideal=2L/m+O(m^−2)，κ_ideal=m/2−L/4+O(1/m)（α_Q=0.1 时修正项 0.0263）。
"错误参照"（用联合覆盖）给出 α*=1−(1−α_Q)^{1/m}、κ=m。

**证据**（s02_ideal_propB.py → propB_exact_vs_joint.csv、propB_kappa_ideal.csv、propB_meff_ideal.csv、propB_finite_sample.csv）：
- 公式 vs (1−α)^m（α=0.05）：m=2: 0.950000/0.902500；13: 0.719548/0.513342；49: 0.289219/0.080995；196: 0.006997/0.000043；784: 2.40e−9/3.43e−18。
- MC（200,000）：m=13, α=0.05：p̂=0.720630（z=+1.43），联合 0.514830；m=49, α=0.01：0.784240（z=+2.19）；全部 |z|<2.2。
- κ_ideal 表（α_Q=0.10）：m=13 → α*=0.0161438, κ_ideal=6.473553；m=49 → 0.0042958, 24.473632；m=196 → 0.0010748, 97.973653；m=784 → 2.6876e−4, 391.973658；m/2 比值 0.9959/0.9989/0.9997/0.9999。**错误参照均为 κ=m**。
- 有限样本 pooled conformal（m=13, α=0.05）：n_cal=20000 时 p 均值 0.71969（sd 0.00639），场边际 0.95011；公式 0.719548，说明精确公式即总体参照，有限样本只引入 O(n^−1/2) 波动。

### 4.3 Proposition C（κ 的正确刻画）

定义（measured）：κ=ln(1−α_Q)/ln(1−α*)，α* 为实测曲线 p(α*) = 1−α_Q 的交叉；无交叉则 κ 不可辨识、不报告。
结论：(i) pooled 规则下 p(α)≥1−mα ⇒ κ ≤ U(m,α_Q)，U(13,0.1)=13.6441；
(ii) κ 可 >m（稀疏单侧主导，κ=13.4854，U=13.6441），可 <1（shielded 过覆盖，κ=0.0410），无普适正下界；
(iii) κ 非 m 的函数：共同残差场在 m=2 与 m=784 都有 κ≈1（1.0027 / 0.9925）；
(iv) 若未屏蔽 argmax 满足 P(e_{j*}>q(α))≤α/2（site-wise 对称校准即满足），则 κ ≥ L(α_Q)=ln(1−α_Q)/ln(1−2α_Q)=0.4722，且可达（构造 κ=0.4730）；
(v) m_eff(α)=ln p/ln(1−α) 即使理想情形也不是常数（5.3955–6.4984 for m=13），交叉处等于 κ_ideal≈m/2，**不是有效独立单元数**。
与 κ_ideal 的关系：κ/κ_ideal 是相对理想独立场的"收紧放大倍数"；实测 psi 轴 11.31/6.4736=1.75（v2 二实现归档：10.76/6.4736=1.66）。注意 κ 可低于 κ_ideal（等相关 ρ=0.5, m=13 时 κ=3.9388），因此它不是下界，只是参照。

**证据**：s03_kappa_propC.py → propC_designs.csv、propC_curves.csv、propC_counterexamples.json。

| 设计 | m | α* | κ | U | p(0.05) | 说明 |
|---|---:|---:|---:|---:|---:|---|
| ideal_iid_m13 | 13 | 0.016014 | 6.5266 | 13.6441 | 0.7199 | MC 与解析 6.4736 差 0.8%（插值误差） |
| equicorr0.5_m13 | 13 | 0.026395 | 3.9388 | 13.6441 | 0.8327 | 正相关降低 κ |
| equicorr0.9_m196 | 196 | 0.036639 | 2.8226 | 206.45 | 0.8743 | 强相关使 κ 远小于 κ_ideal=98 |
| hetero_psi_like_m13 | 13 | 0.015448 | 6.7675 | 13.6441 | 0.6759 | 异尺度抬高 κ |
| sparse_one_sided_m13 | 13 | 0.007783 | 13.4854 | 13.6441 | 0.6181 | κ>m，逼近普适上界 |
| shield_overcover_m13 | 13 | 0.923601 | 0.0410 | 13.6441 | 1.0000 | κ<1 |
| common_residual_m2 | 2 | 0.099741 | 1.0027 | 2.0541 | 0.9500 | κ=1 |
| common_residual_m784 | 784 | 0.100712 | 0.9925 | 825.97 | 0.9504 | κ=1，与 m 无关 |
| sitewise_shield_m13 | 13 | 0.199684 | 0.4730 | 13.6441 | 0.9749 | 条件性下界取等（0.4722） |

### 4.4 Proposition D（local-index 认证）

设定：J(X)=argmax ŷ；stratum S(j)；q_{S(j)} 为 |e_{i,j}| (i∈S(j)) 的 k_j 次序统计量，k_j=⌈(n_j+1)(1−α)⌉，k_j>n_j 时 q=+∞。
(i) 在 cal/test iid、预测器固定的 split-conformal 条件下，P(|e_J|≤q_{S(J)})≥1−α；有限宽度当且仅当 n_J ≥ (1−α)/α，且等号处覆盖率恰为 1−α。
(ii) 设 hit rate h=P(J(X)=argmax_j Y_j)，则 P(QoI covered) ≥ h−α；h=1 时给出 1−α 证书；对任意 h 存在分布使 QoI 覆盖为 0 而 (i) 仍成立。
(iii) 有限样本风险：v2 的 capped 规则在 n_j<(1−α)/α 时覆盖率 n_j/(n_j+1)<1−α（见 §3.4）。
(iv) selection shift：cal/test 分布漂移破坏层内 exchangeability；pooled q_j 还需 index invariance。实测：cal/test 同分布分层覆盖率 0.9015（名义 0.90），用 pooled q_j 仅 0.80165；cal 未漂移、test 漂移时 0.86669，而用漂移后分布重新校准回到 0.89746。

**证据**：s04_localindex_propD.py → propD_validity.csv、propD_selection.csv、propD_feasibility.csv。

### 4.5 归档真实预测上的经验复核（第二实现，非 v2 头号数字）

s05_empirical_archive.py → results/emp_psi_archive.csv、emp_darcy_archive.csv、emp_pathwise_checks.json。这些 npz 是 v2 Appendix A 的第二实现（psi：20,000 cal / 10,000 test，m=13；Darcy：2,000/2,000，m=1024），用于检验理论而非提供 v3 头号数字。

psi（α=0.05，5 种子）：
- 场层 0.9503–0.9514；p=0.5264–0.6230（均值 0.57944，与 Appendix A 的 57.9% 一致）；C_joint 与 p **逐种子相等**（差 0.0000）；A=min_j 上界（如 0.5289=0.5289）；B=0.0025–0.0322；p=A−B 逐一成立。
- 对照：精确独立值 0.71955、(1−α)^m=0.51334；p 低于理想值（异尺度 q_pool<q_argmax），但高于联合覆盖。
- hit rate 1.000；本地分层规则 pointwise=qoi=0.9519–0.9549（≥0.95 场层名义，可认证）；p 曲线反推 κ=9.315–11.579（均值 10.76），α*=9.06e−3–1.12e−2。
- 校准集 C_joint=0.5778，与测试 C_joint=0.5794 一致（0.16 pp），说明 C_joint 可作可计算的 lower certificate。

Darcy（α=0.05，5 种子）：
- 场层 0.9501–0.9515；p=0.8965–0.9060（均值 0.8999）；C_joint=0.7080–0.7150（均值 0.7107）；A=0.9180–0.9295；B=0.0205–0.0235；min_j 上界=0.9540–0.9560。
- hit rate 0.2150–0.2345；即使 J 正确，P(QoI)≥h−α=0.115–0.135（无实用证书）。
- 本地分层：平均每层 1.95 样本，空 stratum 636–647/1024，n_j≥19 的仅 0.8%–1.5%，90% 测试样本落进无限区间（覆盖率≈0.99 但宽度无限 → 空洞）；v2 报的 0.9531 实为 pooled site-wise q 的经验 functional 覆盖（本文复算均值 0.9531，与 v2 Table S2 一致），不是 Prop.2 的证书。
- 路径级包含违反数 = 0（含真实预测）。

---

## 5. 对 v2 需删除/改写的具体句子清单（英文原句 → 建议改写）

| # | v2 原句（位置） | 判定 | v3 建议（可直接用） |
|---|---|---|---|
| 1 | "In the ideal case Δ_j=0 for all j and independent entries with common coverage 1−α, the propagated coverage reduces to (1−α)^m [29]." (§2.2, L123) | 删除 | "In the ideal case Δ_j=0 for all j, with independent and symmetric residuals and P(|e_j|≤q)=1−α per entry, the propagated coverage is exactly (1−α/2)^m−(α/2)^m, whereas (1−α)^m is the probability that all m entries are covered at once." |
| 2 | "If the m entries were independent, tied in predicted value and equal in residual scale, the maximum would be covered with probability (1−α)^m [29], so reaching a functional level 1−α_Q would require (1−α)^m at least 1−α_Q." (§2.3, L147) | 删除 | "If the m entries were independent, tied in predicted value and equal in residual scale, the maximum would be covered with probability p(α,m)=(1−α/2)^m−(α/2)^m, so reaching a functional level 1−α_Q requires the solution of p(α*,m)=1−α_Q. The joint coverage (1−α)^m is a different and smaller event." |
| 3 | "Kappa is the effective count only in the reference case." (§2.3, L147) | 改写 | "The exponent is a field-level tightening exponent. Its ideal independent value is κ_ideal(m,α_Q)=6.4736 for m=13 and α_Q=0.10, and it is approximately m/2 rather than m." |
| 4 | "It equals the number of units that would have to be covered jointly only in the ideal independent, equal-scale case of Section 2.3." (§4.4, L299) | 删除 | "Its ideal independent reference is κ_ideal=6.4736 for m=13 and α_Q=0.10; the measured 11.31 is 1.75 times this reference." |
| 5 | "The first-order approximation α_Q/α* gives 10.75, within about 5% of κ, so the two routes to the same exponent agree." (§4.4, L299) | 删除 | "Replacing ln(1−x) by −x gives α_Q/α*=10.75, which differs from κ by 5% because it is a first-order expansion of the same definition." |
| 6 | "so no seed sits in the regime where the effective count would collapse towards a single unit." (§4.4, L299) | 改写 | "so every seed requires at least 1.6 times the tightening of the ideal independent reference 6.4736." |
| 7 | "The count can be checked inside a seed without using the crossing at all." (§4.4, L302) | 改写 | "The exponent can be checked inside a seed without using the crossing at all." |
| 8 | "Its value near 11 on an axis of 13 steps records how far the pooled field quantile has to be tightened..." (§4.4, L312) | 改写 | "Its value 11.3 against the ideal reference 6.4736 for m=13 records how far the pooled field quantile has to be tightened..." |
| 9 | "If (1−α)^m ≤ p(α) ≤ 1−α on the tested range, then 1 ≤ κ ≤ m." + proof (§B.3, L540-543) | 整段删除 | 替换为 v3 Proposition C（theory_section.tex §2.4）：0<κ≤U(m,α_Q)=ln(1−α_Q)/ln(1−α_Q/m)；κ 可 <1 或 >m；条件性下界 L(α_Q)=ln(1−α_Q)/ln(1−2α_Q)。 |
| 10 | Prop.4 整条 (§B.4, L551) | 降级 | 改为 Remark "A heuristic extreme-value reading"，明确 EEC 为高阈值渐近近似、不作计算依据，并补齐 Gauss 场假设。 |
| 11 | "Let k_j = min(⌈(n_j+1)(1−α)⌉, n_j) ... with q=+∞ if n_j=0" (§B.2, L529) | 修正 | "Let k_j=⌈(n_j+1)(1−α)⌉, let q_{S(j)} be the k_j-th order statistic when k_j≤n_j and q_{S(j)}=+∞ otherwise. Finite width requires n_j≥(1−α)/α." |
| 12 | "then P(|e_J|≤q_S(J))≥1−α. ... Proposition 1 converts this residual guarantee into max-QoI coverage only on samples where the predicted maximiser is also the true maximiser" (§B.2, L529-532) | 重写 | "The rule certifies the pointwise residual event P(|e_J|≤q_{S(J)})≥1−α. For the functional, let h=P(J(X)=argmax_j Y_j). Then P(QoI covered)≥h−α; the certification is 1−α only when h=1." |
| 13 | "Using the site-wise half-width at the predicted maximiser restores 0.9522 to 0.9553 coverage across all five cases." (§4.9, L407) | 改写 | "Using the site-wise half-width at the predicted maximiser gives 0.952 to 0.955 coverage across the five loading axes, at or above the 95% field level. On Darcy the hit rate is 0.22, so the same number is an empirical diagnostic rather than a certificate." |
| 14 | "the local-index result is empirical conservatism rather than a certified max-coverage guarantee on that field" (§B.2, L535) | 改写 | "On Darcy the local-index number 0.9531 is an empirical functional-coverage diagnostic computed with the pooled site-wise quantile; it is not a finite-sample certificate." |
| 15 | "the exponent reduces to a count of independent units only in the ideal equal-scale case" (Conclusion, L500) | 改写 | "the exponent has a closed ideal independent reference κ_ideal(m,α_Q)≈m/2, and the measured value is reported as a multiple of that reference." |
| 16 | "Proposition 3 bounds κ under stated ordering assumptions" (§2.3, L150) | 改写 | "Proposition C bounds κ under the stated assumptions." |
| 17 | "Pooling the two axes into one amplification factor would average an identifiable count against an unidentifiable one" (§4.4, L315) | 改写 | "Pooling the two axes into one amplification factor would average an identifiable exponent against an unidentifiable one." |
| 18 | "These two limits are both contained in the same expression, and neither follows from dependence alone." (§2.2, L123) | 改写 | "Both limits are corollaries of the two-sided bound in Proposition A: the single-entry ceiling depends only on marginals and tilt, while dependence enters the joint terms." |
| 19 | 附录 B 全部 **Proposition ...** 标记（L521/529/540/551） | 格式化 | 改为 \textbf{...} 或 amsthm 环境（v3 手写 tex 已避开该问题）。 |
| 20 | §4.6 "The calculation below ... κ=ln p/ln(1−α) at a field level of 0.05 defines the exponent. Solving (1−α*)^κ = 1−α_Q gives the crossing the test set should show." (L380) | 加条件 | "Under a local power-law fit p(α)≈(1−α)^κ near α=0.05, the calibration-only estimate gives the crossing ... The 30/30 agreement is an empirical transfer check over these cases, not a confidence statement for a new application." |

---

## 6. 对 brief 的反馈（先标注，勿擅自改口径）

1. **P1 全部核实**，数值一致：m=13, α=0.05 → (1−α)^m=0.5133、精确 p=0.7195；κ_ideal=6.4736、α*=0.01614。补充新数值：κ_ideal(49)=24.4736、κ_ideal(196)=97.9737、κ_ideal(784)=391.9737；渐近 κ_ideal=m/2−|ln(1−α_Q)|/4+O(1/m)。
2. **P2 的界成立但不够锐**：建议 v3 采用三段 sandwich C_joint ≤ p ≤ P(∩_j{e_j≤q+Δ_j}) ≤ min_j P(e_j−Δ_j≤q)。中间项才是 psi 欠覆盖的控制项；只写 min_j 上界时，psi 的实测 p=0.526–0.623 与 min 上界 0.529–0.655 几乎相等（单条目主导），而 Darcy 的 p=0.900 与 min 上界 0.955 之间差距大（多条目联合），两种机制都由中间项统一。brief 中"未受保护的条目（含 j*）的上尾尺度决定缺口符号"应补充"以及未屏蔽竞争条目的联合上尾"。
3. **P3/P4 属数据/协议，不在本报告范围**（未复核），但 §4.5 用归档第二实现独立复算出 psi p=0.579、hit=1.000、κ=10.76 与 Appendix A 一致。
4. **新错误（brief 未列）**：(a) Prop.2 capped quantile 在 n_j<(1−α)/α 时破坏 1−α；(b) Prop.2 认证的是点态残差而非 QoI，必须引入 hit rate；(c) v2 PDF 中 Appendix B 的 markdown 星号残留。建议 lead 把这三条并入 v3 修改清单。
5. **audit 报告有一处误判**：其 §5.1 称 "Prop.3 的 1≤κ≤m 仍可作宽松条件界"，不成立（假设不普适、两端有反例）。其余算术复核正确。

---

## 7. 未解决问题与风险

- **Prop A 的总体口径**：报告与理论节均用总体量（(1/m)Σ_j P(|e_j|≤q)=1−α）。有限样本 pooled split-conformal 只保证场层平均覆盖的期望 ≥1−α，故 1−mα 与 min 上界是近似的；对 n_cal·m=260,000 的主算例误差在第三位小数（s02 有限样本：场边际 0.95011 vs 0.95）。若审稿人要求严格有限样本版，需再写一层条件概率论证，本报告未展开。
- **Proposition D 的 h 估计**：h 需用测试预测与真值估计（部署时无真值），论文中只能报校准集上的 estimated hit rate；严格证书要求 h=1 的结构条件（如单调序列+argmax 恒在末步），psi 轴实测满足但需在正文写成"在该轴上成立"的条件，而不是普适结论。
- **Darcy 0.9531 的定义**：本文复算确认它等于 pooled site-wise q 下的 functional 覆盖均值；但它不是任何 Proposition 的证书，正文措辞必须改。
- **MC 精度**：s03 用 200,000 样本 + 500 点 α 网格 + log-log 插值估计 κ，与解析值差约 0.8%（6.5266 vs 6.4736）。因此 κ 的 MC 数字只用于验证不等式与数量级关系，报告精确数值一律取 s02 的解析解。
- **theory_section.tex 引用键**：使用了 moore2009interval、adler2007random、cheng2024eec、slepian1962barrier、leadbetter1983extremes（均为 v2 已有 key）；未引入新文献。v3 若新增文献需 benchmark-verifier 核实后替换。
- **theory_section.tex 位置**：假定为 v3 §2（在四个覆盖准则定义之后）。若 lead 的结构把定义并入 §2.1，需要把本文件的第一段定义去重。

---

## 8. 交付物清单

| 文件 | 说明 |
|---|---|
| 05_manuscript/v3/theory_section.tex | 可进稿英文理论节（§2），约 3,500 词含证明（其中证明约 1,000 词），LaTeX 编译通过（0 error、0 overfull） |
| 05_manuscript/audit_v3/theory_verification.md | 本报告 |
| 05_manuscript/audit_v3/theory/s01_bounds_propA.py | Proposition A MC（19 设计、路径级检查） |
| 05_manuscript/audit_v3/theory/s02_ideal_propB.py | Proposition B 精确公式、κ_ideal、m_eff、有限样本 |
| 05_manuscript/audit_v3/theory/s03_kappa_propC.py | Proposition C 上下界与反例 |
| 05_manuscript/audit_v3/theory/s04_localindex_propD.py | Proposition D 认证、selection、可行性 |
| 05_manuscript/audit_v3/theory/s05_empirical_archive.py | 归档第二实现预测上的经验复核 |
| 05_manuscript/audit_v3/theory/results/*.csv, *.json | 全部数值证据（16 个文件） |
| 05_manuscript/audit_v3/theory/test_theory_section.tex/.pdf/.log | 编译测试（不改 v3 目录内容） |

---

## 9. 复现命令（Windows，Python 3.11）

    cd D:\Paper\FEM\05_manuscript\audit_v3\theory
    & 'C:\Program Files\Python311\python.exe' s01_bounds_propA.py
    & 'C:\Program Files\Python311\python.exe' s02_ideal_propB.py
    & 'C:\Program Files\Python311\python.exe' s03_kappa_propC.py
    & 'C:\Program Files\Python311\python.exe' s04_localindex_propD.py
    & 'C:\Program Files\Python311\python.exe' s05_empirical_archive.py
    & pdflatex -interaction=nonstopmode -halt-on-error test_theory_section.tex

固定随机种子：五个脚本均为 numpy.random.default_rng(20261201)。s02 的 MC 与 s05 的归档复算在写作期间各跑两次，数值逐位一致。
