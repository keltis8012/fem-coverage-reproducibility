# v2 → v3 修订说明（Revision Log）

版本 v1.0 ｜ 2026-12-01 ｜ 修订执行：lead + 6 个专业代理（理论核验、数字复核、标杆核验、架构实验、认证实验、工程算例、全文校对、独立验证）

---

## 0. 一句话

v3 不是 v2 的润色版，而是一次**结构性重做**：修正了 v2 最严重的理论错误（把 (1-alpha)^m 当作最大值覆盖的精确值），
把"测量+规范"升级为"双侧普适界 + 理想参照 + 校准集诊断 + 认证规则 + 决策代价"的完整链条，
新增 5 架构族、3 分辨率、真实 FE 带孔板决策算例、分层 local-index 认证、test-point bootstrap 与 κ 可辨识性判据，
参考文献从 36 条扩到 115 条（全部核实），并给出可复现包与一致性检查器。

## 1. 修订依据

1. 外部审计报告 comprehensive_peer_benchmark_evaluation.md（39/60, Major Revision）；
2. 我方对审计的独立核验（见 audit_v3/AUDIT_REVIEW.md）：确认其主判定，但修正其 4 处事实/表述错误，并补充 6 类它未发现的系统性问题；
3. 理论核验（audit_v3/theory_verification.md）：逐条审计 v2 的 Prop.1–4；
4. 数字复核（audit_v3/numbers_verification.md）：183 条 claims，148 PASS / 17 PARTIAL / 18 FAIL；
5. 标杆核验与文献库（audit_v3/benchmark_verification.md、v3/refs_verified.md）。

## 2. 结构对比

| 维度 | v2 | v3 | 依据 |
|---|---|---|---|
| 正文词数 | 约 11.5k | 约 11.5k（§1 压缩 + Related Work 扩充） | CMAME 10–14k |
| 图 | 10 | 14 | 标杆中位 15 |
| 主表 | 4 | 8（criteria / ideal / main / arch / local / external / decision / diagnostic / checklist / uncertainty 中取 8 入正文） | 标杆中位 4，v3 以证据量取上限 |
| 参考文献 | 36 | 115（全部经 Crossref/arXiv 核实） | 标杆区间 58–134，中位 74–81 |
| 章节 | 6 + 2 附录 | 6 + 2 附录（§2 理论重写，§4 扩到 12 小节） | |
| 实验规模 | 1 架构 × 2 目标 × 5 种子 × 7 α | 5 架构 × 2 目标 + 3 分辨率 + 4 外部轴 + FE 算例 × 5 种子 × 7 α；约 100 次训练 | 标杆规模下限 |

## 3. 理论修订（最核心）

| v2 | 问题 | v3 |
|---|---|---|
| §2.2/§2.3：独立等尺度时传播覆盖 = (1−α)^m | **错**。精确值 = (1−α/2)^m − (α/2)^m；m=13,α=.05 时 0.7195 vs 0.5133 | §2.3 Prop.B 给出精确公式与联合覆盖关系；Table 2 给出 m=13/49/196/784 的 α*_ideal 与 κ_ideal |
| κ 解释为"有效独立单元数" | **错**（公式错 + psi 轴结构不支持：max 恒在末列，仅 1 个支配条目） | κ 重定义为"场层收紧指数"；Prop.C 给出普适上界 U(m,α_Q)、下界 L(α_Q)、可 >m/<1 的构造；以 κ/κ_ideal 作为可比较量 |
| Prop.3：1 ≤ κ ≤ m | 两端均不成立 | Prop.C 全面替换（含稀疏单侧构造 κ=13.49、shielded 构造 κ=0.041、κ 与 m 无关的构造） |
| Prop.2：capped quantile + "certified" | capped quantile 在 n_j<(1−α)/α 时覆盖率仅 n_j/(n_j+1)；且只认证点态残差 | §2.6 Prop.D：q=+∞ 的正确形式、可分层性条件 n_j ≥ (1−α)/α、QoI 的 hit-rate 界 P ≥ h − α |
| §2.2 只有"联合覆盖是充分条件"的定性陈述 | 缺上界 | §2.2 Prop.A 双侧普适界 C_joint ≤ p ≤ P(∩{e_j≤q+Δ_j}) ≤ min_j P(e_j≤q+Δ_j)，不依赖独立性；含分离极限 p=P(|e_j*|≤q) |
| 无"平均覆盖 ≠ 逐条覆盖"的形式化 | 缺 | §2.1 明确 pooled 规则只控制平均条目覆盖；§2.2 推论 A.1/A.2 给出并集下界与最差条目上界 |

## 4. 实验修订

| 编号 | 新增内容 | 规模 | 解决 |
|---|---|---|---|
| E1 | 架构族：MLP / CNN / U-Net / FNO2d / DeepONet，充分训练（早停、≤300 epoch） | 5 架构 × 2 目标 × 5 种子 | 审稿人"10-epoch 欠训练伪影"质疑 |
| E2 | 场分辨率：784 / 196 / 49 | 2 架构 × 3 分辨率 × 5 种子 | κ 是否为维度计数 |
| E1b | 外部算例在 v3 协议下重跑：Darcy + confined/equibiaxial/shear | 4 case × 5 种子 | v2 外部算例协议不一致（hidden 512/60 epoch/6k-2k-2k） |
| E3 | 分层 local-index 认证 + 可分层性判据 + selection shift 量化 | 3 分辨率 × 2 cal 规模 × 5 种子 | 审计"理想包"中的 certified local-index |
| E4 | 真实 FE 带孔板安全系数决策算例（自建数据集） | 6000 FE 样本 + CNN/U-Net × 5 种子 | 把 coverage 翻译成决策代价 |
| E6 | test-point bootstrap + 两比例检验 + κ 的 CI 与可辨识性判据 | 全部 case | 审计 §7 的统计缺口 |
| E7 | calibration-only 诊断（从校准集+无标签预测预测覆盖曲线与交点） | 全部 case | 把机制变成可用工具（新贡献） |

