# 数值核验报告 · paper_draft.md

- 核验对象：`D:/Paper/FEM/05_manuscript/paper_draft.md`（2026-11-26 版本）
- 事实源：`FACTS.md`（**不被信任**，仅作对照；发现其 §1 有一处与原始数据冲突，见 §5 第 1 条）
- 唯一真值：`04_prototype/results/w6_seed{0..4}.csv`（5 种子原始行）
- `w6_seeds.csv` / `w6_final.csv` / `w6_smoke.csv` 只当作**待核对的声明**，不作为真值
- 复算脚本：`audit/verify_numbers.py`（可重跑，只读，不写任何数据文件）
- 未修改 `paper_draft.md`、`FACTS.md` 或任何 CSV

来源缩写：`S0..S4`=`w6_seed0..4.csv`；`SD`=`w6_seeds.csv`；`F0`=`w6_final.csv`；`SM`=`w6_smoke.csv`；`META`=`w6_smoke_meta.json`+`w6_seed4_meta.json`；`GP`=`run_gp.log`；`DP`=`code/data.py`

---

# 0. 结论

**PASS 116 / FAIL 11 / 无法核验 8（合计 135 条）**

核心结果（55.3%、90.2%、+34.9 pp、8.7 pp、99.1%、5.4×、0.60×、κ=11.3、α\*=9.3e-3、全部宽度比）**逐条复算一致，无一处数值篡改**。11 处 FAIL 中，8 处是表述/口径/自洽问题（数量级无害），3 处是能改变读者判断的实质问题：

1. §4.4「dispY 覆盖从不低于 0.984」——**假**。真实下界 0.9659（seed 1, α=0.08）；α=0.06 时 0.9789。`FACTS.md` 同一句原地也错，**已于 `FACTS.md:22` 改为「≥0.966（最低：seed 1, α=0.08）」并新增 §7 核验口径表**。
2. §4.7 成本表把 MLP 写成「100 epochs (50k samples)」，与 §3.3 的 10 epochs / 40k 拟合样本直接矛盾；由此推出的「60–80×」与其自身时刻也对不上（71–86×）。
3. §3.5 的 α 网格漏了 0.06，只有 6 档，与 §4.1「7 levels」、§4.2 七行表、META 记录冲突。

---

# 1. 数值断言逐条核验表

