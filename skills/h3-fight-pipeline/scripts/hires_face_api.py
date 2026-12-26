#!/usr/bin/env python3
"""hires_face_api.py — H3 小脸/细节修复第 1 步：从已锁定 L0 基线的 API 工作流派生「原生高分辨率」版本。

只改两个变量：H3 节点（BExplainsRefPackToH3 / ...RefPackToH3）的 width/height，以及 SaveVideo 的
filename_prefix。其余节点、模型、步数、seed、prompt、negative、LoRA、RefPack 一字不动——
保证是干净的单变量 A/B，不要手工在画布上重搭。

用法：
  python hires_face_api.py <baseline_api.json> --width 1888 --height 1088
      [--prefix video/wedding_chase_2mp_hires]
      [--object-info /tmp/oi.json]   # 可选：对照 /object_info 校验必填入参
      [--out derived.json]           # 默认写到基线同目录 <stem>_<W>x<H>.json
      [--allow-non-32]               # 默认强制 32 倍数（H3 分辨率必须 32 对齐）

安全约束（默认拒绝，防止把分辨率改歪）：
  - width/height 必须 32 倍数；
  - 新旧 MP 比必须在 (1.2, 2.6) 区间（1MP -> ~2MP 是 ×2，但 H3 常是 0.85–1.2MP 基线），
    否则打印警告并要求 --force。
  - 若给 --object-info，会检查派生后所有节点 required 入参齐全，并在输出里打字面 diff。
"""
import argparse
import json
import os
import sys


def find_node(api, pred):
    hits = [k for k, v in api.items() if pred(v)]
    if len(hits) != 1:
        raise SystemExit(f"ERROR: expected exactly 1 node match, got {hits}")
    return hits[0]


def is_h3_node(node):
    ct = node.get("class_type", "")
    return "RefPackToH3" in ct or "ImageToVideo" in ct or ("width" in node.get("inputs", {}) and "height" in node.get("inputs", {}) and "length" in node.get("inputs", {}))


def is_save_video(node):
    return node.get("class_type") == "SaveVideo"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("baseline")
    ap.add_argument("--width", type=int, required=True)
    ap.add_argument("--height", type=int, required=True)
    ap.add_argument("--prefix", default=None)
    ap.add_argument("--object-info", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--allow-non-32", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    if not a.allow_non_32 and (a.width % 32 or a.height % 32):
        raise SystemExit(f"ERROR: {a.width}x{a.height} must be multiples of 32 (H3 grid); 2MP 16:9 = 1888x1088, 竖屏 9:16 = 1088x1952")

    with open(a.baseline, encoding="utf-8") as f:
        api = json.load(f)

    h3 = find_node(api, is_h3_node)
    sv = find_node(api, is_save_video)
    old_w, old_h = api[h3]["inputs"]["width"], api[h3]["inputs"]["height"]
    old_mp = old_w * old_h / 1e6
    new_mp = a.width * a.height / 1e6
    ratio = new_mp / old_mp
    if not a.force and not (1.15 <= ratio <= 2.7):
        raise SystemExit(f"ERROR: MP ratio {ratio:.2f}x ({old_mp:.2f} -> {new_mp:.2f} MP) outside [1.15, 2.7]; pass --force if intentional")

    api[h3]["inputs"]["width"] = a.width
    api[h3]["inputs"]["height"] = a.height
    old_prefix = api[sv]["inputs"]["filename_prefix"]
    if a.prefix:
        api[sv]["inputs"]["filename_prefix"] = a.prefix
    elif old_prefix.endswith("_2mp_hires") is False:
        api[sv]["inputs"]["filename_prefix"] = old_prefix + "_2mp_hires"

    if a.object_info:
        oi = json.load(open(a.object_info, encoding="utf-8"))
        bad = []
        for nid, node in api.items():
            ct = node.get("class_type")
            if ct not in oi:
                bad.append((nid, ct, "UNKNOWN_CLASS"))
                continue
            req = oi[ct]["input"].get("required", {})
            for r in req:
                if r not in node.get("inputs", {}):
                    bad.append((nid, ct, "MISSING:" + r))
        print("OBJECT_INFO_CHECK bad=", bad)
        if bad:
            raise SystemExit(1)

    out = a.out or os.path.join(os.path.dirname(os.path.abspath(a.baseline)),
                                os.path.splitext(os.path.basename(a.baseline))[0] + f"_{a.width}x{a.height}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(api, f, ensure_ascii=False, indent=2)

    print(f"H3_NODE={h3} ({api[h3]['class_type']})")
    print(f"DIFF width {old_w} -> {a.width} | height {old_h} -> {a.height} | {old_mp:.2f}MP -> {new_mp:.2f}MP ({ratio:.2f}x)")
    print(f"DIFF prefix {old_prefix} -> {api[sv]['inputs']['filename_prefix']}")
    print(f"CHECK nodes_total={len(api)} steps={api.get('K',{}).get('inputs',{}).get('steps','?')} seed={api.get('K',{}).get('inputs',{}).get('seed','?')}")
    print(f"WROTE {out}")


if __name__ == "__main__":
    main()
