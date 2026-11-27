#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""style_scan.py

稿件"AI 文风"体检器（只读，不改稿）。对应 deai_report.md 的八类：
  1 符号癖（破折号 / 冒号引出解释 / 三分句分号链）
  2 元话语
  3 三段式排空转（not only, 空跨度 from X to Y, 三连并列候选）
  4 自我评价
  5 递刀句（自我否定清单 / 无补偿局限）
  6 过度对冲（一句两个以上 hedge）
  7 句首连接词成串（Moreover / Furthermore / Additionally ...）
  8 伪精确（两位小数无不确定度；approximately + 精确数）

用法
    python style_scan.py                  # 扫 ../paper_draft.md
    python style_scan.py 路径/稿件.md
    python style_scan.py --strict         # 有 HIGH 命中则 exit 1

输出每类命中数与行号，便于逐条回改。
"""
import re
import sys
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_DOC = HERE.parent / "paper_draft.md"

# ---------------------------------------------------------------- 词表
META = [
    r"it is worth noting", r"it should be noted", r"it should be mentioned",
    r"\bimportantly\b", r"\binterestingly\b", r"\bnotably\b",
    r"we would like to emphasize", r"we wish to emphasize",
    r"it is important to", r"it is interesting",
    r"stated up front", r"\bread the first row\b", r"as shown below",
]
SELF_EVAL = [
    r"\bnovel\b", r"\bcomprehensive\b", r"\bstrong(?:er)? (?:result|claim|evidence)\b",
    r"sharpest statement", r"to the best of our knowledge", r"we are the first",
    r"for the first time", r"\bvalidated\b", r"state-of-the-art",
    r"fails loudly", r"seamless", r"\bpowerful\b", r"\bexcellent\b",
    r"every (?:reported )?number", r"\bunprecedented\b",
]
KNIFE = [
    r"only one (?:dataset|architecture|model|seed|split)",
    r"single (?:dataset|architecture|model|seed)",
    r"only the calibration target",
    r"may (?:limit|reduce|affect) generaliz",
    r"generalizab",
    r"we do not claim", r"we make no claim", r"we draw no .{0,20}conclusion",
    r"not resolved by this design", r"cannot be distinguished",
    r"\(not run\)", r"does not converge", r"we do not report",
    r"limitation of this (?:work|study)",
]
HEDGES = r"\b(?:may|might|could|possibly|potentially|arguably|presumably|seemingly|apparently)\b"
CONNECT = r"^\s*(?:\*\*)?(?:Moreover|Furthermore|Additionally|In addition|Besides|What is more|Hence|Thus|Therefore)\b"
PSEUDO_APX = r"\b(?:approximately|roughly)\s+\d"
# 名义水平是实验设定而非测量量，两位以上小数不算伪精确
NOMINAL = {"0.92", "0.94", "0.95", "0.99", "0.90", "0.999", "0.9995", "0.9999", "0.08"}
# 稿件卫生（非八类）：工作流痕迹与交叉引用不一致
HYGIENE = [
    (r"^\*\*P\d", "工作流标签 P1..Pn 未删"),
    (r"Section \d", "交叉引用混用 Section/§"),
    (r":\s*a controlled measurement", "标题冒号"),
    (r"10 epochs", "epochs 与 §4.7 的 100 epochs 冲突"),
    (r"50k samples", "50k 与 fit 40k 冲突"),
]

# 表格行 / 代码围栏 / TODO 行不参与正文检查
def is_table_row(line: str) -> bool:
    s = line.strip()
    return s.startswith("|") or re.fullmatch(r"\|[-: |]+\|", s) is not None

def is_noise(line: str) -> bool:
    s = line.strip()
    return (not s) or s.startswith(">") or s.startswith("```") or s.startswith("#")

def strip_code(line: str) -> str:
    return re.sub(r"`[^`]*`", "``", line)


def scan(doc: pathlib.Path):
    raw = doc.read_text(encoding="utf-8").split("\n")
    findings = {k: [] for k in range(1, 9)}
    counts = {k: 0 for k in range(1, 9)}

    for i, line in enumerate(raw, 1):
        if is_noise(line) or is_table_row(line):
            continue
        plain = strip_code(line)

        # 1a 破折号
        for ch, name in (("\u2014", "em-dash"), ("\u2013", "en-dash")):
            if ch in plain:
                findings[1].append((i, f"{name} x{plain.count(ch)}", line.strip()[:70]))
                counts[1] += plain.count(ch)

        # 1b 冒号引出解释（排除 := 与时间/比值等）
        body = plain.replace(":=", "")
        if ":" in body:
            findings[1].append((i, "colon", line.strip()[:70]))
            counts[1] += 1

        # 1c 分号三分句链
        if plain.count(";") >= 2:
            findings[1].append((i, f"semicolon x{plain.count(';')}", line.strip()[:70]))
            counts[1] += 1

        # 2 元话语
        for p in META:
            if re.search(p, plain, re.I):
                findings[2].append((i, p, line.strip()[:70]))
                counts[2] += 1
                break

        # 3 三段式候选
        if re.search(r"not only", plain, re.I):
            findings[3].append((i, "not only", line.strip()[:70]))
            counts[3] += 1
        if re.search(r"from [^,.;]{3,} to [^,.;]{3,}", plain) and not re.search(r"\d", plain):
            findings[3].append((i, "empty from-to", line.strip()[:70]))
            counts[3] += 1
        if plain.count(", ") >= 3 and re.search(r",? and ", plain) and not re.search(r"\d", plain):
            findings[3].append((i, "triad?", line.strip()[:70]))
            counts[3] += 1

        # 4 自我评价
        for p in SELF_EVAL:
            if re.search(p, plain, re.I):
                findings[4].append((i, p, line.strip()[:70]))
                counts[4] += 1
                break

        # 5 递刀
        for p in KNIFE:
            if re.search(p, plain, re.I):
                findings[5].append((i, p, line.strip()[:70]))
                counts[5] += 1
                break

        # 6 对冲叠加
        h = re.findall(HEDGES, plain, re.I)
        if len(h) >= 2:
            findings[6].append((i, "+".join(h), line.strip()[:70]))
            counts[6] += 1

        # 7 句首连接词
        if re.search(CONNECT, plain):
            findings[7].append((i, "connector", line.strip()[:70]))
            counts[7] += 1

        # 8 伪精确 / approximately
        if re.search(PSEUDO_APX, plain) and not re.search(r"nominal", plain, re.I):
            findings[8].append((i, "approx+number", line.strip()[:70]))
            counts[8] += 1
        if not re.search(r"nominal", plain, re.I):
            for m in re.finditer(r"\d+\.\d{2,}", plain):
                seg = plain[max(0, m.start() - 25): m.end() + 25]
                if "±" in seg or "s.d." in seg or "sd" in seg:
                    continue
                if m.group(0) in NOMINAL:
                    continue
                findings[8].append((i, m.group(0), line.strip()[:70]))
                counts[8] += 1
                break

        # 附：稿件卫生
        for p, why in HYGIENE:
            if re.search(p, plain):
                findings.setdefault(9, []).append((i, why, line.strip()[:70]))
                counts[9] = counts.get(9, 0) + 1

    return counts, findings


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    strict = "--strict" in argv
    doc = pathlib.Path(args[0]) if args else DEFAULT_DOC
    if not doc.exists():
        print(f"[ERR] 找不到稿件: {doc}")
        return 2

    counts, findings = scan(doc)
    names = {
        1: "符号癖（破折号/冒号/分号链）", 2: "元话语", 3: "三段式与空转",
        4: "自我评价", 5: "递刀句", 6: "过度对冲", 7: "句首连接词", 8: "伪精确",
        9: "附：稿件卫生",
    }
    print(f"# style_scan — {doc.name}")
    print(f"# {'类':<2} {'类别':<24} 命中")
    for k in range(1, 10):
        print(f"  {k:<2} {names[k]:<24} {counts.get(k, 0):>3}")
    print(f"  {'':<2} {'合计（八类）':<24} {sum(counts.get(k, 0) for k in range(1, 9)):>3}\n")

    for k in range(1, 10):
        if not findings.get(k):
            continue
        print(f"## {k}. {names[k]}")
        for ln, why, txt in findings[k]:
            print(f"  L{ln:<4} [{why}] {txt}")
        print()

    if strict and any(counts.values()):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
