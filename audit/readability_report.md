# 可读性判定（readability-judge）

对象：`paper_v2.md` 的冻结副本 `audit/_frozen_paper_v2.md`，md5 `db3a3a008ccb90eb4947e5cbf03f2ce4`（正文 7,234 词 / 309 句 / 78 段，已剔除 4 表 5 图注与参考文献）。
标杆：118526（benchmark 型）/ 118159（comparative 型）/ 118449（challenge 型），正文纯文本，剔除图注与参考文献，口径同我们。
脚本：`audit/readability_stats.py`，用法 `python readability_stats.py <正文路径>`（本次输出 `audit/_rd_frozen.txt`）。
目标读者：计算力学审稿人（懂 FEM 与 UQ，不懂 CP 术语细节）。

> `paper_v2.md` 在本报告写作期间被多人并发编辑（17:00–17:30 之间 md5 变了 6 次，§6 与符号体系都在改）。为了让每条判断可复核，判定绑定冻结副本而不是活稿；若活稿已继续改动，请以本报告指出的"缺陷类型"为准，行号与计数需重取。

> **补记（定版复核，17:40）**：定版 `paper_v2.md`（md5 `6abd37025837adcf53eb3f9b2efa0873`，全文 9,364 词，其中正文散文 7,234 词）用同一脚本复跑，各指标与冻结副本相差在 ±0.5% 内：平均句长 23.3 词、句长 s.d. 11.9、>40 词 9.7%、<8 词 6.5%、段落均值 92.7 词、名词化 30.3/千词、被动 33.2%、嵌套 0.97。**本报告结论对定版同样成立。**

---

# 0. 总评（一句结论 + 三条证据）

**与三篇 CMAME 标杆相比，我们的稿子"句法层更易读、篇章层更难读"，综合判为"相当偏难"：读者不会在句子上卡住，会在段落上卡住。**

三条证据：

1. **句法层我们确实更松**：平均句长 23.4 词（118159 22.9 / 118526 25.2 / 118449 31.6），>40 词长句 9.7%（118449 是 24.9%），名词化密度 30.1/千词（标杆 43.2–50.6，我们低 30–40%）。这三项说明句子本身不难。
2. **但段落承载过重，且压在必读处**：§6 结论 457 词挤在 2 段里，段均 228 词、句均 **34.9 词**——比三篇里最难读的 118449（31.6）还高 10%，是全稿最难的 457 词，而审稿人一定读。全稿 ≥200 词的段落 4 个（摘要 200、§1 P3 201、§1 P6 215、§6 P1 235）。
3. **符号迁移只做了一半，剩下的恰好与图冲突**：`α` 已全部希腊化（正 69 + `α_Q` 13 + `α*` 11 处，零拉丁残留），但 `psi` 仍 16 处全拉丁（`ψ` 0 处，而图例写的是 ψ），`kappa` 8 处拉丁对 1 处 `κ`（图 3 标注写的是 κ）。读者在"图注 ↔ 正文"之间往返时，仍要为 ψ 与 κ 各做一次符号映射。

> 附带一条与前两项同源的现象：20 个 <8 词短句里有 10 个是"清点式路标"（`Three things … remain open` / `The first is definitional.` / `Two studies bound this paper.` / `Three results organise the paper.` / `The paper adds four things.`）。段首句均长 15.6 词、全稿句均 23.4 词，形成"电报头 + 长尾"的节奏：先说"有三件事"，再一次性给完三件事。这是提纲语入正文，也是"句子短但读着累"的直接原因。

---

# 1. 六项测量

## 1.1 四行对照表

| 文本 | 词 | 句 | 平均句长 | 句长 s.d. | >40 词句 | <8 词句 | 段均词 | 段中位 | 名词化/千词 | 被动句 | 逗号/句 | 从句嵌套 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 118526（benchmark） | 10,028 | 398 | 25.2 | 11.3 | 8.3% | 2.5% | 152 | 130 | 47.2 | 27.1% | 1.37 | 0.72 |
| 118159（comparative） | 6,793 | 297 | 22.9 | 11.0 | 4.7% | 3.4% | 75 | 68 | 50.6 | 26.9% | 1.27 | 0.61 |
| 118449（challenge） | 8,129 | 257 | 31.6 | 17.6 | 24.9% | 1.9% | 114 | 100 | 43.2 | 33.1% | 1.88 | 1.26 |
| **我们（v2 全文）** | **7,234** | **309** | **23.4** | **12.0** | **9.7%** | **6.5%** | **93** | **84** | **30.1** | **33.7%** | **1.51** | **0.98** |

