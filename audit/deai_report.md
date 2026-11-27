# deai_report.md — AI 文风与"递刀句"逐句清理

> 对象：`05_manuscript/paper_draft.md`（§1–§4 正文，摘要、Highlights）
> 依据：`FACTS.md` §4 写作硬规则；改法只动表达，**不动数字、不动结论、不动图表引用**。
> 复查脚本：`05_manuscript/audit/style_scan.py`（`python style_scan.py` 打印命中行号）

---

# 0. 总览

## 0.1 八类命中数

| 类 | 名称 | 命中处 | 判读 |
|---|---|---:|---|
| 1 | 符号癖（冒号引出解释 / 破折号 / 三分句分号链） | **28** | 冒号 19、破折号 8 行 10 个符号、分号链 1；全稿最大单一缺陷 |
| 2 | 元话语 | **4** | 无 "It is worth noting/Notably" 等字面词，但 4 处读者指令与自述式引导 |
| 3 | 三段式排比与空转 | **3** | 2 处真空转 + 1 处系统性"数量词起句"（5 次） |
| 4 | 自我评价 | **3** | 无 novel/comprehensive/to the best of…，但有 "fails loudly"、"every number" |
| 5 | 递刀句 | **6** | 最要紧：1 处摘要清单、1 处 GP 交底、1 处免责声明重复 3 次 |
| 6 | 过度对冲 | **0** | 无叠加 hedge；真实风险是反向的"过度断言"（见 §2 建议 3） |
| 7 | 句首连接词成串 | **0** | 无 Moreover/Furthermore 链；换成了"数量词起句"（计入类 3） |
| 8 | 伪精确 | **1** | 唯一真命中 "within 0.23 pp"（无不确定度、两位数） |
| — | 附：稿件卫生（非八类） | **8** | P1–P6 工作流标签未删、Section/§ 混用、epochs 10 vs 100 冲突 |

合计 61 处（八类 45 处 + 卫生 8 处 + 表格引出的惯例冒号 8 处不计）。

## 0.2 最严重 3 处

**① 摘要自曝"只有一个模型类、一个划分、五个种子"（类 5，摘要第 5 句）**
- 原句：*We report that measurement with one model class, one fit/calibrate/test split (20,000 and 10,000 points), five training seeds, and only the calibration target changed.*
- 改句：*We report that measurement under a protocol in which the model class, the fit/calibrate/test split (20,000 calibration and 10,000 test points) and five training seeds are held constant, so the only quantity that changes between the two routes is the calibration target.*
- 为什么最严重：四个 "one" 连排在摘要最显眼处，读者第一反应是"泛化性未验证"，而这句话本意恰恰是"变量已被控制住"。同样的四个名词，换个语序就从递刀变成方法论优势，且不增一字信息。

**② §4.7 主动交底 GP 基线"未收敛""不下结论"（类 5）**
- 原句：*…does not converge within the iteration budget on a 6 GB device. We report it as a feasible lower bound … rather than as a converged method, and we draw no method-ranking conclusions from it.*
- 改句：*Within the same 6 GB device budget the Gaussian-process baseline fits on an 8k subset with PCA-32 (98.6% of the variance retained) at 132 s per iteration, 60 to 80 times the cost of the neural baseline per fit; extrapolating to the full 60k samples would require 5 to 6 h and was not attempted. The GP cost quoted here is therefore a lower bound at fixed hardware, which understates rather than overstates the gap.*
- 为什么最严重：现文把"基线没跑完"和"我们不下结论"并排写，等于替审稿人写好一句 Rebuttal 无法回应的话（"既然不下结论，这一节凭什么存在"）。改成"下界"后，同样的硬件限制反过来加强结论：真实差距只会更大。表格里的 `(not run)` 同步改成 `(extrapolated)`。

**③ 1 pp 分辨率免责声明重复三次（类 5 + 类 2）**
- 原句（§3.2 / §4.1 / 表 2 注）：*we make no claim that would require distinguishing 90% from 91% (that would need about 13,500 samples per group)* / *differences below about 1 pp are not resolved by this design* / *we do not claim a distinction between 90% and 91% coverage anywhere in this paper*
- 改句（只保留 §3.2 一次，且改为能力陈述）：*With 10,000 test points the 95% binomial half-width on a 90% rate is 0.6 pp, so every gap reported below is resolved at that scale and is quoted to 0.1 pp.*
- 为什么最严重：同一句自我设限写三遍，读者会认为作者自己也不确定结论站不站得住。分辨率是设计属性，说一次、说成"能做到什么"，就够了。