| # | 稿件位置 | 稿件值 | 重算值 | 来源（文件:列:筛选） | 判定 | 备注 |
|---|---|---|---|---|---|---|
| 1 | Abstract 标题（**旧稿，已被 `parts/title_abstract.md` 取代，勿再核**） | 212 words | **224 words** | paper_draft.md 摘要正文，空白分词 | **FAIL** | 差 12 词；新版见 §6.4（213 词，复算通过） |
| 2 | Abstract | 20,000 and 10,000 points | 20000 / 10000 | META:n_cal, n_heldout | PASS | fit 40k 未在摘要出现（可接受） |
| 3 | Abstract | five training seeds | 5 | S0..S4 | PASS | |
| 4 | Abstract | 55.3% | 55.324 | S0..S4:cov_qoi_propagated:psi,max,α=0.05 均值 | PASS | |
| 5 | Abstract | 90.2% | 90.182 | 同组:cov_qoi_direct | PASS | |
| 6 | Abstract | 34.9-point deficit | 34.858 | 100×(direct−prop)，逐种子后取均值 | PASS | |
| 7 | Abstract | s.d. 2.0 | 2.035 | 逐种子 gap 的样本 s.d.（n=5） | PASS | |
| 8 | Abstract | 8.7 points | 8.732 | dispY,max,α=0.05，−gap 均值 | PASS | |
| 9 | Abstract | 99.1% field level | 99.070% | 1−mean(α\*) | PASS | |
| 10 | Abstract | 5.4-fold | 5.376 | 0.05/mean(α\*) | PASS | |
| 11 | Abstract | 0.60x | 0.60012 | width_qoi/(2·q_qoi_direct)，psi,max,α=0.05 | PASS | |
| 12 | Abstract | two orders of magnitude | 2.11 个数量级 | log10(0.08/6.25e-4) | PASS | 比值 128×，勉强「more than two」 |
| 13 | Highlight 1 | 95% / 55.3% / target 90% | 0.05 / 0.55324 / 0.90 | 同上 | PASS | |
| 14 | Highlight 2 | 8.7 points | 8.732 | 同 #8 | PASS | |
| 15 | Highlight 3 | 99.1% / 5.4-fold | 99.070% / 5.376 | 同 #9,#10 | PASS | |
| 16 | Highlight 4 | 40% narrower | 39.99% | 1−0.60012 | PASS | |
| 17 | Highlight 5 | two orders | 2.11 | 同 #12 | PASS | |
| 18 | Highlights 标题 | 均 ≤85 字符 | 69/64/69/76/66 | 逐条 len() | PASS | 最长 76 |
| 19 | §1 P5 | 55.3% | 55.324 | 同 #4 | PASS | |
| 20 | §1 P5 | 98.7% | 98.696 | dispY,max,α=0.05 prop 均值 | PASS | |
| 21 | §1 P5 | 90% | 0.90 | 设计常数 α_Q | PASS | |
| 22 | §1 P5 | 99.1% | 99.070% | 同 #9 | PASS | |
| 23 | §1 P5 | 5.4-fold | 5.376 | 同 #10 | PASS | |
| 24 | §1 P5 | 1.8（下界） | 1.772 | dispY,max@0.05 宽度比 | PASS | 区间不含 ψ,max@0.05 的 0.600（该值随后单独讨论，处理正确） |
| 25 | §1 P5 | 7.7（上界） | 7.733 | dispY,max@1e-4 | PASS | |
| 26 | §1 P5 | 3.0（下界） | 3.009 | dispY,mean@0.05 | PASS | |
| 27 | §1 P5 | 14.7（上界） | 14.729 | ψ,mean@1e-4 | PASS | |
| 28 | §1 P5 | 40% narrower | 39.99% | 同 #16 | PASS | |
| 29 | §1 P5 | 55.3% | 55.324 | 同 #4 | PASS | |
| 30 | §2.1 | m = 13 | 13 | S0:qoi_mask_n:psi | PASS | |
| 31 | §2.1 / §3.1 | m = 784 | 784 | S0:qoi_mask_n:dispY | PASS | 28×28=784 自洽 |
| 32 | §3.1 | 60,000 training | 60000 | DP:9-11 注释；META 40k+20k | PASS | 语料事实，非结果 CSV 列 |
| 33 | §3.1 | 10,000 test | 10000 | META:n_heldout | PASS | |
| 34 | §3.1 | 28 × 28 | 784 | DP:103 `g=round(sqrt(784))=28` | PASS | |
| 35 | §3.1 | 2×28×28, one channel, m=784 | 784 | 同 #31 | PASS | |
| 36 | §3.1 | 13-step series | 13 | META:psi note「加载步轴 13」 | PASS | |
| 37 | §3.1 / §2.1 | psi **and reaction force** | 仅 psi 进结果 | S0..S4:dataset ∈ {psi, dispY} | **FAIL** | 全部表/CSV 无 rxnforce 行；若两者连用 m≠13 |
| 38 | §3.2 | with seed 0 | seed=0 | META:seed | PASS | |
| 39 | §3.2 | 40,000 / 20,000 | 40000 / 20000 | META:n_fit, n_cal | PASS | |
| 40 | §3.2 / §4.1 | ±0.6 pp | 0.588 pp | 1.96·√(0.9·0.1/1e4) | PASS | |
| 41 | §3.2 / §4.3 | 13,500 samples/group | 13,495 | 两比例检验，α=0.05，power 0.8 | PASS | 三位有效数字一致 |
| 42 | §3.3 | 10 epochs | 10 | META:epochs；run_w6.log `ep10/10` | PASS | 与 §4.7「100」矛盾，见 #124 |
| 43 | §3.3 | five seeds for every comparison | 5 | S0..S4 各 28 行 | PASS | |
| 44 | §3.3 | 所有覆盖率均为种子均值±s.d. | 三处为单种子 | §4.2 表、§4.6「0.978」「6e-4」无 s.d. | **FAIL** | 与 §4.2/§4.6 自相矛盾，见 #64-#65、#114-#115 |
| 45 | §3.3 | 784→256→256→m | — | 结果 CSV 无网络结构列 | 无法核验 | 需 code 或日志确认 |
| 46 | §3.3 | dropout 0.1 | — | 同上 | 无法核验 | |
| 47 | §3.3 | lr 1e-3 | — | 同上 | 无法核验 | |
| 48 | §3.3 | batch 128 | — | 同上（`seed_replication.md` 记 `--batch 128`） | 无法核验 | 内部文档可作弱证据 |
| 49 | §3.4 / §4.1 | α_Q = 0.10 | 0.1 | META:alpha_q | PASS | |
| 50 | §3.4 | 20,000 calibration | 20000 | META:n_cal | PASS | |
| 51 | §3.4 | k = ceil((n+1)(1−α)) | — | 属实现细节 | 无法核验 | 需 code |
| 52 | §3.5 | α ∈ {0.08, 0.05, 0.01, 1e-3, 5e-4, 1e-4}（6 档） | **7 档，含 0.06** | META:alphas = [.08,.06,.05,.01,.001,.0005,.0001] | **FAIL** | 漏 0.06；与 §4.1「7 levels」矛盾 |
| 53 | §3.5 | α≤1e-3 时 ≤0.2 pp | 0.019 pp | S0..S4:marginal_cov_after_calib:α∈{1e-3,5e-4,1e-4} | PASS | |
| 54 | §3.6 | asserts five consistency checks | 5 类 / 8 条 assert | `code/w6_finalize.py` die() 调用 | PASS | 类别数 5 成立 |
| 55 | §4.1 表 | fit 40k / cal 20k / test 10k | 40000/20000/10000 | META | PASS | |
| 56 | §4.1 表 | α_Q = 0.10 (90%) | 0.1 | META | PASS | |
| 57 | §4.1 表 | 5 independent trainings | 5 | S0..S4 | PASS | |
| 58 | §4.1 表 | α = 0.05 (95%) | 0.05 | 表头 | PASS | |
| 59 | §4.1 表 | grid over 7 levels | 7 | META:alphas | PASS | 与 #52 冲突，以本条为准 |
| 60 | §4.1 表 | n = 10,000 per cell | 10000 | META | PASS | |
| 61 | §4.1 表 | ±0.6 pp | 0.588 pp | 同 #40 | PASS | |
| 62 | §4.1 | differences < 1 pp unresolved | 1.18 pp = 2×CI | 派生 | PASS | 「about 1 pp」成立 |
| 63 | §4.2 | seven levels, nominal 0.92–0.9999 | 7 档 | META:alphas | PASS | |
| 64 | §4.2 表 psi 行 | 0.9202/0.9405/0.9503/0.9903/0.9991/0.9996/0.9999 | 同（seed0）/ 5 种子均值 0.9203/0.9403/0.9502/0.9903/0.9991/0.9995/0.9999 | S0 / S0..S4 | PASS（注） | 表值是 **seed 0**，未标注；与 #44 冲突 |
| 65 | §4.2 表 dispY 行 | 0.9223/0.9421/0.9519/0.9908/0.9992/0.9996/0.9999 | 同（seed0）/ 5 种子均值 0.9223/0.9420/0.9518/0.9907/0.9991/0.9996/0.9999 | S0 / S0..S4 | PASS（注） | 同上 |
| 66 | §4.2 | worst case 0.23 pp | 0.228 pp（seed0）/ **0.278 pp（全种子）** | \|emp−nominal\|×100 | PASS（注） | 0.23 只在 seed 0 成立；单句「on both models」未给种子口径 |
| 67 | §4.2 | 0.9502 | 0.950226 | S0..S4:marginal_cov_after_calib:psi,α=0.05 | PASS | 该值实际是 **psi**；未点明模型 |
| 68 | §4.2 | ±0.0008 | 0.000819 | 同上，样本 s.d. | PASS | |
| 69 | §4.2 | one part in a thousand | 8.4e-4 | 0.00082/0.9502 | PASS | |
| 70 | §4.3 表 r1 | prop 0.553 (0.021) | 0.55324 (0.02127) | 同 #4 | PASS | |
| 71 | §4.3 表 r1 | direct 0.902 (0.003) | 0.90182 (0.00255) | 同 #5 | PASS | |
| 72 | §4.3 表 r1 | gap +34.9 (2.0) | +34.858 (2.035) | 同 #6,#7 | PASS | |
| 73 | §4.3 表 r2 | prop 0.987 (0.003) | 0.98696 (0.00288) | dispY,max@0.05 | PASS | |
| 74 | §4.3 表 r2 | direct 0.900 (0.003) | 0.89964 (0.00313) | 同组 direct | PASS | |
| 75 | §4.3 表 r2 | gap −8.7 (0.4) | −8.732 (0.411) | 逐种子 gap | PASS | |
| 76 | §4.3 表 r3 | prop **1.0000** (0.0001) | **0.99994** (0.00009) | ψ,mean@0.05，5 种子 | **FAIL** | 应写 0.9999（附录 A 已写作 0.9999，两处不一致） |
| 77 | §4.3 表 r3 | direct 0.901 (0.003) | 0.90076 (0.0026) | 同组 | PASS | |
| 78 | §4.3 表 r3 | gap −9.9 (0.3) | −9.918 (0.26) | 逐种子 gap | PASS | |
| 79 | §4.3 表 r4 | prop 0.9976 (0.0003) | 0.99756 (0.00027) | dispY,mean@0.05 | PASS | |
| 80 | §4.3 表 r4 | direct 0.903 (0.003) | 0.90320 (0.0025) | 同组 | PASS | 建议印 4 位（见 #81） |
| 81 | §4.3 表 r4 | gap −9.4 (0.2) | −9.436 (0.23) | 逐种子 gap | **FAIL（精度）** | 用表中印刷值互减 0.903−0.9976=−9.46→**−9.5**；只有 4 位小数才得 −9.4 |
| 82 | §4.3 注 | 每个 gap 至少超 0.6 pp 的 14× | 14.85× | min\|gap\|/0.588 | PASS（注） | 若用两比例差的正确 CI（0.63 pp）则为 13.9×，见 §2(4) |
| 83 | §4.3 注 | 四个 direct 相差 0.4 pp | 0.356 pp | 0.9032−0.8996 | PASS | |
| 84 | §4.3 注 | 13,500 per group | 13,495 | 同 #41 | PASS | |
| 85 | §4.3 | 35-point / 9-point | 34.9 / 8.73 | 派生 | PASS | |
| 86 | §4.3 | 40% narrower / width ratio 0.60 | 39.99% / 0.60012 | 同 #11 | PASS | |
| 87 | §4.3 | covers 55.3% | 55.324 | 同 #4 | PASS | |
| 88 | §4.3 | no seed reaches the target | max=0.5808 < 0.90 | S0..S4:psi,max@0.05 | PASS | 5/5 失败 |
| 89 | §4.4 | crosses 0.90 between α=1e-2 and 1e-3 | seed0 ✓；**seed3 交点在 0.05–0.01（α\*=0.01002）** | S3:psi,max,α=0.01 → p=0.9002 | **FAIL** | 5 个种子里 4 个落在该区间；需限定语 |
| 90 | §4.4 | α\* = 9.3e-3 ± 0.5e-3 (s.d.) | 0.00930027 ± 0.00054327 | S0..S4 对数插值后取均值/s.d. | PASS | |
| 91 | §4.4 | κ = 11.3 ± 0.7 | 11.3071 ± 0.6670 | ln(0.9)/ln(1−α\*) 逐种子 | PASS | |
| 92 | §4.4 | all five seeds κ > 10 | 最小 10.4634 | 逐种子 | PASS | |
| 93 | §4.4 | α_Q/α\* 与 κ 相差 5% 内 | 4.91%（对 κ）/ 5.16%（对 10.752） | 10.7524 vs 11.3071 | PASS（弱） | 依赖分母；写「约 5%」更稳 |
| 94 | §4.4 | 99.1% field level | 99.070% | 1−mean(α\*) | PASS | |
| 95 | §4.4 | 5.4-fold reduction in alpha | 5.376 | 0.05/mean(α\*) | PASS | |
| 96 | §4.4 | m_eff 10.4 to 11.4 | 10.378–11.359 | S0:m_eff_at_alpha，p<0.999 | PASS | 端点四舍五入正确 |
| 97 | §4.4 | range ratio 1.09 | 1.09446 | max/min m_eff | PASS | ≤1.3 的可识别性条件满足 |
| 98 | §4.4 | 六个非饱和档，p≥0.999 排除 | 6 档；α=1e-4 p=0.9993 被排除 | S0 | PASS | |
| 99 | §4.4 | 2-SE intervals overlapping | 全部两两重叠 | SE(p)=√(p(1−p)/n)，n=1e4 | PASS | α=1e-3 档 2SE=±2.14，重叠近乎必然（弱检验） |
| 100 | §4.4 | κ lies inside that range | 10.9507 ∈ [10.378, 11.359] | 派生 | PASS | |
| 101 | §4.4 | dispY coverage **never below 0.984** | **0.9659**（seed1, α=0.08）；α≤0.05 时下界 0.9839 | S0..S4:dispY,max,cov_qoi_propagated，全部 7 档 | **FAIL** | 实质错误；「无交点」结论本身仍成立（0.9659 > 0.90） |
| 102 | §4.4 | at any level down to α=1e-4 | 网格 7 档全部覆盖 | META | PASS | |
| 103 | §4.5 表 | 0.60 (0.02) | 0.60012 (0.01838) | 同 #11 | PASS | |
| 104 | §4.5 表 | 2.01 (0.12) | 2.0116 (0.12) | ψ,max@1e-4 | PASS | |
| 105 | §4.5 表 | 1.77 (0.11) | 1.77179 (0.113) | dispY,max@0.05 | PASS | |
| 106 | §4.5 表 | 7.7 (0.6) | 7.7329 (0.57) | dispY,max@1e-4 | PASS | |
| 107 | §4.5 表 | 4.40 (0.29) | 4.40237 (0.286) | ψ,mean@0.05 | PASS | |
| 108 | §4.5 表 | 14.7 (0.7) | 14.7293 (0.67) | ψ,mean@1e-4 | PASS | |
| 109 | §4.5 表 | 3.01 (0.06) | 3.00885 (0.055) | dispY,mean@0.05 | PASS | |
| 110 | §4.5 表 | 13.1 (0.7) | 13.1363 (0.65) | dispY,mean@1e-4 | PASS | |
| 111 | §4.5 | 40% / 55.3% / wrong in every seed | 39.99% / 55.324% / 5/5 | 同 #86,#4 | PASS | |
| 112 | §4.5 | 3 to 15 times too wide | 3.009–14.729 | mean 型四行 | PASS | |
| 113 | §4.6 | differ by more than two orders | 2.11 个数量级（128×） | 0.08 / 6.25e-4 | PASS | 「more than two」勉强成立 |
| 114 | §4.6 表 | QoI at α=0.08 = **0.978** | seed0 0.9784；**5 种子 0.9718（0.9659–0.9784）** | S0..S4:dispY,max,α=0.08 | **FAIL（口径）** | 单种子值置于 5 种子论文的对照表中，且该表无 n/α/seed |
| 115 | §4.6 表 | simultaneous needs α = **6e-4** | seed0 6.25e-4；**5 种子均值 5.42e-4（4.68–6.25e-4）** | 对数插值 cov_simultaneous_allpix=0.90 | PASS（注） | 数值按 1 位有效数字成立；但与 5 种子口径不一致 |
| 116 | §4.6 | 0.553 in both, every seed | 差值恒为 0 | S0..S4:simul−prop，ψ,max | PASS | 单调轴上两定义逐位相等 |
| 117 | §4.7 表 | 4.2 min（MLP） | — | 无该配置的计时日志 | 无法核验 | seed_timings 显示 10 epoch×2 模型共 78–82 s，折 ~40 s/次 |
| 118 | §4.7 表 | 0.033 GB | 0.0324 / 0.0344 GB | META:peak_gpu_GB | PASS | |
| 119 | §4.7 表 | 132 s per iteration | 131.83 s（6 次均值） | GP:per_iter_mean | PASS | |
| 120 | §4.7 表 | 3.61 GB | 3.613 GB | GP:peak_gpu | PASS | |
| 121 | §4.7 表 | 5–6 h extrapolated to 60k | — | 无外推脚本输出 | 无法核验 | 与 SGPR 线性于 n、约 15 iter 的量级自洽 |
| 122 | §4.7 表 | > 6 GB (not run) | — | 无记录 | 无法核验 | 「6 GB device」亦无硬件记录 |
| 123 | §4.7 | costs **60–80×** the neural baseline per fit | **71–86×**（5–6 h / 4.2 min）；0.52×（132 s/iter ÷ 4.2 min） | 表内自值算术 | **FAIL** | 倍数与同表时刻不自洽，且未给「per fit」的迭代数 |
| 124 | §4.7 表 | MLP, **100 epochs (50k samples)** | **10 epochs, 40k samples** | META:epochs=10, n_fit=40000；run_w6.log ep10/10 | **FAIL** | 与 §3.3 直接矛盾；0.033 GB 也是 10 epoch/40k 下测的。按 seed_timings（~4 s/epoch）100 epoch ≈ 6.7 min，与同表 4.2 min 亦不符 |
| 125 | §4.7 | 8k subset | n=8000 | GP:n=8000 | PASS | |
| 126 | §4.7 | PCA-32 | K=32 | GP:K=32 | PASS | |
| 127 | §4.7 | 98.6% variance | 98.55% | GP:「解释方差 98.55%」 | PASS | |
| 128 | §4.7 | 1k inducing | M=1024 | GP:M=1024 | PASS | |
| 129 | App A r1 | 0.5532±0.0213 / 0.9018±0.0025 / +34.86±2.04 / 0.600±0.018 / 2.01±0.12 | 0.55324±0.02127 / 0.90182±0.00255 / +34.858±2.035 / 0.600±0.018 / 2.012±0.12 | S0..S4 | PASS | 5 项全对 |
| 130 | App A r2 | 0.9870±0.0029 / 0.8996±0.0031 / −8.73±0.41 / 1.772±0.113 / 7.73±0.57 | 0.98696±0.00288 / 0.89964±0.00313 / −8.732±0.411 / 1.7718±0.113 / 7.7329±0.57 | S0..S4 | PASS | 5 项全对 |
| 131 | App A r3 | 0.9999±0.0001 / 0.9008±0.0026 / −9.92±0.26 / 4.402±0.286 / 14.73±0.67 | 0.99994±0.00009 / 0.90076±0.0026 / −9.918±0.26 / 4.4024±0.286 / 14.729±0.67 | S0..S4 | PASS | 与 #76 冲突（此处正确） |
| 132 | App A r4 | 0.9976±0.0003 / 0.9032±0.0025 / −9.44±0.23 / 3.009±0.055 / 13.14±0.65 | 0.99756±0.00027 / 0.90320±0.0025 / −9.436±0.23 / 3.0089±0.055 / 13.136±0.65 | S0..S4 | PASS | 此处 4 位小数自洽 |
| 133 | App A | α\* = 0.00930 ± 0.00054 | 0.00930027 ± 0.00054327 | S0..S4 | PASS | |
| 134 | App A | κ = 11.31 ± 0.67 | 11.3071 ± 0.6670 | S0..S4 | PASS | |
| 135 | App A | field cov = 0.9502 ± 0.0008 | 0.950226 ± 0.000819 | S0..S4:psi,α=0.05 | PASS | 同为 psi |

