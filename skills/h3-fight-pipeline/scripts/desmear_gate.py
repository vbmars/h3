#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L1 强制层：H3/Tela 快速运动拖影 / 双影（De-Smear）发送前检查。

依据 references/h3-desmear.md：
  先排除 L0 基线配置跑偏（TELA_EXECUTABLE / G版参数 / 17k+5 帧格），
  再在提示词侧硬拒模糊诱导词、强制注入 SHARPNESS 槽位；
  成片是否真无拖影只能靠抽帧目视判分卡（一票否决）。
"""
import argparse
import re
import sys
from pathlib import Path

BANNED = [
    r"natural\s+motion\s+blur", r"motion\s+blur", r"\bcinematic\b",
    r"high\s+detail", r"soft\s+focus", r"\bdreamy\b", r"\bglowy\b",
]
REQUIRED_SHARPNESS = [
    r"crisp\s+fast[- ]mov(?:ing|ement)",
    r"no\s+temporal\s+smear",
    r"no\s+trailing\s+ghosts",
    r"no\s+double\s+edges",
    r"\b24\s*fps\b",
]
FAST_ACTION = re.compile(
    r"\b(?:kick|punch|sweep|spin|spinning|flip|somersault|strike|shove|whip)\w*\b", re.I
)


def check(text):
    errs = []
    for p in BANNED:
        m = re.search(p, text, re.I)
        if m:
            errs.append(f"模糊诱导词 '{m.group(0)}' — 会主动诱导 H3 柔化运动边缘，删除并改用具体焦段/光线/材质")
    if "SHARPNESS:" not in text:
        errs.append("缺 SHARPNESS 槽位（crisp fast-moving limbs, no temporal smear, no trailing ghosts, no double edges, no motion blur, 24 fps）")
    else:
        blk = text.split("SHARPNESS:", 1)[1].split("\n", 1)[0]
        for p in REQUIRED_SHARPNESS:
            if not re.search(p, blk, re.I):
                errs.append(f"SHARPNESS 槽位缺项: {p}")
    if FAST_ACTION.search(text) and "SHARPNESS:" not in text:
        errs.append("含快速动作却无 SHARPNESS 约束")
    if len(re.findall(r"\bslow[- ]motion\b", text, re.I)) > 2:
        errs.append("慢动作词散落过多（全文只允许总述禁止一次）")
    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    args = ap.parse_args()
    text = Path(args.file).read_text(encoding="utf-8")
    errs = check(text)
    print(f"DESMEAR {'PASS' if not errs else 'FAIL'} ({len(errs)} errors)")
    for e in errs:
        print("  -", e)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