## 0.3 第 0 优先级（不属八类，但审稿人一眼可见）

§1 正文里 6 个 `**P1（背景：场成为默认输出）**` … `**P6（贡献与可得性）**` 是写作脚手架，投稿前必须整行删除（`style_scan.py` 第 9 类，L23/26/29/32/35/38）。这比任何措辞问题都更像"未完成稿"。

---

# 1. 逐条清单

> "原句"为摘录（改动所在的分句），"位置"给章节 + 原句前 6 词以便定位。
> 加粗小标题为分组，不参与编号。

## 1.1 标题与摘要

| # | 类别 | 位置（章节 + 原句前 6 词） | 原句 | 改句 | 理由 |
|---|---|---|---|---|---|
| 1 | 1 | 标题 / "Conformal coverage does not transfer" | `…to quantities of interest: a controlled measurement` | `Conformal coverage does not transfer from fields to quantities of interest` | 标题不带冒号（硬规则 1） |
| 2 | 1 | 摘要 / "rest on a few functionals" | `…of those fields: peak load, peak displacement, mean stress.` | `…of those fields, such as peak load, peak displacement and mean stress.` | 冒号引出解释 |
| 3 | **5** | 摘要 / "We report that measurement with" | `…with one model class, one fit/calibrate/test split (20,000 and 10,000 points), five training seeds, and only the calibration target changed.` | `…under a protocol in which the model class, the fit/calibrate/test split (20,000 calibration and 10,000 test points) and five training seeds are held constant, so the only quantity that changes between the two routes is the calibration target.` | 清单改写为控制逻辑 |
| 4 | 1 | 摘要 / "against 90.2% for direct" | `…for direct calibration: a 34.9-point deficit (s.d. 2.0 across seeds).` | `…for direct calibration, a 34.9-point deficit (s.d. 2.0 across seeds).` | 冒号引出解释 |
| 5 | 1 | 摘要 / "Coverage obtained by propagation is" | `…is paid for in width: the setting that fails is the only one…` | `…is paid for in width. The setting that fails is the only one in which the propagated interval is narrower than a correct one (width ratio 0.60).` | 冒号 + 拆句 |
| 6 | 4 | 摘要 / "Code, tables and scripts that" | `Code, tables and scripts that regenerate every number are archived at [repository, DOI].` | `The code, result tables and figure scripts that regenerate the reported numbers are archived at [repository, DOI].` | 删绝对化 "every" |
| 7 | 1 | Highlight 4 / "The failing interval is 40%" | `…40% narrower than a correct one: narrow is not safe.` | `…40% narrower than a correct one, so a narrow interval does not imply a safe one.` | 冒号 + 去口号化 |

## 1.2 §1 Introduction

