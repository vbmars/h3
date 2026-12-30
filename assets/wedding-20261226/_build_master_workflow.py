"""单次 SSH：按 object_info 构造完整婚礼视频生成界面工作流 + 思路 Note 节点，校验后上传并取回副本。"""
import base64
import json
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(r"C:/Users/Administrator/WorkBuddy/2026-12-26-09-59-36")
HOST = "<GPU_HOST>"
PORT = "<GPU_PORT>"

api2mp = json.loads((ROOT / "wedding_chase_2mp_compare_api.json").read_text(encoding="utf-8"))
PROMPT = api2mp["H3"]["inputs"]["prompt"]

NOTE_TEXT = """【婚礼视频生成 · 整体思路（7 人追逐 / 已实测复核）】

一、这条流解决什么
目标：7 人同框婚礼追逐，小脸不糊、手臂不拖影、身份尽量保真。
本文件 = 阶段 C「视频生成 + 2MP 重渲 + Lanczos 0.5 降回」的完整可执行图。
配套两张前置工作流：
  000_Wedding_01_Prepare_RefPacks.json（阶段 A：角色/场景 RefPack 打包）
  000_Wedding_02_FirstFrame.json（阶段 B：首帧锁身份）
  另：192 帧降密度版见 wedding_chase_long192_api.json，真 V2 Desmear 另走 <GPU_PORT_4080S> 机。

二、链路顺序（从左到右）
[0] RefPack 准备（阶段 A）：7 张设定图 → Encode H3 Image Refpack(0.3MP) → Add RefPack(role=character) → Save/Load RefPacksReferences = wedding_chase_scene.references.safetensors
[1] 首帧锁身份（阶段 B）：同一场景包出 wedding_chase_firstframe_00001_.png，7/7 身份服装全对，证明打包无误。
[2] 底座 L0（左侧 5 个 Loader）：UNET handtie_v2Sing_hybrid_anatomy_turbo_int8_minmaxxed + CLIP qwen3vl_32b_minimax_h3_int8_convrot + 视频 VAE fp16 + 音频 VAE fp32；禁 NVFP4 AWQ / pruned_int8_convrot；全程无 Turbo LoRA 节点。
[3] 条件注入 BExplainsRefPackToH3：加载场景包，<Character 1..7> 绑定 7 人，1888×1088（约 2MP）、73 帧（17×4+5）、10 步 euler、seed 42、空 negative_prompt。
[4] KSampler → VAEDecode + VAEDecodeAudio → CreateVideo(24fps, sRGB, codec=none) → SaveVideo：得到 2MP 原生成片（wedding_master_2mp_native）。
[5] Lanczos 降采样（作者后半段，本图已补回音频）：CreateVideo.VIDEO → GetVideoComponents(images + audio) → StartLoop(List) → ResizeImageMask(scale by multiplier 0.50, lanczos) → EndLoop → RebatchImages(4096) → CreateVideo(接回 GetVideoComponents.audio) → SaveVideo：得到 944×544 主线版（wedding_master_2mp_lanczos05）。
[6] 验收：爆发段起/中/收 6 帧判分卡逐帧目视；手臂、袖口、头发、手指任一处出现半透明拖尾、双影、手指融合即一票否决。

三、实测结论：哪些对、哪些不对
[对] 2MP 原生 + 关 Turbo LoRA：小脸与手臂边缘确实更干净（evidence_arm_zoom.png / wedding_2mp_vs_baseline.png）。
[对] Lanczos 0.50 降采样不伤锐度；作者演示漏接 audio，本图已补接。
[对] RefPack 首帧 7/7 身份全对（wedding_chase_firstframe_00001_.png）。
[不对] 2MP 不是拖影通用解：Cinematic + 快追逐即使 2MP 仍拉丝（wedding_contact_2mp.png）。
[不对] 2MP 不解决多人身份串位：白卫衣×2、粉开衫×2，金发背带裤与藏青百褶裙缺失（evidence_identity_clean.png）。
[不对] 本图通过判分卡 ≠ 真 desmear；真时间维 4× 修复走 V2 Desmear（4080S port <GPU_PORT_4080S> 权重），不得混账。

四、提示词纪律
禁词（含 negative_prompt）：cinematic / natural motion blur / high detail / soft focus / dreamy / slow motion。
只用正向 SHARPNESS 槽位 + locked-off 腰上中景；多人每段 ≤1 个主动作；长片用 17n+5 帧（124 / 192）把动作摊开降密度。"""