---

# 2. 内部一致性（四类）

**(1) 百分比与小数同源 — 基本通过，1 处不一致**
全部百分比都可由同源小数直接得到：55.3↔0.55324、90.2↔0.90182、34.9↔34.858、8.7↔8.732、40%↔1−0.60012、99.1%↔99.070、5.4↔5.376、0.4 pp↔0.356 pp、13,500↔13,495、0.6 pp↔0.588。
**例外**：同一物理量 ψ|mean 传播覆盖在 §4.3 表写 `1.0000`，在附录 A 写 `0.9999`；真值 0.99994 → 4 位应为 0.9999。两者不是同一数的两种写法，而是不同取整。

**(2) `gap = direct − propagated` 算术 — 原始数据完全自洽，稿件内 1 处不自洽**
- 140 个原始单元格（5 种子 × 4 组 × 7 α）的 `|gap_pp − 100(direct−prop)|` 最大为 **0.0**，说明派生链路无误。
- 稿件内部互减：r1 0.902−0.553=0.349→+34.9 ✓；r2 0.900−0.987=−0.087→−8.7 ✓；r3 0.901−1.0000=−0.099→−9.9 ✓；**r4 0.903−0.9976=−9.46→−9.5 ≠ 印刷的 −9.4**。附录 A 因印 0.9032 而自洽（0.9032−0.9976=−9.436）。
- 结论：§4.3 表第 4 行的 direct 需印到 4 位小数，否则读者按印刷值复算会得到 −9.5。