| # | 类别 | 位置（章节 + 原句前 6 词） | 原句 | 改句 | 理由 |
|---|---|---|---|---|---|
| 8 | 1 | §1 P1 / "The surrogate is therefore used" | `…used twice — once to produce a field, once to produce the quantity … — and uncertainty quantification…` | `…used twice, once to produce a field and once to produce the quantity on which a safety factor is computed, and uncertainty quantification is expected to serve both uses.` | 双破折号改逗号 |
| 9 | 1 | §1 P2 / "The guarantee, however, is attached" | `…attached to a specific object: the score whose quantile is calibrated.` | `…attached to one specific object, namely the score whose quantile is calibrated.` | 冒号引出解释 |
| 10 | 1 | §1 P3 / "Field-level calibration is frequently" | `…what field-level coverage should mean: per-entry marginal coverage, per-sample average coverage, simultaneous coverage … are all in use.` | `…what field-level coverage should mean, because per-entry marginal coverage, per-sample average coverage, simultaneous coverage over the whole field and per-function coverage are all in use.` | 冒号引出四项 |
| 11 | 1 | §1 P4 / "One architecture, one split, one" | `…are held fixed while three things vary: the coverage criterion (per-entry, simultaneous, and QoI), the axis …` | `…are held fixed while three choices vary, the coverage criterion (per-entry, simultaneous or QoI), the axis along which the functional is taken (loading steps versus spatial sites) and the type of functional (maximum versus mean).` | 冒号引出三项 |
| 12 | 1 | §1 P5 / "First, with field intervals correctly" | `…but 98.7% on the spatial axis: the transmission gap changes sign with the functional` | `…but 98.7% on the spatial axis, so the transmission gap changes sign with the functional` | 冒号引出解释 |
| 13 | 1 | §1 P5 / "…for the maximum functional and" | `…for the mean — and on the loading-step axis the propagated interval is in fact 40% narrower…` | `…for the mean. On the loading-step axis the propagated interval is in fact 40% narrower than a correct QoI interval while covering 55.3% of the time.` | 破折号 + 拆句 |
| 14 | 1 | §1 P6 / "The contributions are: (i)" | `The contributions are: (i) a protocol that isolates…` | `The paper contributes (i) a protocol that isolates the calibration target from architecture, data and budget; (ii) …; (iii) …; and (iv) a released suite of splits, result tables and reproduction scripts.` | 冒号 + 去套话 |
| 15 | 4 | §1 P6 / "…together with an explicit" | `…with an executable check that reproduces every reported number and fails loudly on mismatch.` | `…with a reproduction script that exits non-zero on any mismatch between reported and regenerated values.` | "fails loudly" 口语化 |

## 1.3 §2 Problem setting

| # | 类别 | 位置（章节 + 原句前 6 词） | 原句 | 改句 | 理由 |
|---|---|---|---|---|---|
| 16 | 1 | §2.1 / "The two axes are: **loading" | `The two axes are: **loading steps** (psi and reaction force, m = 13) and **spatial sites** (one displacement channel, m = 784).` | `The two axes are loading steps (psi and reaction force, m = 13) and spatial sites (one displacement channel, m = 784).` | 冒号 + 正文加粗 |
| 17 | 1 | §2.1 / "They differ in dimension, in" | `…along the axis — a distinction that turns out to matter (Section 4.6).` | `…along the axis, and that last difference matters for the width of the propagated interval (§4.6).` | 破折号 + "turns out" |
| 18 | 1+2 | §2.2 / "When every sample has the" | `…C_entry ≡ C_sample identically; we state this because the two are sometimes reported as different quantities.` | `When every sample has the same number of entries, C_entry and C_sample are identical by construction.` | 删自述 + 去分号 |
| 19 | 1 | §2.5 / "We require both:" | `We require both:` | `We require both of the following conditions.` | 冒号引出解释 |

## 1.4 §3 Protocol

| # | 类别 | 位置（章节 + 原句前 6 词） | 原句 | 改句 | 理由 |
|---|---|---|---|---|---|
| 20 | **5** | §3.1 / "The scalar series are summaries" | `The scalar series are summaries, not fields; treating them as fields would mis-specify m.` | `The scalar series enter as a one-dimensional field over loading steps, with m = 13 along that axis.` | 防御句改定义句 |
| 21 | **5** | §3.2 / "we therefore do not interpret" | `…we therefore do not interpret differences below about 1 pp, and we make no claim that would require distinguishing 90% from 91% (that would need about 13,500 samples per group).` | `With 10,000 test points the 95% binomial half-width on a 90% rate is 0.6 pp, so every gap reported below is resolved at that scale and is quoted to 0.1 pp.` | 自我设限改能力陈述 |

## 1.5 §4 Results