嵌套口 = (关系代词 + 从属连词)/句；逗号口 = 逗号/句，两列同向。被动口为 `be + 过去分词` 正则，把状态形容用法也计入，四篇同法、绝对值偏高 3–5 pp，只作同口径比较。

## 1.2 我们偏离最大的两项

**偏离一：<8 词短句 6.5%，高出标杆上界 3.1 pp（+148%）。** 这不是"句子好读"，是"提纲句多"。20 个短句里 10 个是清点式路标（见 §0 附注），9 个是孤立断语（`Narrower is not safer.`、`The ratio also crosses one.`、`The machinery is well understood.`、`All fourteen points lie on the diagonal.`、`Across seeds the picture is stable.` 等），1 个是事实陈述。标杆的短句基本是"结论句"（放在段末收口），我们的是"目录句"（放在段首报数）。**同样是短句，位置相反、功能相反。**

**偏离二：名词化 30.1/千词，低于标杆下界 13.1（−36%）。** 这一项我们是**优于**标杆的：标杆每千词 43–51 个 `-tion/-ment/-ness`，靠名词化承载技术内容（"the identification of …", "the quantification of …"）；我们的动词化写法（"we measure", "the interval covers", "the curve crosses"）更适合这个读者群。**这一项不要改。**

**另两项须留意但未越界**：被动 33.7%，与最难的 118449（33.1%）持平，高出另两篇 6.6–6.8 pp，处在"能被指出"的边缘；含 ≥2 个关系代词/从属连词的句子占 12.3%（标杆 3.3–15.2%），排第二，主要来自 §2.2–§2.3 的公式解释段。

## 1.3 段落层

| 指标 | 我们 | 对标含义 |
|---|---:|---|
| 段均 / 段中位（词） | 92.7 / 84 | 落在标杆区间（75–152）内，正常 |
| <40 词段落 | 14 段（18%），其中正文单句段 9 段 | 标杆极少单句成段；这是"小节被切成提纲"的残余 |
| ≥150 词段落 | 11 段 | 与标杆相当 |
| **≥200 词段落** | **4 段**（摘要 200、§1 P3 201、§1 P6 215、§6 P1 235） | 每段都承载 3 个以上可独立成段的命题 |

**前 20 段"一段多主题"人工判定：3 段。**
- §1 P2（141 词，9 句）＝ CP 保证附着于打分对象（定义）＋ 场级文献已成熟（一句串 4 条文献）＋ exchangeability 之争与本无关（免责）。三个主题。
- §1 P3（201 词，11 句）＝ 定义缺口 ＋ 定量缺口 ＋ 方法缺口 ＋ 方法论自证（`A measurement that fixes everything except the target is the only one that can attribute a difference to it`）。四个主题，也是全稿第二难的段。
- §1 P6（215 词，8 句）＝ 固定项 ＋ 三个变化因素 ＋ 五 seed 的统计理由。两到三个主题。
- 另有 3 段是 24–34 词的单句段（§2.1 首、§2.1 末、§2.2 首），功能上只是小节的"门厅"，可并入相邻段。

---

# 2. 最难的 5 段

排序依据：脚本 #8 的难度分（最长句、句均长、名词化数、关系代词数）+ 人工复核主题数。

