#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L1 强制层：打击反馈槽位机械注入 + 发送前 gate（video-error-guardrails）。

针对已复发 3 次的「无效挥拳 / 打击感缺失」错误类别：
旧版失败提示词把 IMPACT RULES 段整段删掉，只剩站位与小步轻触，
靠自然语言提醒无效 → 本脚本把该段固定为模板常量机械注入，并用 gate 拦截。
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEDGER = HERE / "video-ledger.json"

IMPACT_BLOCK = """IMPACT RULES (MANDATORY ON EVERY CONTACT, graded Lv1 to Lv3 escalation): every strike has a visible contact point on a specific body part; every hit produces visible body deformation at the point of impact (head snapping sideways, chest cavity collapsing inward, torso twisting, knee buckling, shoulder jerking), immediate loss of balance, and backward displacement of at least one full step along the axis; every contact produces a matching floor reaction on the wood planks (long shoe skid marks, dust squeezed out of the floorboard seams spraying outward in the force direction, wood planks trembling, fine grit and lint flying, dust settling half a beat late). A blocked strike still transmits force: the blocking forearm is driven back, the blocker's shoulder and torso twist, and the blocker's shoe scrapes back at least half a step. Never leave a punch or kick hanging in the air, never show contact without reaction, never let a strike fill more than a fraction of a second, never reset upright between exchanges."""

SOUND_BLOCK = """overall_soundscape: sharp shuffle footfalls on wood, crisp cloth snaps, deep air whooshes of fast leg swings, dense dull shin-on-shin low-kick crack, heavy thudding impacts of high side and spinning back kicks on chest and shoulder, a hard double-palm shove impact, long gritty shoe skids, a heavy wooden floor slam on the backward somersault landing, palm and grit scraping on planks, a sharp rising whoosh of the full grounded single-leg high sweep, a crosswise shoe squeak on the dodge, a second body-on-wood thud and a short low-sweep air whoosh, floorboard tremor and pressurized dust hiss from the seams, short clipped effort grunts and one deeper body-kick grunt, ragged breathing. Every impact sound lands exactly at visible contact; no false impact on missed limbs. No music, no dialogue, no crowd noise.
non_diegetic_music: None."""

REQUIRED_MARKERS = [
    "IMPACT RULES (MANDATORY ON EVERY CONTACT",
    "visible contact point",
    "body deformation",
    "backward displacement",
    "floor reaction",
    "overall_soundscape:",
    "non_diegetic_music: None.",
    "ASSET LOCK:",
    "180-DEGREE AXIS LOCK:",
    "LEG-DOMINANT CHOREOGRAPHY:",
    "COUNTER-ATTACK BY THE MAN:",
]
KICK_PATTERNS = [
    r"\blow kick\b", r"\broundhouse kick\b", r"\bback kick\b",
    r"\bside kick\b", r"\bsweeping kick\b", r"\bshin\b",
]
PUNCH_ATTACK_PATTERNS = [
    r"\bstraight punch\b", r"\bjab\b", r"\bcross\b", r"\bhook\b", r"\buppercut\b",
]
FLOOR_WORDS = ["skid", "scrape", "dust", "planks", "seams", "trembl", "grit", "scuff", "thud"]
REACTION_WORDS = ["snap", "collaps", "twist", "buckl", "recoil", "stagger", "stumble", "fold", "drag", "shoved back", "pushed back"]
BEAT_RE = re.compile(r"\[(?:\d+\.\d+[–-]\d+\.\d+s|Beat\s+\d+)\]")