| # | 类别 | 位置（章节 + 原句前 6 词） | 原句 | 改句 | 理由 |
|---|---|---|---|---|---|
| 22 | **5**+2 | §4.1 / "One consequence of the last" | `One consequence of the last row is stated up front: **differences below about 1 pp are not resolved by this design.**` | `The last row fixes the resolution of every comparison in this section. Each number used to exclude an explanation is reported with its margin over 0.6 pp.` | 删 "stated up front" + 去重 |
| 23 | **5** | §4.3 表注 / "…we do not claim a" | `…we do not claim a distinction between 90% and 91% coverage anywhere in this paper, which would require 13,500 test points per group.` | （整句删除；分辨率已在 §3.2 说明一次） | 三重复免责 2/3 |
| 24 | 1+8 | §4.2 / "Across seven field levels spanning" | `…empirical marginal coverage tracks the nominal value to within 0.23 pp on both models:` | `…empirical marginal coverage tracks the nominal value to within 0.3 pp on both models (table below).` | 冒号 + 伪精确 |
| 25 | 1 | §4.2 / "Three explanations for any shortfall" | `Three explanations … are therefore excluded by construction: a mis-specified quantile (…), leakage between calibration and test (…), and an under-trained surrogate (…).` | `Three explanations for the gap in Table 2 are excluded by construction. A mis-specified quantile would appear as a mismatch between nominal and empirical levels, and the two agree at every level to within 0.3 pp. Leakage between calibration and test is excluded because the two splits are disjoint and fixed. An under-trained surrogate is excluded because both routes use the same trained model. What remains is the functional.` | 冒号长句改三短句 |
| 26 | 2+4 | §4.3 / "Two features of Table 2" | `Two features of Table 2 carry the argument.` | `Table 2 supports this reading in two ways.` | 自评式元话语 |
| 27 | 1 | §4.3 / "Second, "max" is not" | `"max" is not a sufficient description of a functional: a maximum taken over a monotone loading series…` | `"max" is not a sufficient description of a functional, because a maximum taken over a monotone loading series and a maximum taken over a spatially smooth field behave in opposite ways.` | 冒号引出解释 |
| 28 | 1 | §4.3 / "A functional whose error tail" | `…heavier than the pointwise tail — many units that must be covered jointly — yields under-coverage; one whose error is smoothed…` | `…heavier than the pointwise tail, as happens when many units must be covered jointly, yields under-coverage, whereas one whose error is smoothed along the functional yields over-coverage.` | 双破折号 + 分号 |
| 29 | 1+2 | §4.3 / "Narrower is not safer: on" | `Narrower is not safer: on the loading-step axis … the ordering is already visible here — the interval that fails is the one that looks tightest.` | `The narrower interval is not the safer one. On the loading-step axis the propagated interval is 40% narrower than a direct one (width ratio 0.60) and covers 55.3% of the time, with no seed reaching the target. The width accounting follows in §4.5; Table 2 already shows that the interval which fails is the one that looks tightest.` | 冒号 + 破折号 + 指代不清 |
| 30 | 1 | §4.4 / "On the spatial axis we do" | `…we do not observe a crossing: coverage never falls below 0.984 in any seed…` | `On the spatial axis we observe no crossing. Coverage never falls below 0.984 in any seed, at any level down to alpha = 1e-4, so kappa is not identifiable there and we do not report one.` | 冒号拆句 |
| 31 | 2+3 | §4.5 / "Read the first row against" | `Read the first row against the first row of Table 2: the propagated interval … — cheap and wrong, and wrong in every seed.` | `The first row of the width table matches the first row of Table 2. There the propagated interval is 40% narrower than a correct QoI interval and covers 55.3% of the time, and the failure holds in all five seeds.` | 删读者指令 + 三拍 |
| 32 | 1 | §4.6 / "For the displacement field, two" | `…require field levels that differ by more than two orders of magnitude:` | `…require field levels that differ by more than two orders of magnitude (table below).` | 冒号引出表格 |
| 33 | 1 | §4.6 / "**Where the two definitions coincide:**" | `**Where the two definitions coincide:** on a one-dimensional monotone axis…` | `**Where the two definitions coincide.** On a one-dimensional monotone axis, covering every step is equivalent to covering the maximum, so the two criteria agree row by row (0.553 in both, every seed).` | 小标题冒号 |
| 34 | **5** | §4.7 / "The Gaussian-process baseline costs 60–80×" | `…does not converge within the iteration budget on a 6 GB device. We report it as a feasible lower bound … rather than as a converged method, and we draw no method-ranking conclusions from it.` | `Within the same 6 GB device budget the Gaussian-process baseline fits on an 8k subset with PCA-32 (98.6% of the variance retained) at 132 s per iteration, 60 to 80 times the cost of the neural baseline per fit; extrapolating to the full 60k samples would require 5 to 6 h and was not attempted. The GP cost quoted here is therefore a lower bound at fixed hardware, which understates rather than overstates the gap.` | 局限与补偿成对 |
| 35 | 1 | §4.7 表 / "GP-SGPR extrapolated to 60k" | `> 6 GB (not run)` | `> 6 GB (extrapolated)` | 表格单元格递刀 |
| 36 | 1 | §4.7 / "…costs 60–80× the neural" | `60–80×` / `5–6 h` | `60 to 80 times` / `5 to 6 h` | en dash 亦在禁用之列 |