**(3) 摘要 / 结果 / 附录三处同一量 — 除 1 处外全部一致**

| 量 | 摘要 | §4 结果 | 附录 A | 一致 |
|---|---|---|---|---|
| ψ\|max prop | 55.3% | 0.553 | 0.5532 | ✓ |
| ψ\|max direct | 90.2% | 0.902 | 0.9018 | ✓ |
| ψ\|max gap | 34.9 | +34.9 | +34.86 | ✓ |
| ψ\|max gap s.d. | 2.0 | (2.0) | 2.04 | ✓ |
| dispY\|max prop | 98.7% | 0.987 | 0.9870 | ✓ |
| dispY\|max gap | 8.7 | −8.7 | −8.73 | ✓ |
| 宽度比 @0.05 | 0.60x | 0.60 | 0.600 | ✓ |
| 场层需求 | 99.1% | 99.1% | α\*=0.00930→99.07% | ✓ |
| α 收紧 | 5.4-fold | 5.4-fold | 0.05/0.00930=5.376 | ✓ |
| κ | — | 11.3 | 11.31 | ✓ |
| **ψ\|mean prop** | — | **1.0000** | **0.9999** | **✗** |
| 字数 | **212** | — | — | **✗**（实际 224） |

**(4) 「±」后的离散度是否同口径 — 通过，但有 1 处标尺混用**
- 稿件中所有「±」均为 **5 个训练种子的样本标准差**（n=5, ddof=1），无一处把二项 SE 冒充种子 s.d.：gap 2.0 vs 2.035 ✓、0.4 vs 0.411 ✓、0.3 vs 0.26 ✓、0.2 vs 0.23 ✓、宽度 0.02/0.12/0.11/0.6/0.29/0.7/0.06/0.7 全部吻合；±0.6 pp 明确标注为二项区间，未与 s.d. 混写。
- **混用点（不改结论）**：§4.3 注用单格二项半宽 0.6 pp 作标尺去比 5 种子均值的 gap，得出「至少 14×」。按两比例差的正确 CI（0.987 vs 0.900 → ±0.63 pp）则为 **13.9×**，刚好卡在 14 下面。建议改为「at least 13×」或注明标尺为单比例 CI。
- 另一处（方法论，非错误）：§4.4 的 2-SE 重叠检验在 α=1e-3、5e-4 档给出 ±2.14、±2.89 的巨幅区间（p→1 时 SE(m_eff) 爆炸），重叠近乎自动成立，该检验几乎没有鉴别力。建议注明。