## 5. 统计与措辞修订（对应 numbers-verifier 的 18 条 FAIL）

| 编号 | v2 问题 | v3 处理 |
|---|---|---|
| S1 | 切分随训练种子重抽，正文称"never redrawn" | 固定 split seed=0，只变模型种子；附录明确写出 |
| S2 | 场层 q/同时覆盖按 1568（双通道）算，正文写 m=784 | v3 主算例只用 dispY 单通道（m=784），E1 代码与正文一致 |
| S3 | "cross-seed corr 0.43–0.84 on loading axes" | 按实际值分别报告（loading 0.43–0.45，Darcy 0.84） |
| S4 | consistency checker 实际只校验 seed-0 值 | v3 一致性检查器从归档预测重算**全部**报告数字（含 5 种子表），并给出非零退出 |
| S5 | confined/shear 步数标注错误（11 写成 13） | 按数据实际步数标注（11/13/11） |
| S6 | "two differ on 77.7% of Darcy cases" | 改为"预测 maximiser 在 77.7% 的 Darcy 测试样本上不是真实 maximiser" |
| S7 | U-Net κ 聚合口径与 MLP 不一致 | 统一为逐 seed κ 的均值（或统一为 κ(mean α*)），并在表注声明 |
| S8 | "restores target-level coverage" 实为过覆盖 | 改为 "at or above the target"，并给出实测过覆盖幅度 |
| S9 | mean 行 Verdict "over-covers" 会误导 | 改为 "width only; no transmission content" |
| S10 | 两数量级比值是下界 | 明确写"下界"并说明 QoI 交点落在网格外 |
| S11 | Darcey gap −0.3 pp 低于分辨率 | 只报符号与插值交点，幅度标注不可分辨 |
| S12 | 仓库 URL/DOI 占位符 | 填真实 GitHub URL + commit/tag |

## 6. 可复现性修订

- 固定随机流：split seed / model seed / bootstrap seed 三个独立种子，全部写入 runs json；
- 每次训练保存每样本预测（mu_cal/mu_test），后处理不重训；
- 两个独立实现：v3 主实现 + 独立分析实现（lead 的 diag_and_bound.py 与 exp 组脚本互校）；
- 一致性检查器 code/verify/consistency_check.py：从归档预测重算正文每个汇总数字，非零退出；
- 公开仓库更新（GitHub commit + tag v3.0），数据/代码/图表/审计全部入包；
- 计算环境与版本：AutoDL RTX 5090（torch 2.8.0+cu128, Python 3.12），本地 Windows Python 3.11（torch 2.5.1+cu121）。

## 7. 图表修订

- 新增：架构族图、分辨率图、local-index 认证图、FE 决策图、诊断图、机制图（残差尺度剖面 + 界紧度）；
- 重画：全部主图在 v3 新预测上重算，统一风格（字体、配色、panel 标注、图注含 verdict）；
- 图注统一含：n、α、种子口径、band 含义、关键数值；
- 每个 Results 小节恰好一个 exhibit（v2 的 Fig 9/10 冲突已消除）。

## 8. 叙事修订

- §1 压缩到约 900 词 + Related Work 约 450 词 + 贡献约 600 词（v2 的 1432 词单段拆为三小节）；
- §5 Discussion 重写为"三分支判据 + 诊断 + 与两条最近工作的分工 + 限制"；
- §6 Conclusion 去重（v2 三次重复数字）；
- 全部 Results 小节使用结论式小标题；
- 删除 v2 的元话语与自我评价，保留"不递刀"式的限制表述。

## 9. 与审计建议的对应

| 审计建议 | v3 状态 |
|---|---|
| 最小包：修理论、填 URL、固定随机流、补模型敏感性、Prop.2 边界前移、压缩 Intro/Conclusion、统计加固 | 全部完成 |
| 理想包：现代算子、Darcy 10k、certified local-index、bootstrap κ 判据、FE 决策算例、分辨率敏感性 | 全部完成（Darcy 用 5 折 10k + E1b 新协议；local-index 在 64/256 站点可认证，1024 站点给出边界） |
| 审计未提 | v3 额外：双侧普适界、κ_ideal 参照系、calibration-only 诊断、115 条核实文献、8 主表 14 图 |

## 10. 未完成与风险

- Zenodo DOI 未 mint（无凭据）；以 GitHub 仓库 + tag + commit hash 作为归档，数据可得性声明如实写明；
- E1/E2/E1b/E3-v3/E4 的最终数值以冻结时的归档 CSV 为准（本文件表格在数值冻结后更新）；
- 3D 与非线性材料未覆盖（限制已在 §5 写明）；
- 分层 local-index 在 1024 站点不可认证，这是方法的边界而非缺陷，正文已如实呈现。

## 11. 文件与复现

- 主稿：05_manuscript/v3/manuscript.tex（+ manuscript_bib.tex, numbers.tex, tables/, figs/）
- 补充材料：05_manuscript/v3/supplement.tex
- 实验：04_prototype/v3_experiments/{E1_arch,E2_resolution,E1b_ext,E3_localindex,E4_fe_case,E6_stats}/
- 审计：05_manuscript/audit_v3/{AUDIT_REVIEW.md, theory_verification.md, numbers_verification.md, benchmark_verification.md, independent_verification.md, consistency_report.md}
- 复现：见 v3/README.md 与仓库 REPRODUCE.md