| # | 位置（节/段/行） | 首句前 6 词 | 难在哪 | 改写示范（只改一句） |
|---|---|---|---|---|
| 1 | §1 P3 / ¶8 / ≈L23 | "What neither line of work settles…" | **一段四主题**；51 词四元并列句（四种 coverage 一口气列完再补两个从句）；四个 4–5 词路标句把论证切成碎块 | 原句：`Per-entry marginal coverage, per-sample average coverage, simultaneous coverage over the whole field and per-function coverage are all in use [14,20,21], the choice is usually left implicit, and on identical predictions two of them require nominal levels that differ by more than two orders of magnitude (Section 4.6).`<br>改为：`Four coverage criteria are in use and the choice among them is usually left implicit; on identical predictions two of them need nominal levels two orders of magnitude apart (Section 4.6).` |
| 2 | §6 P1 / ¶75 / ≈L245 | "In this article we measured whether…" | **235 词一段**，6 个结论各带限定从句，句均 34.9 词；"so that reversal cannot be attributed to the calibration in that comparison" 三重限定叠在句末 | 原句：`Within one fitted model, changing only the functional moves coverage from a deficit at the maximum to the ceiling at the mean, and the mean interval is 4.40 times the width of a directly calibrated one, with the network and the calibration fixed, so that reversal cannot be attributed to the calibration in that comparison.`<br>改为：`Changing only the functional, with the network and the calibration fixed, moves coverage from a 34.9-point deficit at the maximum to 99.99% at the mean.`（宽度从句拆为下一句） |
| 3 | §1 P2 / ¶7 / ≈L21 | "Conformal prediction supplies distribution-free…" | 主题漂移三次；一句里塞 4 条文献（`residual scores over the mesh [13], domain-fraction criteria [14], spatially adaptive normalisation [15] and variants written for simulation outputs [16]`）；12 个名词化，全篇最密 | 原句：`Field-level calibration is a mature line of work, with residual scores over the mesh [13], domain-fraction criteria [14], spatially adaptive normalisation [15] and variants written for simulation outputs [16].`<br>改为：`Field-level calibration is mature: residual scores over the mesh [13], domain-fraction criteria [14] and spatially adaptive normalisation [15] have all been calibrated against simulation outputs [16].` |
| 4 | §2.2 P1 / ¶20 / ≈L62 | "Field intervals are symmetric and…" | 全稿最长句 62 词，把"取最大值后的区间算术"三步压进一句（下端的最大 → 上端的最大 → 化简为 ±q），`max_j` 出现三次 | 原句：`The lower end of the interval for a maximum is the maximum of the lower ends and the upper end is the maximum of the upper ends, so the propagated interval is [max_j (yhat_j - q), max_j (yhat_j + q)], which reduces to [max_j yhat_j - q, max_j yhat_j + q] because q does not depend on j [26].`<br>改为：`Because the maximum is monotone, interval arithmetic takes the largest lower end and the largest upper end; and because q does not depend on j, the propagated interval is exactly [max_j yhat_j − q, max_j yhat_j + q] [26].` |
| 5 | §5 / ¶71 / ≈L225 | "The protocol of [19] states…" | 以裸引用作主语（读者须回翻 [19] 是谁）；`the independence assumption that enters their propagation of an integrated quantity` 是名词链，`their` 指代不明 | 原句：`The protocol of [19] states that the three levels are separate properties.`<br>改为：`Tangsali et al. [19] treat the case, field and quantity levels as separate properties, and leave open how far a guarantee at one carries to the next.` |

> 附带：全稿 >50 词的句子共 7 句，3 句在 §5、1 句在 §6，另 3 句分在 §2.2 / §4.4 / Data availability。"把结果翻译成主张"的那几节拿到了最长的句子，而那正是读者最需要短句的地方。

---

# 3. 最易被误读的 3 处

| # | 原文（位置） | 误读方式 | 补丁句（加在原处即可） |
|---|---|---|---|
| 1 | "…the uncertainty it **propagates** for an integrated quantity assumes independence across surface points."（§1 P5，≈L27）vs §2.2 的 "Propagation applies interval arithmetic to that box"（≈L62） | `propagate` 在 §1 是 UQ 常义（把不确定性经模型传到下游量），到 §2.2 变成"对场区间做区间算术"。读者极易读成"用蒙特卡洛/采样把场分布传播到泛函"，从而以为我们的传播是随机采样，实际是确定性区间算术 | 在 §1 首次出现处加半句限定：`…propagation here means interval arithmetic carried out on the field bounds, not resampling of the field.` |
| 2 | 摘要首句 "Conformal prediction is calibrated on the field, and its **coverage** is routinely assumed to pass through…"（≈L9） | (a) 把 coverage 读成"区间宽度"或"模型精度"；(b) 后文有四种 coverage（per-entry / per-sample / simultaneous / functional）共用一个词，读者到 §2.1 才知道自己在读哪一种，§4.6 又用同一个词对比其中两种 | 摘要首用处加同位语：`its coverage — the fraction of held-out cases in which the field interval contains the truth —`；并在 §2.1 四种定义之后补一句 `Below, "coverage" without a qualifier means C_entry, the entry-pooled marginal value.` |
| 3 | 摘要 "**The sign therefore reverses across the two axes.**"（≈L11） | 读成因果："轴的性质决定了符号"。但 §4.3 与 §5 明确说两条轴用两个网络、不可识别，只能作为 contrast 报告。审稿人会拿摘要打正文 | 改为不对称写法：`The sign differs across the two axes; because the two axes are realised by separately trained models, we report that contrast without attributing it to the axis.`（长一句，但把"therefore"这个因果词去掉） |