---

# 3. 禁用值扫描（FACTS.md §3）

**0 命中。** 全文对 13 个禁用字面量（0.5741 / 2.05 / 2.19 / 0.047 / 21.28 / 83× / 11.10 / 5.99e-4 / 9.01e-3 / 12,800 / "validated" / "for the first time" / "novel"）逐一正则匹配，均无出现。

近似值风险（数值正确、但字面贴近黑名单，勿在回复审稿或附录中把全精度值印出来）：

| 禁用值 | 现稿值 | 复算值 | 判断 |
|---|---|---|---|
| 0.5741 | 0.553 / 0.5532 | 0.55324 | 无风险，已换成 5 种子均值 |
| 2.05 | 2.01 | 2.0116 | 无风险 |
| 11.10 | 11.3 / 11.31 | 11.3071 | 无风险 |
| 9.01e-3 | 9.3e-3 / 0.00930 | 0.00930027 | 无风险（旧值系 seed 0 之外的算法） |
| 5.99e-4 | 6e-4 | **6.25e-4**（seed0）/ 5.42e-4（5 种子） | 无风险；禁用值 5.99e-4 **不是**当前数据的插值结果，属过期值 |
| 12,800 | 13,500 | 13,495 | 无风险 |

---

# 4. 条件完备性（每个覆盖率是否同行给出 n / α / 种子口径）

失败项（**下列 Abstract 两行针对旧摘要，已在 `parts/title_abstract.md` 修复，见 §6.4**）：

| 位置 | 数字 | 缺什么 | 建议 |
|---|---|---|---|
| Abstract | 55.3%、90.2%、34.9、8.7、98.7% | **场层 α（0.05）与 QoI 目标 α_Q（0.10）都未在摘要出现** | 加一句 `(field level α = 0.05, QoI target α_Q = 0.10)` |
| Abstract | 「20,000 and 10,000 points」 | 未说明这两个数是 cal/test（fit 40k 缺失） | 写 `fit 40,000 / calibrate 20,000 / test 10,000` |
| §4.2 七档表 | 14 个覆盖值 | 缺 **种子口径**（实为 seed 0）；缺 n | 表题加 `seed 0, n = 10,000`，或换 5 种子均值±s.d. |
| §4.2 | 「0.23 pp」 | 同上（seed 0；全种子为 0.28 pp） | 加 `(seed 0; 0.28 pp across seeds)` |
| §4.6 表 | 0.978、6e-4 | 缺 **α 网格、n、种子口径**（实为 seed 0） | 同上 |
| §4.4 | 「never below 0.984」 | 缺逐种子下界与所在 α | 换为 0.966（全网格）/0.9839（α≤0.05）并给该点 |
| §4.5 正文 | 「covers 55.3% of the time」 | 句内无 n / α（靠上表头 0.05 与 §4.1 的 n） | 可接受，建议加 `(n = 10,000, α = 0.05, 5 seeds)` |

通过项：§4.3 表注（n=10,000、5 seeds、±0.6 pp 齐全）、§4.4 的 m_eff 段（明确「reference seed」）、§4.5 宽度表（表头给 α=0.05 与 1e-4、均值口径 5 seeds）、附录 A（整表给 5 种子均值±s.d.）。

---

# 5. 必须修改清单（按严重度排序）