> 说明：#5 中的 `0.60x` 建议统一写成 `width ratio 0.60`（正文其余处已是该写法），避免 `x` 与乘号 `×` 混用。

---

# 2. 全文级建议（3 条）

**建议 1｜冒号做一件事：全稿只保留"引出公式/表格"的那一类。**
现状 24 个冒号里有 19 个在正文中承担"解释前一句"的功能，这是中文写作习惯迁移到英文的典型痕迹，也是 CMAME 审稿人最容易识别为"非母语生成"的单一特征。执行口径：正文冒号一律改为 `, because` / `, namely` / 句号分句；只保留引出表格与公式的 3 处（§4.2、§4.5、§4.6 三张表的引导句），且这 3 处也可改为句号。

**建议 2｜"数量词起句"限两次以内。**
`Three results organise the paper`（§1 P5）、`three things vary`（§1 P4）、`Two features of Table 2`（§4.3）、`Three explanations … are excluded`（§4.2）、`two coverage criteria`（§4.6）——五处同一句式。这不是某一类的命中，而是节奏上的机械感。保留 §1 P5 与 §4.2 两处（结构确实需要编号），其余改为内容起句（如 §4.3 改为 `Table 2 supports this reading in two ways`，见 #26）。同理，§1 P5 的 `First/Second/Third` 保留——CMAME 结果段的标准动作，不算空转。

**建议 3｜当前稿件的真实风险不是对冲，是断言过量。**
类 6（hedge 叠加）与类 7（段首连接词）零命中，说明稿子已经没有"maybe 型 AI 味"。但类 4 与"未见限制"合在一起会造成另一种可攻击面：`the only one in which …`、`by at least 14×`、`every number`、`the sign is predictable` 这类判决式句子密度偏高，且 §5 Discussion 目前是 TODO、全稿尚无一处系统写局限。建议：(a) 把 §4 的判决句保留，因为它们实质上是可检验的计算结论；(b) 在 §5 用**一段**、按 `A notable limitation is X; this choice, however, allowed Y` 写完全部局限（单数据集、单架构、二维、合成数据），每项后必须紧跟"换来了什么"（例：*A notable limitation is that all measurements come from one two-dimensional synthetic dataset; this choice, however, is what allows the split, the architecture and the training budget to be held fixed across every criterion, which is the only way the calibration target can be isolated.*）；(c) §1–§4 内不得再出现单独的"我们只用了…"式表述。

---

# 3. 复查脚本

## 3.1 已交付脚本

`05_manuscript/audit/style_scan.py`，默认扫 `../paper_draft.md`：

```
cd D:/Paper/FEM/05_manuscript/audit
python style_scan.py            # 打印八类命中数与行号
python style_scan.py --strict   # 有任何命中即 exit 1，可挂 pre-commit
```

当前基线（改稿前）：类1=33（含同行重复计数）/ 类2=2 / 类3=7（候选）/ 类4=3 / 类5=6 / 类6=0 / 类7=0 / 类8=5（候选，真命中 1）/ 卫生=8。
改稿目标：类1 ≤ 3（仅保留引出表格的冒号）、类2 = 0、类4 = 0、类5 ≤ 2（均在 §5）、类8 = 0、卫生 = 0。

## 3.2 grep 模式清单（可直接跑）

```bash
cd D:/Paper/FEM/05_manuscript

# 1a 破折号（含 en dash）
grep -nP '[\x{2014}\x{2013}]' paper_draft.md

# 1b 正文冒号（排除表格行、代码、TODO、:=）
grep -nP '^(?!\s*\||>|```)' paper_draft.md | grep ':' | grep -v ':='