> 第四处（未列入前三，建议一并处理）：Table 3 的 `Gap (pp)` 列，`+34.86` 是"传播丢覆盖"，`−8.73` 是"传播多覆盖"。表与表注都没给符号约定（约定只写在 §2.2 正文），脱离正文读表时 `−8.73` 会被读成"更好"。

---

# 4. 章节过渡（3 处断裂 + 过渡句）

逐节核对了 18 个节边界（脚本 #7）。**15 处顺接**（§2.1→§2.2、§2.2→§2.3、§2.3→§3.1、§4.2→§4.3、§5→§6 都是标准的"上句封口—下句开题"）。3 处断裂：

**(1) §1 → §2（≈L33 → L39）。**
§1 末段是四点贡献的清单，末句以指回后置章节的括号收尾：`A reporting checklist (Table 4) for coverage claims, and a reproducible package of splits, tables and scripts in which a single command regenerates every reported number and exits non-zero on mismatch (Data and code availability).` 读者被送到"数据可用性"，下一句却跳到"本节固定要比较的对象"。断裂点是**从"我们给了什么"直接切到"要定义什么"，中间缺一句"为什么现在要定义"**。
过渡句：`Those four contributions all rest on one distinction, between the field and a functional of it, so Section 2 fixes the objects before anything is measured.`

**(2) §3.3 → §4.1（≈L108 → L114）。**
§3.3 末句讲构建脚本"exit non-zero on any mismatch"（工程性收尾），§4.1 首句又把架构、划分、标定规则用括号重述一遍：`One architecture (three-layer perceptron, 784-256-256-m), one split (fit 40,000, calibrate 20,000, test 10,000) and one calibration rule (split conformal on absolute residuals) are held fixed throughout Section 4.` 这是**从"可复现"跳到"再讲一遍协议"**，读者进入 §4 后要走 200 词才见到第一个数字。
过渡句（同时替掉 §4.1 首句）：`Section 3 fixed the protocol; Section 4 varies only which object is scored, and Table 2 repeats the settings that do not vary.`

**(3) §4.6 → §4.7（≈L202 → L206），连带 §4.7 → §5（≈L206 → L211）。**
§4.6 末句在收束"多定义分歧"（`…it is not a property of the propagation rule.`），下一句变成 `The two implementations were timed on the same device.`——**两次硬切**：计算成本插在结果与讨论之间，既不被 §4.6 引出，也不为 §5 铺垫（§5 首句直接是决策三分支）。
过渡句（若保留小节）：`All four criteria above rest on a surrogate that is cheap to retrain; whether the field-level route is affordable at all depends on that cost, which we measured once.`
更省的处置：把 §4.7 压成 §4.1 末尾两句或 §5 局限段一句，两次断裂一起消失。

---

# 5. 图表自足性（逐表逐图一句判断）

| 对象 | 判断 |
|---|---|
| Table 1（四种 coverage 定义） | **可单读**。有符号列、定义列、覆盖对象列，表注定义了 y_ij / [l,u] / [L,U]。小缺口：`1{·}` 指示函数未说明，公式内用单词 `in` 代 `∈`。 |
| Table 2（固定设置） | **可单读**，两列七行，自足。 |
| Table 3（主结果） | **不可单读**。三处缺口：(a) `Gap (pp)` 的符号约定（正 = 传播丢覆盖）只在 §2.2 正文；(b) `Verdict` 列的 under/over-covers 是相对 90% target 说的，表注未写 target；(c) 覆盖率用小数（0.5532），正文一律用百分数（55.3%），同一数字两种写法。 |
| Table 4（claim 清单） | **基本可单读**。但 `α*` 列在表内无解释（须回 §2.3），且首行 `Case, per-sample average` 与 §2.1 的 `per-sample average coverage` 名称不一致。 |
| Figure 1（标定对角线） | **可单读**，五张里信息最全（n、七个 level、坐标变换、inset 含义都写了）。唯一缺口：图例称 `ψ model` / `displacement model`，正文从未用"ψ model"这个称法（正文只说 the psi series、the model that predicts psi）。 |
| Figure 2（coverage vs α） | **可单读**。图注说明了实心/空心、五 seed 带、90% 线上的五个 per-seed crossing 刻度与均值。 |
| Figure 3（m_eff） | **有冲突**。图注写 `Levels below α = 1e-3 are omitted`，图内标注写 `range ratio 1.09 (10.38 to 11.36, six levels)`，但图上只有 5 个点（0.08–1e-3）；正文已改为 `the non-saturated levels of the grid`（不再说六个）。现在只剩图内标注与自身点数矛盾。 |
| Figure 4（宽度比） | **可单读**，`equal width, propagated = direct` 这条参考线既画了也注了，很好。 |
| Figure 5（两定义对比） | **可单读度最高**（"QoI met at α = 0.08 (0.972)"、"interpolated 90% level" 直接标在图上）。原图注末句缺星号（`as for α`），现已改为 `as for α*`，该缺口闭合。 |