| 序 | 位置 | 现文 | 问题 | 替换值 / 改法 |
|---|---|---|---|---|
| 1 | §4.4（line 184） | 「coverage never falls below 0.984 in any seed, at any level down to alpha = 1e-4」 | **事实错误**：seed 1 在 α=0.08 为 0.9659，α=0.06 最低 0.9789，α=0.05 最低 0.9839 | 「coverage never falls below **0.966** in any seed at any level of the grid (minimum 0.9659, seed 1, alpha = 0.08); for alpha ≤ 0.05 the floor is 0.9839」。`FACTS.md` 同一句**已修**（现第 22 行为「≥0.966」，§7 另给 0.966/0.9839 口径表） |
| 2 | §4.7 表 r1 | 「MLP, **100 epochs (50k samples)**」 | 与 §3.3（10 epochs、40k 拟合）矛盾；0.033 GB 亦在该配置下测得。且实测 ~4 s/epoch，100 epoch ≈ 6.7 min，同表 4.2 min 也对不上 | 「MLP, **10 epochs (40k samples)**」；若 4.2 min 是 100 epoch/50k 的旧测值，需重测或加注配置 |
| 3 | §4.7 | 「costs **60–80×** the neural baseline per fit」 | 同表 5–6 h ÷ 4.2 min = **71–86×**；132 s/iter ÷ 4.2 min = 0.52×；未给「per fit」的迭代数 | 改「**71–86×**（5–6 h vs 4.2 min）」，或把时间行改为 4.2–5.6 h；并注明 GP 的迭代数（≈15） |
| 4 | §3.5 | α ∈ {0.08, **0.05**, 0.01, 1e-3, 5e-4, 1e-4}（6 档） | 漏 0.06；与 §4.1「7 levels」、§4.2 七行、META 冲突 | α ∈ {0.08, **0.06**, 0.05, 0.01, 1e-3, 5e-4, 1e-4}（7 档） |
| 5 | Abstract 标题 | 「212 words」 | 实为 224 | 212 → **224**（或删字数） |
| 6 | §4.3 表 r3 | prop **1.0000** (0.0001) | 真值 0.99994；附录 A 已写 0.9999，两处打架 | **0.9999** (0.0001) |
| 7 | §4.3 表 r4 | direct **0.903**，gap −9.4 | 按印刷值互减得 −9.5 | direct 印 **0.9032**（gap 仍 −9.4） |
| 8 | §4.2 表 / §4.6 表 | 单种子值未标注 | 违反 §3.3「所有覆盖率均为种子均值±s.d.」的自述 | 表题加 `seed 0`；或换 5 种子：§4.2 psi `0.9203/0.9403/0.9502/0.9903/0.9991/0.9995/0.9999`、dispY `0.9223/0.9420/0.9518/0.9907/0.9991/0.9996/0.9999`；§4.6 `0.978→0.972`、`6e-4→5.4e-4` |
| 9 | §2.1 / §3.1 | 「psi **and reaction force**, m = 13」 | 全部结果表与 CSV 只有 psi / dispY，无 rxnforce | 删「and reaction force」，或补 rxnforce 结果（若两者合并使用，m 应为 26 而非 13） |
| 10 | §4.4 | 「crosses 0.90 between alpha = 1e-2 and 1e-3」 | 仅 4/5 种子成立（seed 3 交点 0.01002，落在 0.05–0.01 格） | 加「for the reference seed」或「in four of five seeds (seed 3 crosses at 0.01002)」 |
| 11 | §4.3 注 | 「exceeds it by at least **14×**」 | 用单比例 CI 0.6 pp 成立（14.9×）；用两比例差 CI 0.63 pp 则为 13.9× | 「at least **13×**」，或注明标尺是单比例 CI |
| 12 | §4.2 | 「to within 0.23 pp on both models」 | 0.23 是 seed 0；全种子 0.28 pp | 「0.23 pp (seed 0; 0.28 pp across seeds)」 |
| 13 | §4.4 | 「agrees to within 5%」 | 对 κ 为 4.91%，对 0.9/α\* 为 5.16% | 「agrees to about 5%」 |
| 14 | §4.7 正文 | 「does not converge … on a 6 GB device」 | 峰值 3.61 GB 未触内存上限，把不收敛归因于显存不合逻辑 | 改为「within the iteration budget」即可，删去显存归因 |

---

## 复现

```
D:/install/anaconda/envs/uqbench/python.exe D:/Paper/FEM/05_manuscript/audit/verify_numbers.py
```

脚本输出分两段：原始复算（逐种子、逐组、逐 α）+ 135 条 claim 的 PASS/FAIL 判定，末行打印汇总计数。脚本对 `w6_seed{0..4}.csv` 只读，不做任何写操作。

---

# 6. 改写后复核（`parts/`，2026-11-26 16:44 版）

§4/§5/§1-2 已由 results-fixer、argument-writer、abstract-editor 重写，落到 `parts/`。对重写稿重新抽取数值断言，结果如下。

## 6.1 已修复并复核通过

| 项 | 现文 | 复算 | 判定 |
|---|---|---|---|
| §4.4 0.984 → | 「never falls below **0.966** … for alpha ≤ 0.05 the floor is 0.9839」 | 0.9659 / 0.9839 | PASS |
| 表 2 r3 prop | 0.9999 (0.0001) | 0.99994 | PASS |
| 表 2 r4 | direct 0.9032 / gap −9.44 | 0.90320 / −9.436（互减自洽） | PASS |
| §3.5 α 网格 | 表 1「grid of seven levels」 | 7 档 | PASS |
| §4.7 训练配置 | 「10 epochs on 40,000 fitting samples」 | epochs=10, n_fit=40000 | PASS |
| §2.1/§3.1 rxnforce | 表 1 已改为「psi, 13 loading steps」 | 结果只有 psi | PASS |
| §4.6 双口径 | 「0.978 … reference seed and 0.972 averaged over five seeds … 6.25e-4 … 5.4e-4 … range 4.7e-4 to 6.3e-4 … ratio 128 … about 150」 | 0.9784 / 0.97176 / 6.252e-4 / 5.416e-4 / 4.68–6.25e-4 / 127.96 / 147.7 | 全部 PASS，且口径冲突已消解（不需回退 §5） |
| §4.2 种子口径 | 「largest deviation 0.23 pp … and 0.28 pp when all five seeds are taken into account」 | 0.228 / 0.278 | PASS |
| §4.5 全部 8 个宽度比 | 0.60/1.77/4.40/3.01、2.01/7.7/14.7/13.1 | 全对 | PASS |
| §4.3 派生量 | 43.6 pp、factor of 60（784/13=60.3）、「about fifteen times 0.6 pp」（14.85） | 43.59 / 60.3 / 14.85 | PASS |
| Abstract | 见 §6.4（17:05 版 210 词，与 header 一致，全部通过） | — | 见 §6.4 |
| §4.7 | 「13 min … about ten times the cost of a neural fit of both fields」（791 s / 80 s = 9.9） | 9.9× | PASS |

