#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L1 强制层 impact-004/005：逐拍动作向量核对。

用户定义：
  出拳 = 用什么部位 → 朝对手哪里 → 对手往哪里躲/怎么挡；
  反击 = 用什么部位 → 朝哪里反击；
  击中 = 被打的人什么反应（形变 + 失衡 + 位移）。
凡写了某一环，就必须写完整；泛化词（body strike / he dodges / counter）一律拦截。
"""
import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ── 打偏 / 擦边 / 无接触：动作没往人身上招呼 ───────────────────────────
NEAR_MISS = [
    r"passes?\s+(?:just\s+)?outside",
    r"passes?\s+past",
    r"redirected\s+past",
    r"instead\s+of\s+(?:passing\s+through|hitting|landing)",
    r"graz\w*",
    r"miss(?:es|ing)?\s+by",
    r"just\s+miss\w*",
    r"without\s+(?:making\s+)?contact",
    r"cuts\s+only\s+\w+['’]?s\s+afterimage",
    r"slash\s+cutting\s+empty\s+air",
]
WARN_PATTERNS = [
    (r"no\s+false\s+contact", "扫空免责声明（确认该拍确为主动闪避，非打偏）"),
    (r"resumes?\s+a\s+(?:guarded|guard|fighting)\s+stance", "打完归位（确认前几拍的失衡未被抹掉）"),
    (r"resets?\s+(?:as|his|her|their|the\s+frame)", "结尾归位（确认有残留失衡/伤态）"),
    (r"regain\w*\s+(?:his|her|their)?\s*balance", "迅速恢复平衡（会削弱打击重量）"),
    (r"half\s+a\s+step", "半步位移（受击方须至少一整步；闪避方例外）"),
]

# ── 四要素词库 ───────────────────────────────────────────────────────
ATTACK_PART = [
    r"\bfist\b", r"\bknuckles?\b", r"\bpalms?\b", r"\bforearms?\b", r"\belbows?\b",
    r"\bknees?\b", r"\bshins?\b", r"\binsteps?\b", r"\bheels?\b", r"\bfeet\b",
    r"\blegs?\b", r"\bshoulders?\b", r"\bhead\b", r"\bthumbs?\b", r"\bhands?\b",
    r"\bblade\b", r"\bsword\b", r"\bjian\b", r"\btachi\b", r"\bstaff\b",
    r"\baxe\b", r"\bclaw\b",
]
GENERIC_ATTACK = [r"\bbody\s+strike\b", r"\bstrike\b", r"\battack\b", r"\bhit\b"]
BODY_TARGET = [
    r"\bchest\b", r"\bribs?\b", r"\bjaw\b", r"\bhead\b", r"\btorso\b",
    r"\bmidsection\b", r"\bsolar\s+plexus\b", r"\bcollarbone\b", r"\bshoulder\b",
    r"\bhip\b", r"\bthigh\b", r"\bshin\b", r"\bknee\b", r"\bchin\b",
    r"\bneck\b", r"\bface\b", r"\bsternum\b", r"\bwrist\b", r"\bcheek\b",
    r"\babdomen\b", r"\bankles?\b", r"\bheels?\b", r"\bfeet\b",
]
DIRECTION = [
    r"screen[- ]left", r"screen[- ]right", r"\bleft\b", r"\bright\b",
    r"\binside\b", r"\boutside\b", r"\bunder\b", r"\bover\b",
    r"\bsideways\b", r"\bcrosswise\b", r"\bbackward\b", r"\baway\b",
    r"off\s+the\s+attack\s+line", r"out\s+of\s+its?\s+path",
    r"to\s+the\s+side", r"\bhalf\s+a\s+step\b", r"\bone\s+step\b",
    r"\bdown\b", r"\bup\b", r"\bdiagonal\w*\b",
]
BLOCK_PART = [
    r"\bforearms?\b", r"\bshins?\b", r"\bknees?\b", r"\bpalms?\b", r"\belbows?\b",
    r"\bblade\b", r"\bstaff\b", r"\bguard\b", r"\barms?\b", r"\bhands?\b", r"\bshoulders?\b",
]
EVADE_OR_BLOCK = [
    r"\bduck\w*", r"\bslip\w*", r"\bdodge\w*", r"\bevad\w*", r"\bsidestep\w*",
    r"\bste?p\s+(?:inside|outside|away|backward|crosswise)", r"\bpivot\w*",
    r"\bparry\w*", r"\bblock\w*", r"\bguard\b", r"lift\w*\s+\w*\s*knee",
    r"\bclears?\b", r"snaps?\s+\w+\s+torso\s+sideways", r"\blean\w*\s+back",
    r"\bturns?\s+(?:her|his)\s+torso\s+away", r"\brolls?\s+\w+\s+torso\s+away",
    r"\bcatch(?:es)?\s+it\b", r"\bintercept\w*", r"\bturns?\s+it\s+aside",
]
COUNTER_WORD = [r"\bcounter\b", r"\banswer\w*\b", r"\brepl\w*\b", r"throws?\s+back"]
CONTACT_WORD = [
    r"\bcontact\b", r"\bstrik\w*\b", r"\blands?\b", r"\bconnect\w*\b",
    r"\bdrives?\s+\w+\s+into\b", r"\bcatches?\b", r"\bshove\w*\b",
    r"\bslam\w*\b", r"\bcrash\w*\b", r"\bhits?\b", r"\bblocked\s+impact\b",
    r"\bcollision\b",
]
DEFORMATION = [
    r"caves?\s+in", r"collaps\w*", r"\bfold\w*", r"\bsnap\w*", r"\bbuckl\w*",
    r"\bjerks?\b", r"compress\w*", r"\btwist\w*", r"\bwhip\w*", r"\bsplay\w*",
    r"\bflung\b", r"\bjolt\w*", r"\bcrush\w*", r"\bconcuss\w*", r"\bclench\w*",
]
BALANCE = [
    r"off\s+balance", r"loses?\s+balance", r"weight\s+pitch\w*", r"\bstagger\w*",
    r"\bstumble\w*", r"\blaunched\b", r"driven\s+off", r"thrown\s+off",
    r"brace\s+gives?\s+way", r"knocked\s+off", r"pitches?\s+(?:forward|backward|back)",
    r"guard\s+breaks?\s+(?:wide\s+)?open", r"arms\s+fly\s+up", r"\bdizz\w*",
    r"folds?\s+(?:backward|forward|around)", r"\bhips?\s+pitch\w*", r"twists?\s+outward",
    r"\bstunned\b", r"knocked\s+back\s+down", r"guard\s+bursts?\s+open",
    r"weight\s+(?:still\s+)?favou?ring", r"\bunsteady\b",
]
DISPLACEMENT = [
    r"one\s+full\s+step", r"two\s+steps", r"three\s+steps", r"\d+\s*cm\b",
    r"driven\s+(?:back|another|straight)", r"\bskids?\b", r"\bslides?\b",
    r"\bcrashes?\b", r"\bslams?\b", r"thrown\s+back", r"\bdrag\w*", r"\bgoug\w*",
    r"pushed?\s+back", r"knocked\s+back", r"carries?\s+her\s+torso", r"staggers?\s+one\s+full",
    r"launched\s+clean\s+backward", r"travels?\s+a\s+clear\s+visible\s+arc",
    r"feet\s+leave\s+the\s+planks", r"crashes?\s+flat\s+onto",
]
ATTACK = [
    r"\bpunch\w*", r"\bkick\w*", r"\bstrik\w*", r"\bshove\w*", r"\bthrust\w*",
    r"\bhook\b", r"\bsweep\w*", r"\bslash\w*", r"\bhit\w*", r"\bdrive\w*",
    r"\blash\w*", r"\bbody\s+strike\b", r"\bpalm\s+thrust\b", r"\bcut\w*",
]
AIM_VERB = [
    r"\bstrikes?\b", r"\bdrives?\b", r"\bpunches?\b", r"\bkicks?\b",
    r"\bshoves?\b", r"\bthrusts?\b", r"\bswings?\b", r"\bwhips?\b",
    r"\blashes?\b", r"\bslashes?\b", r"\bcuts?\b", r"\bsmashes?\b",
    r"\bslams?\b", r"\bhammers?\b", r"\bsweeps?\b", r"\bthrows?\b",
    r"\baimed\s+at\b", r"\binto\b", r"\bat\s+(?:subject|his|her|the\s+front)\b",
    r"\bcatches?\b", r"\bblocks?\b", r"\bparries?\b", r"\bintercepts?\b",
    r"\bcatches?\s+it\b", r"\bturns?\s+it\s+aside\b",
]
BEAT_RE = re.compile(r"\[(?:\d+\.\d+[–-]\d+\.\d+s|Shot\s+\d+|Beat\s+\d+)\]")

# ── L1 力学一致性 impact-006：接触点必须匹配倒地模式 ───────────────────
# 腰腹/胸肋受力 → 躯干折叠 + 双膝发软 + 退步，不能翻跟头；
# 头下脚上后翻只能是下盘（脚跟/脚踝/支撑脚）被扫掉导致。
UPPER_TORSO = [
    r"\bsolar\s+plexus\b", r"\bmidsection\b", r"\babdomen\b", r"\bstomach\b",
    r"\bchest\b", r"\bribs?\b", r"\bsternum\b", r"\btorso\b",
]
LOWER_BASE = [
    r"\bankles?\b", r"\bsupport(?:ing)?\s+(?:foot|leg|heel|ankle)\b",
    r"\b(?:right|left)\s+(?:heel|ankle)\b", r"\bheel\s+(?:and|or)\s+ankle\b",
    r"\bheel\s+is\s+kicked\b", r"\bshins?\b", r"\bcalf\b", r"\bbase\b",
    r"\bfoot\s+gone\b",
]
FLIP = [
    r"backward\s+somersault", r"backflip", r"head[- ]down,\s*feet[- ]up",
    r"launched\s+clean\s+backward",
]
# v10（2026-12-26 用户反馈「倒地太假」）：倒地只能是下盘被扫后的向后坐倒→背砸地；
# 任何 somersault/flip/roll/头着地/手撑地翻 的措辞都视为杂技式假摔。
ACRO = [
    r"somersault\w*", r"\bbackflip\b", r"\bflips?\b", r"forward\s+roll",
    r"backward\s+roll", r"headstand", r"handstand", r"cartwheel",
    r"plant\w*\s+(?:his|her)\s+(?:head|hands?)\s+(?:on|into)\s+the\s+(?:floor|planks)",
]
# v10：真正意义上「摔到地板上」的句子必须能追到同拍的下盘成因
FALL = [
    r"sits?\s+down\s+hard", r"falls?\s+(?:flat\s+)?backward",
    r"back\s+slams\s+flat\s+onto", r"slams?\s+flat\s+onto\s+the\s+(?:wooden\s+)?planks",
    r"crashes?\s+flat\s+onto\s+his\s+back", r"knocked\s+back\s+down\s+onto\s+the\s+planks",
]


def hit(pats, seg):
    return [p for p in pats if re.search(p, seg, re.I)]


def sentence_vectors(seg):
    """逐句核对「攻击部位 + 指向动词 + 目标部位」是否在同一条动作句里连成向量。"""
    full, partial = [], []
    for s in re.split(r"(?<=[.;!?;])\s+", seg):
        if not hit(AIM_VERB, s):
            continue
        p, t = hit(ATTACK_PART, s), hit(BODY_TARGET, s)
        if p and t:
            full.append(s)
        elif p or t:
            partial.append((bool(p), bool(t), s))
    return full, partial


def split_beats(text):
    return BEAT_RE.split(text)[1:]


def mechanics_errors(beats):
    """impact-006：腰腹/胸肋命中不能接后翻；凡后翻必须有下盘被扫的成因。"""
    errs = []
    for i, seg in enumerate(beats, 1):
        sents = re.split(r"(?<=[.;!?;])\s+", seg)
        for s in sents:
            flip = [p for p in FLIP if re.search(p, s, re.I)]
            if not flip:
                continue
            upper = [p for p in UPPER_TORSO if re.search(p, s, re.I)]
            lower = [p for p in LOWER_BASE if re.search(p, s, re.I)]
            if upper and not lower:
                errs.append(
                    f"第 {i} 拍：腰腹/胸肋受力（{upper[0]}）却触发后翻（{flip[0]}）— "
                    "倒地力学错配，此类翻滚只能由踢脚跟/扫支撑脚引起"
                )
            if not lower and not any(re.search(p, seg, re.I) for p in LOWER_BASE):
                errs.append(f"第 {i} 拍：出现后翻（{flip[0]}）但没有写「下盘/脚跟被踢掉」的成因")
        acro = [p for p in ACRO if re.search(p, s, re.I)]
        if acro:
            errs.append(f"第 {i} 拍：出现杂技/翻滚措辞（{acro[0]}）— v10 明令禁止 somersault/flip/roll/头手着地翻，倒地为纯向后坐倒→背砸地")
    for i, seg in enumerate(beats, 1):
        if any(re.search(p, seg, re.I) for p in FALL):
            if not any(re.search(p, seg, re.I) for p in LOWER_BASE):
                errs.append(f"第 {i} 拍：写了倒地（坐倒/背砸地）但没有同拍写明「支撑脚跟/脚踝被扫掉」的下盘成因")
    return errs


def analyze(text):
    """返回逐拍四要素明细与错误列表。"""
    errs = []
    for p in NEAR_MISS:
        m = re.search(p, text, re.I)
        if m:
            errs.append(f"打偏/擦边措辞: '{m.group(0)}'（动作没有往人身上招呼）")
    rows = []
    # v10 修正：overall_soundscape 属于音效层，不是动作段；否则最后一拍会把音效里的
    # hit/slam/contact 误判为「命中后缺反应」。
    beats = split_beats(re.split(r"overall_soundscape:", text, maxsplit=1)[0])
    if not beats:
        errs.append("无分段节拍，无法逐拍核对动作向量")
    for i, seg in enumerate(beats, 1):
        if not any(re.search(p, seg, re.I) for p in ATTACK):
            continue
        part = hit(ATTACK_PART, seg)
        target = hit(BODY_TARGET, seg)
        evade = hit(EVADE_OR_BLOCK, seg)
        direction = hit(DIRECTION, seg)
        block_part = hit(BLOCK_PART, seg)
        contact = hit(CONTACT_WORD, seg)
        deform = hit(DEFORMATION, seg)
        bal = hit(BALANCE, seg)
        disp = hit(DISPLACEMENT, seg)
        counter = hit(COUNTER_WORD, seg)
        rows.append({
            "beat": i,
            "part": bool(part), "target": bool(target),
            "evade": bool(evade), "direction": bool(direction), "block_part": bool(block_part),
            "contact": bool(contact), "deform": bool(deform), "bal": bool(bal), "disp": bool(disp),
            "counter": bool(counter),
        })
        tag = f"第 {i} 拍"
        # 1) 攻击向量：同一动作句内「部位 + 指向动词 + 目标」
        full, partial = sentence_vectors(seg)
        if not full:
            if partial:
                has_p = any(x[0] for x in partial)
                has_t = any(x[1] for x in partial)
                miss = []
                if not has_p:
                    miss.append("攻击部位（拳/掌/肘/膝/胫/脚跟/剑刃/棍头）")
                if not has_t:
                    miss.append("目标身体部位")
                errs.append(f"{tag}：动作句未连成「用什么部位→打向哪里」（缺 {'/'.join(miss) or '部位与目标不在同一句'}）")
            else:
                errs.append(f"{tag}：无完整攻击向量句（用什么部位→打向哪里）")
        # 2) 躲/挡向量：闪避须同句写「往哪里躲」，格挡须同句写「用什么部位挡」
        sents = re.split(r"(?<=[.;!?;])\s+", seg)
        evade_only = r"\bduck\w*|\bslip\w*|\bdodge\w*|\bevad\w*|\bsidestep\w*|\bste?p\s+(?:inside|outside|away|backward|crosswise)|\bpivot\w*|\blean\w*\s+back|snaps?\s+\w+\s+torso\s+sideways|rolls?\s+\w+\s+torso\s+away|\bclears?\b"
        block_only = r"\bparry\w*|\bblock\w*|lift\w*\s+\w*\s*knee|\bcatch(?:es)?\s+it\b|\bintercept\w*|turns?\s+it\s+aside|\bguard\b"
        if any(re.search(evade_only, s, re.I) for s in sents):
            if not any(re.search(evade_only, s, re.I) and hit(DIRECTION, s) for s in sents):
                errs.append(f"{tag}：写了躲闪但没在同一句写「往哪里躲」（screen-left/right、inside/outside、under、sideways…）")
        if any(re.search(block_only, s, re.I) for s in sents):
            if not any(re.search(block_only, s, re.I) and hit(BLOCK_PART, s) for s in sents):
                errs.append(f"{tag}：写了格挡但没在同一句写「用什么部位挡」（forearm/shin/knee/palm/blade…）")
        # 3) 命中反应：形变 + 失衡 + 位移
        if contact:
            need = []
            if not deform:
                need.append("身体形变")
            if not bal:
                need.append("重心破坏")
            if not disp:
                need.append("至少一步位移")
            if not (part and target):
                pass  # 已由 1) 报错
            if need:
                errs.append(f"{tag}：击中后反应不全，缺 {'/'.join(need)}")
        # 4) 反击向量：反击部位 -> 目标
        if counter and not (part and target):
            errs.append(f"{tag}：写了反击但没写清「用什么部位朝哪里反击」")
    errs.extend(mechanics_errors(beats))
    if "overall_soundscape:" in text:
        snd = text.split("overall_soundscape:", 1)[1].split("non_diegetic_music:", 1)[0]
        if not re.search(r"impact|thud|crack|collision|body|slam|shove", snd, re.I):
            errs.append("音效层没有人体/撞击实声，疑似只有空气与摩擦声")
    return rows, errs


def check(text):
    _, errs = analyze(text)
    return errs


def warnings(text):
    out = []
    for p, msg in WARN_PATTERNS:
        m = re.search(p, text, re.I)
        if m:
            out.append(f"'{m.group(0)}' -> {msg}")
    return out


def table(text):
    rows, errs = analyze(text)
    hdr = "拍 | 部位→目标 | 躲/挡 | 方向 | 形变 | 失衡 | 位移 | 反击"
    print(hdr)
    print("-" * len(hdr))
    for r in rows:
        flag = lambda b: "Y" if b else "-"
        print(f"{r['beat']:>2} | {flag(r['part'])}→{flag(r['target'])}      | "
              f"{flag(r['evade'])}     | {flag(r['direction'])}     | "
              f"{flag(r['deform'])}     | {flag(r['bal'])}     | {flag(r['disp'])}     | {flag(r['counter'])}")
    return errs


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check")
    p.add_argument("file")
    p.add_argument("--table", action="store_true")
    sub.add_parser("regress")
    args = ap.parse_args()
    if args.cmd == "check":
        text = Path(args.file).read_text(encoding="utf-8")
        errs = table(text) if args.table else check(text)
        print(f"HIT-REALITY {args.file}: {'PASS' if not errs else 'FAIL'} ({len(errs)} errors)")
        for e in errs:
            print("  -", e)
        for w in warnings(text):
            print("  [WARN]", w)
        return 1 if errs else 0
    cases = [
        ("community_a", "research/community_a_ref2va_5s.txt"),
        ("community_b", "research/community_b_ref2va_8s.txt"),
        ("v6_source", "research/tela_prompt_fight_10s_source_v6.txt"),
        ("v6b_source", "research/tela_prompt_fight_10s_source_v6b.txt"),
        ("v7_source", "research/tela_prompt_fight_10s_source_v7.txt"),
        ("v5_source", "research/tela_prompt_fight_5s_source_v5.txt"),
        ("v4_legs", "research/tela_prompt_fight_5s_legs_v4.txt"),
    ]
    for name, rel in cases:
        path = HERE.parent / rel
        if not path.exists():
            continue
        errs = check(path.read_text(encoding="utf-8"))
        print(f"[{name}] {'REJECTED' if errs else 'PASS'} | {len(errs)} errors")
        for e in errs:
            print("   -", e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