def check_one(text):
    errors = []
    for m in REQUIRED_MARKERS:
        if m not in text:
            errors.append(f"缺强制槽位/反馈词: {m}")
    beats = BEAT_RE.findall(text)
    ends = [float(x) for x in re.findall(r"\[\d+\.\d+[–-](\d+\.\d+)s\]", text)]
    # v10：改为「拍数服从时间预算」——9s+ 的 10s 片至少 5 拍；
    # 旧的 7 拍硬密度会把动作硬塞进装不下的窗（v9 之前 9 拍堆 3.8s 的根因）。
    need = 5 if ends and max(ends) >= 9.0 else (4 if not ends else 4)
    if len(beats) < need:
        errors.append(f"事件密度不足: 只有 {len(beats)} 拍，本档需 >={need} 拍")
    for i, seg in enumerate(BEAT_RE.split(text)[1:], 1):
        seg_l = seg.lower()
        if not any(w in seg_l for w in FLOOR_WORDS):
            errors.append(f"第 {i} 拍缺环境反馈（地面/ dust / skid）")
        if not any(w in seg_l for w in REACTION_WORDS):
            errors.append(f"第 {i} 拍缺受击反馈（形变/失稳/位移）")
    if len(re.findall(r"\bslow[- ]motion\b", text, re.I)) > 2:
        errors.append("慢动作词散落过多（只允许总述一次禁止）")
    if len(re.findall(r"\b(?:no slow motion|full real-time speed)\b", text, re.I)) < 1:
        errors.append("缺实速声明")
    # 腿法主导约束（源片腿法远多于拳，用户明确要求大幅增加腿法）
    kicks = sum(len(re.findall(p, text, re.I)) for p in KICK_PATTERNS)
    punches = sum(len(re.findall(p, text, re.I)) for p in PUNCH_ATTACK_PATTERNS)
    if kicks < 10:
        errors.append(f"腿法描写不足: kick/shin 词仅 {kicks} 次，需 >=10")
    if punches > 2:
        errors.append(f"拳法攻击过多: punch/jab/cross/hook 词 {punches} 次，应 <=2（腿法主导）")
    first_beat = BEAT_RE.split(text)[1] if len(BEAT_RE.split(text)) > 1 else ""
    if "low kick" not in first_beat.lower():
        errors.append("第一拍缺开场低段踢（源片核心动作）")
    # 源片动作覆盖 + 男方还击（v5 新增）
    # v10 源片动作清单：去掉空中后翻（实测被模型做成头下脚上前滚翻，用户判「倒地太假」），
    # 换成下盘被扫→向后坐倒→背砸地的真实倒地机制（impact-007）。
    SOURCE_MOVES = [
        r"low kick", r"high right roundhouse", r"double-palm shove",
        r"low sweeping kick", r"LOWER BASE STRUCK", r"backward knockdown",
        r"back\s+slams\s+flat\s+onto", r"GROUNDED SINGLE-LEG HIGH SWEEP",
        r"snaps her whole torso sideways", r"FIGHT PAUSES",
    ]
    hit = [p for p in SOURCE_MOVES if re.search(p, text, re.I)]
    if len(hit) < 7:
        errors.append(f"源片招式/完整展开覆盖不足: {len(hit)}/{len(SOURCE_MOVES)}，缺 {[p for p in SOURCE_MOVES if p not in hit]}")
    return errors


def wrap(text):
    """把 IMPACT RULES 与主音效层机械注入（缺则插入，有则替换为标准块）。"""
    out = re.sub(
        r"IMPACT RULES .*?(?=\n\n\[0\.0)",
        IMPACT_BLOCK,
        text,
        flags=re.S,
    )
    if IMPACT_BLOCK not in out:
        out = re.sub(
            r"(?m)^FULL REAL-TIME SPEED:.*$",
            lambda m: m.group(0) + "\n" + IMPACT_BLOCK,
            out,
            count=1,
        )
    out = re.sub(
        r"overall_soundscape:.*",
        SOUND_BLOCK,
        out,
        flags=re.S,
    )
    return out