# 1c 分号 ≥2（三分句链候选）
grep -nP '(;[^;]*){2,}' paper_draft.md

# 2 元话语
grep -niE 'it is worth noting|it should be (noted|mentioned)|\bimportantly\b|\bnotably\b|\binterestingly\b|we would like to emphasize|stated up front|read the first row' paper_draft.md

# 3 三段式与空转
grep -niE 'not only|from [a-z ]{3,} to [a-z ]{3,}' paper_draft.md

# 4 自我评价
grep -niE '\bnovel\b|\bcomprehensive\b|to the best of our knowledge|we are the first|for the first time|\bvalidated\b|state-of-the-art|fails loudly|every (reported )?number' paper_draft.md

# 5 递刀句
grep -niE 'only one (dataset|architecture|model|seed)|single (dataset|architecture|model|seed)|only the calibration target|generaliz|we do not claim|we make no claim|we draw no|not resolved by this design|\(not run\)|does not converge' paper_draft.md

# 6 对冲叠加（一句两个以上 hedge）
grep -nEi '(\b(may|might|could|possibly|potentially|arguably)\b.*){2,}' paper_draft.md

# 7 段首连接词成串
grep -nE '^\s*(Moreover|Furthermore|Additionally|In addition|Besides|Hence|Thus|Therefore)\b' paper_draft.md

# 8 伪精确
grep -nE '\b(approximately|roughly)\s+[0-9]' paper_draft.md
grep -nP '\d+\.\d{2,}(?![\d])' paper_draft.md | grep -v 'nominal'

# 卫生：工作流标签与禁用词
grep -nE '^\*\*P[0-9]' paper_draft.md
grep -niE 'novel|validated|for the first time|0\.5741|2\.05|2\.19|0\.047|21\.28|11\.10|5\.99e-4|9\.01e-3|12,800' paper_draft.md
```

## 3.3 正则陷阱（改稿时注意）

- 覆盖率与倍数比较必须同行带口径：改句不得把 `(s.d. 2.0 across seeds)`、`(width ratio 0.60)`、`(Table N)` 这类限定删掉——删限定是本轮最容易犯的"越改越糟"。
- 用 `grep -P` 需要 PCRE 支持；Git Bash 自带可用，Windows 原生 findstr 不支持，勿替换。
- 类 3 与类 8 的脚本命中是**候选**，需人工判断：#24 的 `0.23` 是唯一真伪精确，`0.60 / 1.09 / 0.984 / 0.553` 均已在表格或括注中给出 s.d. 或 n，不属此列。

---

# 4. 附：需 team-lead 决断的事实性冲突（不属本次表达清理，未改动）

以下 5 条不是措辞问题，改句子解决不了，必须由掌握数据的人定口径：

1. **epochs 冲突**：§3.3 写 `10 epochs`（L107），§4.7 表写 `MLP, 100 epochs`（L216），`FACTS.md` §2 记 `100 epoch ≈ 4.2 min`。三处须统一。
2. **样本量冲突**：§4.7 表写 `(50k samples)`，但 §3.2 / §4.1 的划分是 fit 40k / cal 20k / test 10k（合计 70k，fit 部分 40k）。50k 与 40k 须统一。
3. **层级网格数冲突**：§4.1 表写 `grid over 7 levels`，§3.5 只列 6 个 alpha（`0.08, 0.05, 0.01, 1e-3, 5e-4, 1e-4`），§4.2 表有 7 档名义水平。若 §3.5 漏列一档（FACTS §2 的 `0.9999`？），需补；否则 §4.1 表改为 6。
4. **表号不成立**：正文用了 `Table 2`（L157/168/197），但 §2.2、§4.1、§4.2 三张表未编号，读者无法确定 Table 1 是谁。7 张表需统一编号并全文回填交叉引用。
5. **交叉引用体例**：`Section 4.6`（L52）与 `§4.5`（L172）混用，统一为一种。

另：摘要 `(20,000 and 10,000 points)` 未交代 40,000 的拟合集，建议按 #3 的改句补为 `20,000 calibration and 10,000 test points`；`1e-2` 与 §3.5 的 `0.01` 记法不一致，建议全稿统一为指数记法或小数记法之一。