## 6.2 新发现（改写引入，4 处）

| # | 位置 | 现文 | 问题 | 替换值 |
|---|---|---|---|---|
| N1 | `results_fixed.md:28` | 「the deviation **changes sign** between models and between levels」 | **假**。14 个标定点偏差**全为正**：psi +0.018/+0.052/+0.031/+0.025/+0.007/+0.008/+0.004 pp；dispY +0.228/+0.206/+0.190/+0.077/+0.019/+0.012/+0.004 pp。无一处变号 | 「the offset is positive at all fourteen points but never exceeds 0.23 pp, inside the ±0.6 pp resolution of one cell, and shrinks as the level tightens, which is the signature of the finite-sample correction rather than of a wrong quantile」 |
| N2 | `results_fixed.md:57` | 「a linear interpolation moves the value by **less than 0.2%**」 | 仅 seed 0 成立（0.187%）。逐种子 0.19/0.44/0.33/0.04/**0.72**%；五种子均值 0.0093311 vs 对数 0.0093003 = **0.33%** | 「moves the five-seed mean by 0.3% (at most 0.7% in a single seed)」 |
| N3 | `methods_rewritten.md:62` vs `results_fixed.md:87` | 方法：「needs 5 to 6 hours and **60 to 80 times** the compute」；结果：「5 to 6 h, **roughly 250 times** the neural fit」 | 同一比较给出两个倍数（差 3–4×）。5–6 h ÷ 80 s（两场 10 epoch）= **225–270×**；60–80× 只在旧基线 4.2 min/100 epoch 下成立，该基线已被删除 | 统一为一种：方法节写「5 to 6 hours, about 250 times a neural fit of both fields (80 s)」，或两处都只给小时数、倍数只在 §4.7 出现一次 |
| N4 | `methods_rewritten.md:72` | 「One level quoted in Section 4.6, **alpha = 6e-4**」 | 陈旧：§4.6 现写 6.25e-4（reference seed）与 5.4e-4（seed mean） | 「the levels quoted in Section 4.6 (6.25e-4 for the reference seed, 5.4e-4 on the seed mean) are interpolated between the 1e-3 and 5e-4 grid points」 |

附：`methods_rewritten.md:62`「1,000 inducing points」vs `results_fixed.md:87`「1,024」——日志 M=1024，建议统一「1,024 (1k)」（低severity）。

## 6.4 摘要与 Highlights 复核（`parts/title_abstract.md`，17:10 版，正文 **213 词**）

> 本报告 §1 的 #1、#2、#13、#18 以及 §4 的 Abstract 两行，核的是 `paper_draft.md` **旧摘要**，勿再重复核。摘要经过多次改版（212 → 213 → 232 → 208 → 210 → 现 213），下表按 17:10 磁盘版实测。

| 项 | 现文 | 复算 | 判定 |
|---|---|---|---|
| header 自报词数 | 已去掉（现为纯「# Abstract」） | 正文 **213**（空白分词，11 句）；自查块亦写 213 | PASS（不再有自报数与正文对不上的可能；若期刊要求标数，填 213） |
| 逐句词数 | 21/25/20/29/33/13/8/19/6/**19**/20 | 逐位一致（合计 213） | PASS |
| 分号 | 0 处 | 0 | PASS（FACTS §4.1「分号只用于并列项」） |
| 水平条件 S5 | 「At a 95% field level (α = 0.05) and a 90% target (α_Q = 0.10)」 | 0.05 / 0.10 | PASS |
| 55.3 / 90.2 / 34.9 / 8.7 / 99.1 | — | 55.324 / 90.182 / 34.858 / 8.732 / 99.070 | PASS |
| 10,000 test points / five seeds / 13 steps / 784 sites | — | 10000 / 5 / 13 / 784 | PASS |
| S6 | 「intervals built the same way over-cover by 8.7 points」 | 0.98696 vs 0.89964 = 8.73 pp | PASS |
| S7 | 「The sign therefore reverses across the two axes.」 | α=0.05：+34.86 vs −8.73 pp | PASS（已不作任何「符号与水平无关」的断言） |
| S8 | 「On the loading-step axis the deficit closes only at a 99.1% field level…」 | 99.070%；α\*=9.3e-3 | PASS |
| S10 | 「the only one narrower than a directly calibrated interval **at 95%**」 | α=0.05：0.60 / 1.77 / 4.40 / 3.01，仅 ψ\|max < 1 ✓；α=1e-4 时四行全 ≥2.01 | PASS（已补水平限定；「at 95%」宜写「at the 95% field level」以免读成覆盖率） |
| 「the peak of ψ」 | — | 结果表只有 psi，rxnforce 未入表 | PASS |
| Highlight 字符（自报 80/74/75/74/74） | ≤85 | 实测 **80 / 74 / 75 / 74 / 74**（含句末句点、去前导空格） | PASS（此前本报告写 81/75/76/75/75，系我脚本保留了序号后的前导空格，**已更正**） |
| H3 | 「The gap changes sign between axes, and on the ψ axis as the level tightens.」 | 轴限定正确 | PASS |
| 数字全清单（17 个记号） | one×3、10,000、five、95%/0.05、90%/0.10、55.3%、90.2%、34.9、8.7、two axes、99.1%、one、95%、two orders | 逐项已核：one model class / one split / one controlled split（设计事实）；10,000；5；0.05/0.10；55.324；90.182；34.858；8.732；两条轴=13 与 784；99.070；仅 ψ\|max<1；0.05；2.11 个数量级 | PASS（摘要内无未核数字） |
| Graphical abstract | 68 词 ≤80 | 68 | PASS |

**S7/S8/H3 的依据表**（5 种子均值；这是「为何只在一条轴上谈水平翻转」的唯一依据）：

| 组 | α=0.05 | α=0.01 | α=1e-3 | α=1e-4 | 是否翻转 |
|---|---|---|---|---|---|
| ψ\|max gap | +34.86 pp | +0.93 pp | **−8.70 pp** | −9.70 pp | **是**，α\*=9.3e-3 |
| dispY\|max gap | −8.73 pp | −9.84 pp | −10.02 pp | −10.04 pp | **否**，单调走负 |

因此「随水平翻转」只能挂在 loading-step 轴上；现版 S8 与 H3 已按此绑定，写法正确。

## 6.5 第二轮修订复核（§4.7 迭代数、§4.4 的 m_eff = 7.0）