PAYLOAD = {
    "prompt": PROMPT,
    "note": NOTE_TEXT,
}

REMOTE = r'''
import base64, json, os, sys, urllib.request

def get(url, timeout=30):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))

P = json.loads(base64.b64decode("__PAYLOAD_B64__").decode("utf-8"))
oi = get("http://<LOCAL_HOST>:8188/object_info")

BASE = "STRING INT FLOAT BOOLEAN COMBO COMFY_DYNAMICCOMBO_V3".split()

def specs(ctype):
    info = oi[ctype]["input"]
    out = []
    for sec in ("required", "optional"):
        for name, spec in (info.get(sec) or {}).items():
            t = spec[0]
            opts = spec[1] if len(spec) > 1 else {}
            kind = "COMBO" if isinstance(t, list) else t
            force = isinstance(opts, dict) and bool(opts.get("forceInput"))
            is_widget = (kind in BASE) and not force
            default = None
            if isinstance(opts, dict) and "default" in opts:
                default = opts["default"]
            elif kind == "COMBO" and t:
                default = t[0]
            out.append(dict(name=name, kind=kind, widget=is_widget, default=default, opts=opts))
    return out

def out_specs(ctype):
    raw = oi[ctype].get("output", [])
    res = []
    for i, item in enumerate(raw):
        if isinstance(item, (list, tuple)):
            res.append((str(item[0]), str(item[1])))
        else:
            res.append(("OUT_" + str(i), str(item)))
    return res

# ---- 节点定义：id -> (type, pos, size, widgets_by_name, title, force_input_widgets) ----
NODES = {
 2: ("UNETLoader", [0, 700], [320, 120],
     {"unet_name": "handtie_v2Sing_hybrid_anatomy_turbo_int8_minmaxxed.safetensors", "weight_dtype": "default"}, None, set()),
 3: ("CLIPLoader", [0, 860], [320, 120],
     {"clip_name": "qwen3vl_32b_minimax_h3_int8_convrot.safetensors", "type": "minimax", "weight_dtype": "default"}, None, set()),
 4: ("VAELoader", [0, 1020], [320, 120], {"vae_name": "minimax_h3_video_vae_fp16.safetensors"}, None, set()),
 5: ("VAELoader", [0, 1180], [320, 120], {"vae_name": "minimax_h3_audio_vae_fp32.safetensors"}, "Audio VAE", set()),
 6: ("BExplainsLoadRefPacksReferences", [0, 1340], [320, 110],
     {"filename": "wedding_chase_scene.references.safetensors"}, None, set()),
 7: ("BExplainsRefPackToH3", [400, 700], [520, 520],
     {"prompt": P["prompt"], "negative_prompt": "", "width": 1888, "height": 1088, "length": 73,
      "auto_outfit": False, "log_performance": True, "compress_motion": False, "allow_raw_prompt": False,
      "generation_mode": "Video"},
     "RefPack -> H3 (2MP / 73f)", {"prompt","negative_prompt","width","height","length","auto_outfit","log_performance","compress_motion","allow_raw_prompt"}),
 8: ("KSampler", [1000, 700], [300, 300],
     {"seed": 42, "steps": 10, "cfg": 1.0, "denoise": 1.0, "sampler_name": "euler", "scheduler": "simple"},
     None, set()),
 9: ("VAEDecode", [1360, 700], [240, 100], {}, None, set()),
 10: ("VAEDecodeAudio", [1360, 860], [240, 100], {}, None, set()),
 11: ("CreateVideo", [1660, 700], [300, 190],
     {"fps": 24, "bit_depth": "auto", "color_space": "sRGB", "chroma_subsampling": "auto", "codec": "none"},
     "2MP Native Video", set()),
 12: ("SaveVideo", [2020, 700], [360, 220],
     {"filename_prefix": "video/wedding_master_2mp_native", "format": "auto", "codec": "auto"}, None, set()),
 13: ("GetVideoComponents", [1660, 1020], [280, 160], {}, None, set()),
 14: ("StartLoop", [2020, 1020], [280, 180], {"mode": "List", "cache_iterations": False}, None, set()),
 15: ("ResizeImageMaskNode", [2360, 1020], [320, 190],
     {"resize_type": "scale by multiplier", "multiplier": 0.50, "scale_method": "lanczos"}, None, set()),
 16: ("EndLoop", [2740, 1020], [280, 150], {"accumulate": False}, None, set()),
 17: ("RebatchImages", [3080, 1020], [260, 110], {"batch_size": 4096}, None, set()),
 18: ("CreateVideo", [3380, 1020], [300, 190],
     {"fps": 24, "bit_depth": "auto", "color_space": "sRGB", "chroma_subsampling": "auto", "codec": "none"},
     "Lanczos 0.5 + Audio", set()),
 19: ("SaveVideo", [3740, 1020], [360, 220],
     {"filename_prefix": "video/wedding_master_2mp_lanczos05", "format": "auto", "codec": "auto"}, None, set()),
}

# 连线: (src_id, out_name_or_slot) -> (dst_id, dst_field)
WIRES = [
 (2, "MODEL", 7, "model"),
 (3, "CLIP", 7, "clip"),
 (4, "VAE", 7, "vae"),
 (6, 0, 7, "references"),
 (7, 0, 8, "model"),
 (7, 1, 8, "positive"),
 (7, 2, 8, "negative"),
 (7, 3, 8, "latent_image"),
 (8, "LATENT", 9, "samples"),
 (7, 5, 9, "vae"),
 (8, "LATENT", 10, "samples"),
 (5, "VAE", 10, "vae"),
 (9, "IMAGE", 11, "images"),
 (10, "AUDIO", 11, "audio"),
 (11, "VIDEO", 12, "video"),
 (11, "VIDEO", 13, "video"),
 (13, "IMAGE", 14, "list"),
 (14, 3, 15, "input"),
 (15, 0, 16, "output_value"),
 (14, 4, 16, "next_iteration_value"),
 (16, 0, 17, "images"),
 (17, "IMAGE", 18, "images"),
 (13, "AUDIO", 18, "audio"),
 (18, "VIDEO", 19, "video"),
]

def find_out(ctype, name):
    outs = out_specs(ctype)
    if isinstance(name, int):
        return name, outs[name][0], outs[name][1]
    for i, (oname, otype) in enumerate(outs):
        if oname == name or otype == name:
            return i, oname, otype
    return None

def find_in(ctype, name):
    s = specs(ctype)
    for x in s:
        if x["name"] == name:
            return x
    # 模糊匹配：按序号退化
    return None

# 构造节点骨架
nodes = {}
for nid, (ctype, pos, size, wvals, title, fin) in NODES.items():
    if ctype not in oi:
        print("ERR_MISSING_NODE", ctype, file=sys.stderr)
        sys.exit(3)
    sp = specs(ctype)
    ins = []
    wv = []
    wvn = {}
    for x in sp:
        n = x["name"]
        if x["widget"] and n not in fin:
            val = wvals.get(n, x["default"])
            wv.append(val)
            wvn[n] = val
        else:
            entry = {"name": n, "type": x["kind"], "link": None}
            if x["widget"] and n in fin:
                entry["widget"] = {"name": n}
                wvn[n] = wvals.get(n, x["default"])
            ins.append(entry)
    os_ = [{"name": on, "type": ot, "links": [], "slot_index": i} for i, (on, ot) in enumerate(out_specs(ctype))]
    node = {"id": nid, "type": ctype, "pos": pos, "size": size, "flags": {}, "order": 0, "mode": 0,
            "inputs": ins, "outputs": os_, "properties": {"Node name for S&R": ctype},
            "widgets_values": wv, "widgets_values_named": wvn}
    if title:
        node["title"] = title
    nodes[nid] = node

OUT_NAMES = {
 6: ["references"],
 7: ["model", "positive", "negative", "latent", "reference_map_and_prompt", "vae"],
}
for nid, names in OUT_NAMES.items():
    for i, nm in enumerate(names):
        nodes[nid]["outputs"][i]["name"] = nm

# ComfyUI 0.49 动态类型节点：按 UI 实际端口手工定型（与作者演示帧 hd_710 一致）
MATCH = "COMFY_MATCHTYPE_V3"
nodes[14]["inputs"] = [{"name": "list", "type": "IMAGE", "link": None}]
nodes[14]["outputs"] = [
    {"name": "iteration_index", "type": "INT", "links": [], "slot_index": 0},
    {"name": "is_first", "type": "BOOLEAN", "links": [], "slot_index": 1},
    {"name": "is_last", "type": "BOOLEAN", "links": [], "slot_index": 2},
    {"name": "current_iteration", "type": MATCH, "links": [], "slot_index": 3},
    {"name": "next_iteration_value", "type": MATCH, "links": [], "slot_index": 4},
]
nodes[14]["widgets_values"] = ["List", False]
nodes[14]["widgets_values_named"] = {"mode": "List", "cache_iterations": False}

nodes[15]["inputs"] = [{"name": "input", "type": MATCH, "link": None}]
nodes[15]["outputs"] = [{"name": "resized", "type": MATCH, "links": [], "slot_index": 0}]
nodes[15]["widgets_values"] = ["scale by multiplier", 0.50, "lanczos"]
nodes[15]["widgets_values_named"] = {"resize_type": "scale by multiplier", "multiplier": 0.50, "scale_method": "lanczos"}

nodes[16]["inputs"] = [
    {"name": "output_value", "type": MATCH, "link": None},
    {"name": "next_iteration_value", "type": MATCH, "link": None},
]
nodes[16]["outputs"] = [{"name": "output_value", "type": MATCH, "links": [], "slot_index": 0}]
nodes[16]["widgets_values"] = [False]
nodes[16]["widgets_values_named"] = {"accumulate": False}

# 思路 Note 节点（前端内置）
NOTE = {"id": 1, "type": "Note", "pos": [0, 0], "size": [1180, 640], "flags": {}, "order": 0, "mode": 0,
        "inputs": [], "outputs": [], "title": "婚礼视频生成 · 整体思路（含实测结论）",
        "properties": {"Node name for S&R": "Note"}, "widgets_values": [P["note"]]}

links = []
bad = []
for src_id, out_key, dst_id, in_name in WIRES:
    stype = NODES[src_id][0]
    dtype = NODES[dst_id][0]
    o = find_out(stype, out_key)
    if o is None:
        bad.append(("OUT", src_id, stype, out_key, [x[0] + "/" + x[1] for x in out_specs(stype)]))
        continue
    slot, oname, otype = o
    target = None
    for inp in nodes[dst_id]["inputs"]:
        if inp["name"] == in_name:
            target = inp
            break
    if target is None:
        cand = [x["name"] for x in specs(dtype) if not x["widget"]]
        bad.append(("IN", dst_id, dtype, in_name, cand))
        continue
    lid = len(links) + 1
    links.append([lid, src_id, slot, dst_id, nodes[dst_id]["inputs"].index(target), otype])
    target["link"] = lid
    nodes[src_id]["outputs"][slot]["links"].append(lid)

# 必填 widget 校验
for nid, (ctype, pos, size, wvals, title, fin) in NODES.items():
    for x in specs(ctype):
        if x["widget"] and x["name"] not in nodes[nid]["widgets_values_named"]:
            bad.append(("WIDGET", nid, ctype, x["name"]))

print("BAD_COUNT", len(bad), bad[:12], file=sys.stderr)
if bad:
    sys.exit(4)

all_nodes = [NOTE] + [nodes[k] for k in sorted(nodes)]
wf = {"last_node_id": 20, "last_link_id": len(links),
      "nodes": all_nodes, "links": links,
      "groups": [
        {"id": 1, "title": "整体思路 / 实测结论（先看这个 Note）", "bounding": [-40, -40, 1240, 700], "color": "#3f7893", "font_size": 24},
        {"id": 2, "title": "阶段 C1 · L0 底座 + RefPack → 2MP 原生生成", "bounding": [-40, 660, 2440, 320], "color": "#8a4b38", "font_size": 24},
        {"id": 3, "title": "阶段 C2 · Lanczos 0.50 降采样 + 音频回接", "bounding": [1620, 980, 2540, 320], "color": "#4a6b45", "font_size": 24},
      ],
      "config": {}, "extra": {"ds": {"scale": 0.55, "offset": [40, 40]}}, "version": 0.4}

path = "/root/ComfyUI/user/default/workflows/000_Wedding_00_Master_Pipeline.json"
with open(path, "w", encoding="utf-8") as f:
    json.dump(wf, f, ensure_ascii=False, indent=2)
print("WROTE", path, "bytes=", os.path.getsize(path), "nodes=", len(wf["nodes"]), "links=", len(wf["links"]), file=sys.stderr)
print("B64:WF:" + base64.b64encode(json.dumps(wf, ensure_ascii=False).encode("utf-8")).decode("ascii"))
'''.replace("__PAYLOAD_B64__", base64.b64encode(json.dumps(PAYLOAD, ensure_ascii=False).encode("utf-8")).decode("ascii"))

