# 表—图—正文一致性核查（2026-11-27）

对象：`paper_v2.md` / `Latex/manuscript.tex` / `Latex/manuscript.pdf`（41 页，10 图，8 表）

## 1. 结论

- **没有“数字失效”的旧表**：8 张表的数值、表号、引用均能闭合。
- **有“角色遗留”的旧表**：Table 4、6、7、8 是 10 图重构前的结果表，当前仍作为精确值表保留，与 Fig. 7/8/9/4b 形成“图给趋势、表给数值”的分工；不是错误，但属于可移补充材料的对象。
- **已修复一处真正的旧表题残留**：Table 2/3 原用旧式 `*Table N. ...*` 题注，生成器只识别 `**Table N.**`，导致 PDF 正文里出现带星号的旧表题段落，后面又生成一次正式表题。已统一为粗体题注并重编译。

## 2. 当前表清单

| 表 | 表题 | 所在正文 | PDF 页 | 状态 |
|---|---|---|---:|---|
| Table 1 | Four coverage criteria | §2.1 | 6 | 主表，定义，保留 |
| Table 2 | Fixed settings | §4.1 | 12 | 设置表，保留；与 §3 有信息重叠但非旧表 |
| Table 3 | Main result | §4.3 | 15 | 主结果表，保留 |
| Table 4 | Two external cases | §4.7 | 22 | 结果表；与 Fig. 7 角色重叠，建议移补充 |
| Table 5 | Reporting checklist | §5 | 24 | 贡献表，保留 |
| Table 6 | Mechanism diagnostics | §4.9 | 28 | 结果表；与 Fig. 8 角色重叠，建议移补充 |
| Table 7 | Controls | §4.10 | 31 | 结果表；与 Fig. 9 角色重叠，建议移补充 |
| Table 8 | κ threshold sensitivity | Appendix B | 36 | 稳健性表；与 Fig. 4b 角色重叠，建议移补充 |

## 3. 引用闭合检查

- `\label{tab:1}`–`\label{tab:8}`：8 个，全部存在。
- 正文 `Table 1`–`Table 8` 引用：全部有对应标签；无 `Table 9`、无指向已删除表的引用。
- PDF 表题页位：6 / 12 / 15 / 22 / 24 / 28 / 31 / 36，顺序为 1–8。
- 没有 `^\*Table` 或 `^\*Figure` 形式的 Markdown 残留（已用 `grep` 验证）。

## 4. 旧表判定

### 4.1 已清理：Table 2/3 的旧式题注

原 Markdown：

```text
*Table 2. Fixed settings. ...*
*Table 3. Main result. ...*
```

生成器只识别 `**Table N.**`，因此这两行被当作普通段落，PDF 中出现：

```text
*Table 3. Main result. ...*
Table 3: Main result. ...
```

同一张表出现两次题注。已改为 `**Table 2.**` / `**Table 3.**`，并删除 Table 3 题注内部的残留星号；重建后 `manuscript.tex` 无 `^\*Table` 行。

### 4.2 仍保留：Table 4/6/7/8

这四张不是“数值过期”，而是“角色重叠”：

- Table 4 与 Fig. 7：Fig. 7 给 Darcy/三工况的 gap 与 coverage 曲线，Table 4 给 α=.05 的六行精确值。
- Table 6 与 Fig. 8：Fig. 8 给残差序列、Darcy 残差场和尺度比，Table 6 给 q_pool / q_site_max / joint / local 的精确值。
- Table 7 与 Fig. 9：Fig. 9 给 pooled/MAD/RMS 的曲线与 crossing 比例，Table 7 给 α=.05 的 gap 摘要。
- Table 8 与 Fig. 4b：Fig. 4b 给 range ratio 随 saturation cut 的曲线，Table 8 给六个切点的精确值。

保留的理由：审稿人需要可核查的精确值；删除会损失可审计性。  
移补充的理由：主文图已经承担趋势，四张结果表会让主文显得“图表并重”，与“图先导”目标不一致。

**建议**：主文保留 Table 1/2/3/5；Table 4/6/7/8 移到 Supplementary Tables S1–S4，正文改成 “Supplementary Table Sx”。不建议直接删除。

## 5. 其他一致性

- 10 个图标签 `fig:1`–`fig:10` 全部存在；`Fig. 10c` 引用正常。
- 图注 39–54 words，未超长；Table 2/3 修复后无重复题注。
- 表内关键值与正文一致：Table 3 的 0.5532/0.9018/+34.86/−8.73；Table 4 的 31.31/37.62/32.54/−0.30；Table 7 的 +32.39/+28.16/−2.87；Table 8 的 1.094/1.622 均在正文或图数据断言中复核。
- 唯一需要注意的排版现象：Table 5/6/7 因浮动分别落到 §5 前、§4.10 后和 Discussion 中；表号顺序正确，但与所在小节的阅读距离偏远。若要求“表随文走”，可把 Table 5/6/7 的环境改为 `[H]`，代价是可能出现半页空白。

## 6. 已执行结果（2026-11-27 18:02）

已按“主文 4 表 + 补充 4 表”执行：

- 主文保留 Table 1/2/3/4；原 Table 5（checklist）顺位改为 **Table 4**。
- 原 Table 4/6/7/8 移入 `Latex/Supplementary_Tables.pdf`，编号为 **S1–S4**。
- 正文引用改为 `Supplementary Table S1/S2/S3/S4`；无 `Table 5`–`Table 8` 残留。
- 主文 `manuscript.pdf`：**40 页、10 图、4 表、0 undefined**。
- 补充 `Supplementary_Tables.pdf`：**2 页、4 表**。
- `build_tex.py` 的 `TABLES` 已收敛为 1–4，旧键 5–8 已删除。
- Table 2/3 旧式斜体题注已修复为 `**Table N.**`，PDF 中不再出现带星号的旧题注段落。

遗留风险：无表号/引用不一致；唯一可选事项是 Table 4（checklist）的浮动页位是否需要强制 `[H]` 靠近 §5。
