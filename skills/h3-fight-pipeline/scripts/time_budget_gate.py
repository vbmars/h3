#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L1 强制层：动作时间预算 gate。

用户定义（2026-12-26）：
  「1.2–2.6s 直掌推胸 → 高右扫击胸 → 腾空背身回旋踢击头肩，
    是你没具体考虑每个动作需要的时间 才会让ai做崩的」
  「每拍两秒，估计又得慢动作」

核心判据：先按每个动作的物理耗时排时间预算，再决定时间窗长度和拍数；
禁止把多个动作堆进装不下的窗，也禁止把一个短动作摊满一个 2 秒窗。
"""
import argparse
import re
import sys
from pathlib import Path

# 24fps H3/Tela 实测单动作物理耗时（秒）：起手→接触→受力→落地/恢复
ACTION_COST = [
    (r"low\s+kick|low\s+section\s+kick", 0.40, "低段踢"),
    (r"high\s+right\s+(?:roundhouse|side)\s+kick|high\s+side\s+kick|roundhouse\s+kick|side\s+kick", 0.55, "高扫/侧踢"),
    (r"leaping\s+spinning\s+back\s+kick|spinning\s+back\s+kick", 0.85, "腾空背身回旋踢"),
    (r"double[- ]palm\s+shove|shoves?\s+both\s+palms", 0.45, "双掌前推"),
    (r"palm\s+thrust|straight\s+palm", 0.30, "直掌推胸"),
    (r"heel\s+of\s+(?:her|his)\s+right\s+palm", 0.35, "掌根顶腹"),
    (r"low\s+sweeping\s+kick", 0.45, "低扫踢脚跟"),
    (r"backward\s+somersault|backflip", 0.85, "头下脚上后翻（v9 前旧机制）"),
    (r"backward\s+knockdown|sits?\s+down\s+hard\s+on\s+his\s+buttocks|falls?\s+backward\s+flat", 0.55, "受力向后坐倒"),
    (r"THE\s+FLOOR\s+SLAM|crashes?\s+flat\s+onto\s+his\s+back|back\s+slams\s+flat\s+onto|slams?\s+flat\s+onto\s+(?:the\s+)?(?:wooden\s+)?planks", 0.70, "背砸地+僵一拍"),
    (r"drops?\s+flat\s+onto\s+his\s+(?:left\s+|right\s+)?side", 0.45, "失衡侧倒"),
    (r"FULL\s+GROUNDED\s+SINGLE-LEG\s+HIGH\s+SWEEP|single[- ]leg\s+high\s+sweep", 0.90, "倒地单腿高扫"),
    (r"snaps?\s+her\s+whole\s+torso\s+sideways|steps?\s+crosswise|sidestep", 0.35, "侧闪"),
    (r"lifts?\s+the\s+same\s+knee|shin\s+block", 0.25, "提膝腿挡"),
    (r"shuffle\s+step|steps?\s+inside", 0.25, "垫步/进内侧"),
    (r"braces?\s+one\s+palm|push\s+himself\s+up|gets?\s+one\s+knee", 0.45, "撑起"),
    (r"FIGHT\s+PAUSES|BREATHE:|breathing\s+tableau", 1.20, "停手喘息收势"),
]
# 每记命中后的受击反应（形变+失衡+退一整步）不可与攻击同时发生
REACTION_COST = 0.45
HIT_MARKERS = [
    r"visible\s+(?:shin-on-shin\s+)?contact", r"strik(?:es?|ing)\s+(?:his|her)\b",
    r"drives?\s+\w+\s+(?:squarely\s+)?into", r"caves?\s+in", r"collaps\w*",
    r"staggers?\s+one\s+full\s+step", r"driven\s+(?:another\s+)?one\s+full\s+step",
    r"skids?\s+one\s+full\s+step", r"snaps?\s+hard\s+to", r"recoil\w*",
    # v10 后向受力标记（v9 之前受击被做成前折/无位移，加这些让反应时长被计入预算）
    r"drives?\s+(?:his|her)\s+\w+\s+backward", r"pitches?\s+backward\b",
    r"knocked\s+backward", r"shoved\s+backward", r"kicked\s+out\s+sideways",
]
TOTAL_RE = re.compile(r"(\d+\.\d+)\s*s\s*\)", re.I)
RANGE_RE = re.compile(r"\[(\d+\.\d+)[–-](\d+\.\d+)s\]")
BEAT_RE = re.compile(r"\[(?:\d+\.\d+[–-]\d+\.\d+s|Shot\s+\d+|Beat\s+\d+)\]")


def budget(seg):
    seg = re.split(r"overall_soundscape:", seg, maxsplit=1)[0]
    acts = []
    repeat = bool(re.search(r"\btwice\b|\bsecond\b|\banother\b|\bagain\b|\bthird\b", seg, re.I))
    for pat, cost, name in ACTION_COST:
        n = min(len(re.findall(pat, seg, re.I)), 2 if repeat else 1)
        if n:
            acts.append((name, round(cost * n, 2), n))
    hits = sum(1 for p in HIT_MARKERS if re.search(p, seg, re.I))
    # 同一拍内最多按动作数计受击反应，避免重复叠加
    act_n = sum(n for name, _, n in acts if "喘息" not in name)
    react = round(min(hits, max(act_n, 1)) * REACTION_COST, 2) if any("喘息" not in a[0] for a in acts) else 0.0
    return round(sum(c for _, c, _ in acts) + react, 2), acts, react


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--total", type=float, default=10.125, help="总时长（秒），用于 [Beat N] 无时间戳时估算窗长")
    ap.add_argument("--table", action="store_true")
    args = ap.parse_args()
    text = Path(args.file).read_text(encoding="utf-8")
    parts = BEAT_RE.split(text)[1:]
    if not parts:
        print("TIME-BUDGET FAIL: 无分段节拍")
        return 1
    timed = bool(RANGE_RE.search(text))
    # 去时间戳后的总时长
    m = TOTAL_RE.search(text)
    total = float(m.group(1)) if m else args.total
    avg_win = total / len(parts)
    errs, warns = [], []
    print("拍 | 窗长 | 动作预算 | 动作明细 | 判定")
    print("-" * 76)
    for i, seg in enumerate(parts, 1):
        r = RANGE_RE.findall(text)
        win = round(float(r[i - 1][1]) - float(r[i - 1][0]), 2) if timed and i <= len(r) else round(avg_win, 2)
        b, acts, react = budget(seg)
        ratio = b / win if win else 9
        detail = "+".join(f"{n}×{c}" for n, c, _ in acts) + (f"+受击{react}" if react else "")
        if ratio > 1.05:
            verdict = f"OVER {ratio:.2f}x"
            errs.append(f"第 {i} 拍：动作预算 {b:.2f}s > 时间窗 {win:.2f}s（{ratio:.2f}x）— {detail}，必须延长时长或减动作")
        elif ratio > 0.85:
            verdict = f"TIGHT {ratio:.2f}x"
            warns.append(f"第 {i} 拍：预算 {b:.2f}s / 窗 {win:.2f}s（{ratio:.2f}x），余量不足，易被压成慢动作或漏拍")
        elif len(acts) == 1 and b < 0.6 and win >= 1.8:
            verdict = f"SLOW {ratio:.2f}x"
            errs.append(f"第 {i} 拍：单动作 {b:.2f}s 摊进 {win:.2f}s 窗 — 模型会用慢动作填满，须缩短窗或增加因果事件")
        else:
            verdict = f"OK {ratio:.2f}x"
        if args.table:
            print(f"{i:>2} | {win:5.2f}s | {b:6.2f}s | {detail[:38]:38s} | {verdict}")
    print(f"TIME-BUDGET {'PASS' if not errs else 'FAIL'} ({len(errs)} errors, {len(warns)} warnings)")
    for e in errs:
        print("  -", e)
    for w in warns:
        print("  [WARN]", w)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