def load_ledger():
    if LEDGER.exists():
        return json.loads(LEDGER.read_text(encoding="utf-8"))
    return {
        "version": 1,
        "project": "h3-tela-fight",
        "cases": [
            {
                "id": "impact-001",
                "class": "无效挥拳 / 打击感缺失",
                "count": 3,
                "status": "active",
                "layer": "L1",
                "constraint": "IMPACT RULES 槽位由 impact_gate.py wrap 机械注入；每拍须有接触点+形变+失稳+位移+地面环境反馈；5 秒 >=4 拍；overall_soundscape 独立成段。",
                "check": "python impact_gate.py check <prompt>",
                "scorecard": "看 0-5 秒：每记拳/腿是否可见接触、对手是否至少退一步、木地板是否有刮痕/扬尘、是否无慢动作摆拍",
                "regression": [
                    "research/tela_prompt_fight_5s_action_transfer.txt",
                    "research/tela_prompt_fight_5s_boxing_stance.txt",
                ],
            },
            {
                "id": "impact-002",
                "class": "腿法占比过低 / 拳法主导",
                "count": 1,
                "status": "active",
                "layer": "L1",
                "constraint": "LEG-DOMINANT CHOREOGRAPHY 槽位由 impact_gate.py 机械检查；kick/shin 词 >=10 次，punch/jab/cross/hook 攻击词 <=2，第一拍必须是低段踢。",
                "check": "python impact_gate.py check <prompt>",
                "scorecard": "看 0-5 秒：腿法是否为主（>=5 记可辨腿击）、开场是否为低段踢 vs 提膝腿挡、是否无拳法对攻",
                "regression": [
                    "research/tela_prompt_fight_5s_impact_v3.txt",
                ],
            },
            {
                "id": "impact-003",
                "class": "男方不还击 / 源片踢法挪用不足",
                "count": 1,
                "status": "active",
                "layer": "L1",
                "constraint": "COUNTER-ATTACK BY THE MAN 槽位 + 源片动作覆盖检查（低段踢/高右扫踢/高右侧踢/腾空回旋踢/双掌前推/后翻摔/完整落地砸地/完整倒地单腿高扫/女方侧闪，9 项须 >=8）；10 秒档须 >=7 拍。",
                "check": "python impact_gate.py check <prompt>",
                "scorecard": "看 0-10 秒：男方是否有 >=2 次主动还击并让女方产生反应；后翻摔是否完整翻转并砸地、单腿高扫是否完整扫出并逼女方侧闪",
                "regression": [
                    "research/tela_prompt_fight_5s_legs_v4.txt",
                    "research/tela_prompt_fight_5s_source_v5.txt",
                ],
            },
            {
                "id": "impact-004",
                "class": "过家家：动作不往人身上招呼 / 打上了没反应 / 打完归位",
                "count": 2,
                "status": "active",
                "layer": "L1",
                "constraint": "hit_reality_gate.py 硬拒打偏擦边措辞与每拍缺「形变 + 失衡 + 整步位移」的命中；半步/归位/扫空声明降为警告。",
                "check": "python hit_reality_gate.py check <prompt>",
                "scorecard": "看每一击：是否指向具体身体部位并真实接触；被击方是否出现形变、失衡、整步位移；下一拍是否从失衡态继续而非归位",
                "regression": [
                    "research/community_a_ref2va_5s.txt",
                    "research/community_b_ref2va_8s.txt",
                ],
            },
            {
                "id": "impact-005",
                "class": "动作向量含糊：没写用什么部位打向哪里 / 往哪躲 / 用什么反击",
                "count": 2,
                "status": "active",
                "layer": "L1",
                "constraint": "hit_reality_gate.py 句级核对：同一动作句内须连成「攻击部位 + 指向动词 + 目标身体部位」；闪避须同句写明方向，格挡须同句写明防守部位；反击须写明部位与目标；泛化词（body strike / he dodges / counter）一律拦截。",
                "check": "python hit_reality_gate.py check <prompt> --table",
                "scorecard": "逐拍核对四要素：出拳部位→目标部位、躲闪方向/格挡部位、命中反应、反击部位→目标部位",
                "regression": [
                    "research/community_a_ref2va_5s.txt",
                    "research/community_b_ref2va_8s.txt",
                    "research/tela_prompt_fight_10s_source_v6.txt",
                ],
            }
        ],
        "params": {},
    }


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check")
    p.add_argument("file")
    p.add_argument("--strict", action="store_true")
    w = sub.add_parser("wrap")
    w.add_argument("file")
    w.add_argument("-o", "--out", required=True)
    sub.add_parser("regress")
    sub.add_parser("table")
    args = ap.parse_args()

    if args.cmd == "table":
        led = load_ledger()
        for c in led["cases"]:
            print(f"[{c['id']}] {c['class']} count={c['count']} layer={c['layer']} -> {c['check']}")
            print(f"  约束: {c['constraint']}")
        return 0
    if args.cmd == "regress":
        led = load_ledger()
        ok = True
        for c in led["cases"]:
            for rel in c.get("regression", []):
                path = HERE.parent / rel
                if not path.exists():
                    continue
                errs = check_one(path.read_text(encoding="utf-8"))
                print(f"{rel}: {'REJECTED (expected)' if errs else 'ACCEPTED (BUG!)'} | {len(errs)} errors")
                if not errs:
                    ok = False
        return 0 if ok else 1
    if args.cmd == "wrap":
        text = Path(args.file).read_text(encoding="utf-8")
        out = wrap(text)
        Path(args.out).write_text(out, encoding="utf-8")
        errs = check_one(out)
        print(f"WROTE {args.out} | check errors: {len(errs)}")
        for e in errs:
            print("  -", e)
        return 1 if errs else 0
    if args.cmd == "check":
        text = Path(args.file).read_text(encoding="utf-8")
        errs = check_one(text)
        print(f"CHECK {args.file}: {'PASS' if not errs else 'FAIL'} ({len(errs)} errors)")
        for e in errs:
            print("  -", e)
        return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