cmd = ["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no",
       "-p", PORT, "root@" + HOST, "python3", "-"]
t0 = time.time()
print("DISPATCH single SSH ->", HOST, PORT, flush=True)
p = subprocess.run(cmd, input=REMOTE, text=True, capture_output=True, encoding="utf-8", errors="replace")
print("ELAPSED_SEC", round(time.time() - t0, 1), "EXIT", p.returncode, flush=True)
if p.stderr:
    print("--- REMOTE LOG ---", flush=True)
    print(p.stderr, flush=True)

saved = False
for line in (p.stdout or "").splitlines():
    if line.startswith("B64:WF:"):
        data = base64.b64decode(line.split(":", 2)[2].strip())
        dst = ROOT / "workflows_ui" / "000_Wedding_00_Master_Pipeline.json"
        dst.write_bytes(data)
        saved = True
        print("LOCAL_COPY", dst, len(data), flush=True)
    elif line.strip():
        print("STDOUT:", line[:300], flush=True)

# 离线再做一次结构自检
if saved:
    wf = json.loads((ROOT / "workflows_ui" / "000_Wedding_00_Master_Pipeline.json").read_text(encoding="utf-8"))
    note = [n for n in wf["nodes"] if n["type"] == "Note"]
    dangling = [l for l in wf["links"] if l[1] not in {n["id"] for n in wf["nodes"]} or l[3] not in {n["id"] for n in wf["nodes"]}]
    print("SELF_CHECK note_nodes=", len(note), "note_chars=", len(note[0]["widgets_values"][0]) if note else 0,
          "dangling_links=", len(dangling), flush=True)
else:
    sys.exit(p.returncode or 9)