| 项 | 现文 | 复算 | 判定 |
|---|---|---|---|
| §4.7「5 to 6 h, **about twenty iterations at roughly 990 s each**」 | 20 次 × 990 s = 19,800 s = **5.5 h**；5–6 h 对应 18.2–21.8 次 | 20 × 990 = 5.5 h ✓ | PASS |
| §4.7「132 s per iteration」(8k) → 990 s (60k) | 60k/8k = 7.5×，单次随 n 线性：132 × 7.5 = **990.0 s** | ✓ | PASS（建议补一句「cost is linear in the sample count」，否则 132→990 的跳变无解释） |
| §4.7「**some 250 times** the neural fit of both fields」 | 19,800 s ÷ 80 s = **247.5** | ✓ | PASS |
| §4.4「level at **p = 0.9993** … `m_eff` falls to **7.0**」 | ln(0.9993)/ln(1−1e−4) = **7.0021** | ✓（seed 0，ψ\|max，α=1e−4） | PASS |
| §4.3「at least **thirteen times** the **0.63 pp** half-width of a two-proportion interval」 | 1.96·√(0.987·0.013/1e4 + 0.9·0.1/1e4) = 0.6286 → 8.73/0.63 = **13.9** | ✓（原「≥14×」按正确 CI 口径下调，采纳无误） | PASS |
| Fig. 3 题注「differ by **9%** (range ratio 1.09)」 | 1.0945 → 9.4% | ✓ | PASS |
| §4.4「the crossing value for that same seed, **10.95**」 | 10.9507 | ✓ | PASS |
| §4.7 补「the cost per iteration being **linear in the sample count**」后的整段 | 132 × 7.5 = 990.0 s；20 × 990 = 19,800 s = 5.5 h；19,800 ÷ 80 = 247.5 | ✓ | PASS（132→990 现已句内自明） |
| §4.3 宽度句加限定「width ratio 0.60 **at alpha = 0.05** … **at that level**」 | α=0.05 四行 0.60/1.77/4.40/3.01 仅 ψ\|max<1；α=1e−4 四行 2.01/7.7/14.7/13.1 全 >1 | ✓ | PASS（原全称读法会被 α=1e−4 驳倒） |

**字数余量（合并时须重数）**：§4.7 = **150 词，正好触顶**（0 余量）；§4.3 段落 = **698 词**（上限 700，余 2 词）。合并稿若在 §4 增删过渡句或改标点，这两处需复量。

## 6.6 合并稿终检（`paper_v2.md`，17:28 版，253 行正文）

| 检查 | 结果 |
|---|---|
| 摘要 | 213 词，header 为裸 `# Abstract`（无自报数） | PASS |
| 禁用值 13 项 | **0 真命中**；仅 1 处假阳性：参考文献 `arXiv:2511.10282` 的字符串中含「11.10」 | PASS |
| 陈旧值（0.984 negative claim / 1.0000 / 100 epochs / 50k / 60–80× / 71–86× / 140 / 6e-4 / 212 words / reaction force / Fig. 6） | **全部 0 命中**。`0.984` 出现 1 次，是 §5「α ≤ 0.05 的下界」，即 0.9839 的三位舍入，非旧断言 | PASS |
| 主表 4 行 | 0.5532(0.0213)/0.9018(0.0025)/+34.86(2.04)；0.9870/0.8996/−8.73；0.9999/0.9008/−9.92；0.9976/0.9032/−9.44 —— 与复算逐位一致 | PASS |
| §4.5 八个宽度比 | 0.60/1.77/4.40/3.01 与 2.01/7.73/14.73/13.14 —— 对 2.0116/1.7718/4.4024/3.0089、7.7329/14.7293/13.1363 | PASS |
| §4.6 | 0.972（0.966–0.978）、5.4e-4（4.7–6.3e-4）、150 / 128、5.4e-4 插值说明 | PASS |
| §4.4 | m_eff 10.38–11.36、ratio 1.09、10.95、饱和档 7.0 @ p=0.9993、0.9839、5.38、99.07% | PASS |
| §4.3 / §4.2 | 13× @ 0.63 pp、0.278 pp、0.004 pp、+34.86→−9.92 | PASS |
| §4.7 | 5–6 h、250×、10 epochs/40,000、80 s、0.033 GB、132 s/iter、3.61 GB、98.6%、1,024、8,000 —— 全对 | PASS（但缺 `parts` 版后加的「about twenty iterations at 990 s」一句，见下） |
| 结构 | 图注 Figure 1–5、表 Table 1–4、正文只引 Fig. 1–5；各节唯一，无重复合并 | PASS |
| 交叉引用 | 「Section 2.3」与 v2 自身的 §2.3（Effective sites…）一致，不再漂移 | PASS |
| 附录 A（逐种子表） | v2 无附录；Data availability 已声明「per-seed tables … are archived」，故非丢失 | 可接受 |

**两处非阻塞差异**
1. ~~v2 与 parts 的 §4.7 不同版~~ —— **已消除**：17:34 起 `paper_v2.md` 与 `parts/results_fixed.md`（17:33）的 §4.7 均为 **131 词**版，「about twenty iterations at roughly 990 s each」一句已删；`FACTS.md:74` 也同步去掉了迭代次数，只留「5–6 h ÷ 78–82 s = 220–280×，正文写 about 250×」。删除后仍可核：5–6 h 与 250× 均可由 80 s 与 5.5 h 直接算出。（注：8k 的 132 s/iter 不能直接乘进 60k——M 固定 1024 时单次随 n 线性，60k 约 990 s/iter；因此「136–164 次」与「20 次」都不可从 `run_gp.log`（仅 8k/6 次/791 s）验证，删掉次数是唯一无需辩护的写法。）
2. §5 写「the floor … is 0.984」，§4.4 写 0.9839，同一量的两种精度；不影响判断，可择一统一。

**索引变更（合并时用）**：原稿 Fig. 2–6 → 现 **Fig. 1–5**；原「表 2（主结果）」→ 现 **Table 3**（Table 2 为固定设置表）。本报告 §1–§6 中所有「§4.3 表 / 表 2」「Fig. 6」字样，均指现 Table 3 与现 Fig. 5。

## 6.3 未变

禁用值仍 **0 命中**；`parts/` 中无残留的 0.984 / 1.0000 / 100 epochs / 50k / 60–80× 与 §3.3 冲突项（除 N3 的 60–80× 一处）。