> 总的说：**图是自足的，表不是**。五张图的图注都带 n、level、marker 含义，达到 CMAME 水准；四张表里只有 Table 3 真正需要回正文才能读，而它恰好是主结果表。

---

# 6. 建议改动 TOP 8（按性价比排序）

| P | 改动 | 成本 | 收益 |
|---|---|---|---|
| 1 | **补完符号迁移**：`psi → ψ`（16 处）、`kappa → κ`（8 处）；`α` 已全部希腊化，不必再动 | 机械替换，10 分钟 | 与图例、图 3 标注、摘要一致；这是唯一还剩的"符号翻译税" |
| 2 | **拆 §6**：457 词两段 → 4 段（每条结论一段），54 词句按 §2 表 #2 拆开 | 30 分钟 | 把全稿最难的 457 词（句均 34.9，四篇最高）降到全稿均值；这是审稿人必读段 |
| 3 | **补 Table 3 表注三件**：gap 符号约定、90% target、覆盖率单位统一（全用 %） | 10 分钟 | 主结果表变成可单读；同时消掉 §3 的"gap 符号"误读 |
| 4 | **重写 §4.1 首两句**：删掉与 §3.1–3.2 重复的协议重述（约 80 词），换成 §4 的过渡句 | 15 分钟 | 读者进入 §4 后 40 词内见到第一个数字，而不是 200 词 |
| 5 | **拆 §1 P3**：51 词定义缺口句按 §2 表 #1 改写，并把 `The second is quantitative.` 这类 4 词路标并入后句 | 20 分钟 | 全稿第二难的段落降到可读；同时减少 3 个清点式短句 |
| 6 | **给 `propagated` 加限定**：§1 首用处补 `interval arithmetic on the field bounds, not resampling` | 5 分钟 | 消掉最可能的整篇误读（读者以为我们是采样传播） |
| 7 | **拆 §2.2 的 62 词句**（§2 表 #4） | 10 分钟 | 全稿最长句消失；该段是方法核心，值得慢读 |
| 8 | **处置 §4.7**：并入 §4.1 末尾或 §5 局限段，消除 4.6→4.7→5 的两次硬切 | 20 分钟 | 结果章主线不再被成本小节打断，同时省掉一个与主张无因果的小节 |

**建议但未列入 TOP8 的一条：** Figure 3 的图内标注 `(10.38 to 11.36, six levels)` 与图上实际 5 个点、图注"α < 1e-3 省略"三者互相不一致；正文已不再说"六个"。这属于图的自我矛盾而非正文问题，改一处标注即可，但要重跑作图脚本，故排在 TOP8 之外（已同步 figure-maker）。

---

## 附：口径说明

1. 与 `audit/benchmark_comparison.md` §3 的数值有差异，原因三项：(a) 本次统计覆盖摘要至结论全文（含 §5/§6），旧基线只覆盖 §1–§4 的旧稿；(b) 标杆侧改为先按"短尾行"启发式重组段落再切句，不再丢弃 <6 词的折行；(c) 图表注与参考文献一律剔除。**四篇同法**，趋势与旧基线一致（长句少、名词化低、短句多）。
2. 标杆的段落边界不可靠（纯文本无段落标记，按"行长 < 95 且以句末标点收尾"推断），段均词误差约 ±20%；句层指标不受影响。因此 §1.3 的段落判断只对我们自己做精确定量，对标杆只作区间参照。
3. 被动语态、从句嵌套均为正则近似，绝对值不可跨文种引用，只作四篇同口径比较。
4. 术语首次定义核查：`m_eff` 与 `kappa` **合规**（均在 §2.3 首次出现的同一句内以 `we write … = …` 给出）；`split conformal` 首次出现于 §3.2，紧随其后给出"绝对残差分位数"的说明，**可接受**；`coverage` 在摘要首次出现**无定义**（补丁见 §3 表 #2）；`propagated` 见 §3 表 #1。
