#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""H3/Tela 运行时 preflight（T-15 脚本化）。

依据：
  - references/pipeline-sop.md §1「L0 基线（每次开机必查，一次批处理完成）」
  - assets/fight-v11/RESTORE.md §2.1 / §2.2 / §6（2026-12-28 服务器核查）
  - TODO.md T-15（ComfyUI TELA_EXECUTABLE 丢失 + 插件 .runtime/ 存在，待用户同意停服再修）
  - 借鉴 UniVA-Skill scripts/preflight_media_runtime.py 的三态报告形态

设计纪律（用户 HARD）：
  - 远程探测合并为**单次 SSH 调用**、一次拿回全部结果；不拆成多条短命令。
  - 本脚本**只读、不修复、不停服、不改任何服务器文件**；发现问题只报 BLOCK 并给修法。
  - 真实主机/端口/凭据不写进脚本，由命令行传入；仓库保持脱敏。

状态语义：
  PASS  全部检查通过，可提交渲染
  WARN  可提交但有需注意项（队列忙 / 显存高）
  BLOCK 严禁提交（TELA_EXECUTABLE 缺失、.runtime/ 存在、插件 md5 不符、权重缺失等）

用法：
  python preflight_h3_runtime.py --host <GPU_HOST> --port <GPU_PORT> [--user root]
                                 [--identity ~/.ssh/id_ed25519] [--workflow <画布JSON>]
  python preflight_h3_runtime.py --host <GPU_HOST> --port <GPU_PORT> --json
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

# RESTORE.md §1 实部署插件 md5 基准（2026-12-28 从服务器回收核对）
PLUGIN_MD5 = {
    "backend.py": "55566f19",
    "nodes.py": "7c3d36fd",
    "runtime.py": "480e6cd9",
    "abi_worker.py": "16e447b0",
}
EXPECTED_TELA_ENV = "/opt/tela0522/bin/tela"
EXPECTED_VERSION_HINT = "0.5.22"
EXPECTED_ABI_HINT = "abi v5"
COMFY_ROOT = "/root/ComfyUI"
PLUGIN_DIR = f"{COMFY_ROOT}/custom_nodes/comfyui-h3-Tela"

# RESTORE.md §2.2 必就位权重 / LoRA / RefMod（相对 /root/ComfyUI/models/）
REQUIRED_MODELS = [
    "diffusion_models/handtie_v2Sing_hybrid_anatomy_turbo_int8_minmaxxed.safetensors",
    "diffusion_models/minimax_h3_handtie_v2Sing_hybrid_anatomy_turbo_int8_minmaxxed.safetensors",
    "text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors",
    "vae/minimax_h3_video_vae_fp16.safetensors",
    "vae/minimax_h3_audio_vae_fp32.safetensors",
    "loras/minimax-h3/H3_Combat_V2.safetensors",
    "loras/minimax-h3/H3_Fight_Flow_V2.safetensors",
    "loras/minimax-h3/Motion_Repair_V2.safetensors",
    "refmods/woman_qipao_1mp.safetensors",
    "refmods/man_suit_1mp.safetensors",
]

# 合并为单次 SSH 调用的远程只读检查脚本（纯 Python 标准库）
REMOTE_PY = r'''
import hashlib, json, os, re, subprocess, urllib.request
from pathlib import Path
R = {}
def sh(cmd, timeout=15):
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return (p.stdout or "").strip()
    except Exception as e:
        return "ERR:" + str(e)

# 1) GPU
nv = sh("nvidia-smi --query-gpu=name,memory.used,memory.total --format=csv,noheader,nounits")
R["gpu"] = nv
m = re.search(r"(\d+)\s*,\s*(\d+)", nv.replace(",", ","))
if m:
    R["gpu_used_mib"] = int(m.group(1))
    R["gpu_total_mib"] = int(m.group(2))

# 2) Tela 0.5.22 / 0.6.1
R["tela_0522_version"] = sh("/opt/tela0522/bin/tela --version", 20)
R["tela_061_exists"] = os.path.exists("/opt/tela061/bin/tela")

# 3) ComfyUI 进程 + /proc/<pid>/environ
pids = [p for p in sh("pgrep -f 'python3 main.py|ComfyUI/main.py'").split() if p.isdigit()]
R["comfy_pids"] = pids
envs = {}
for pid in pids[:3]:
    try:
        raw = Path(f"/proc/{pid}/environ").read_bytes().replace(b"\x00", b"\n").decode("utf-8", "ignore")
        envs[pid] = {"TELA_EXECUTABLE": next((l.split("=",1)[1] for l in raw.splitlines() if l.startswith("TELA_EXECUTABLE=")), None),
                     "cmdline": sh(f"tr '\\0' ' ' < /proc/{pid}/cmdline | cut -c1-240")}
    except Exception as e:
        envs[pid] = {"error": str(e)}
R["comfy_env"] = envs

# 4) 插件 .runtime + md5
pdir = "/root/ComfyUI/custom_nodes/comfyui-h3-Tela"
R["plugin_exists"] = os.path.isdir(pdir)
R["plugin_runtime_exists"] = os.path.isdir(os.path.join(pdir, ".runtime"))
md5s = {}
for f in ("backend.py", "nodes.py", "runtime.py", "abi_worker.py"):
    fp = os.path.join(pdir, f)
    if os.path.isfile(fp):
        with open(fp, "rb") as fh:
            md5s[f] = hashlib.md5(fh.read()).hexdigest()[:8]
R["plugin_md5"] = md5s

# 5) 8188 /queue
try:
    with urllib.request.urlopen("http://127.0.0.1:8188/queue", timeout=4) as resp:
        q = json.loads(resp.read().decode("utf-8"))
    R["queue_running"] = len(q.get("queue_running", []))
    R["queue_pending"] = len(q.get("queue_pending", []))
except Exception as e:
    R["queue_error"] = str(e)

# 6) 权重 / LoRA / RefMod
models_root = "/root/ComfyUI/models"
R["models_present"] = {}
for rel in __MODELS__:
    p = os.path.join(models_root, rel)
    R["models_present"][rel] = os.path.exists(p) or os.path.islink(p)

# 7) 输出目录最新文件
outs = []
for d in ("/root/ComfyUI/output/video", "/appdata/output/video"):
    try:
        fs = sorted(Path(d).glob("*.mp4"), key=lambda x: x.stat().st_mtime, reverse=True)[:3]
        outs += [{"name": f.name, "mtime": int(f.stat().st_mtime)} for f in fs]
    except Exception:
        pass
R["recent_outputs"] = outs[:6]
print("PREFLIGHT_JSON=" + json.dumps(R, ensure_ascii=False))
'''


def build_remote_py():
    return REMOTE_PY.replace("__MODELS__", repr(REQUIRED_MODELS))


def run_ssh(args):
    ssh = ["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no",
           "-o", "UserKnownHostsFile=/dev/null", "-o", "ConnectTimeout=12"]
    if args.identity:
        ssh += ["-i", os.path.expanduser(args.identity), "-o", "IdentitiesOnly=yes"]
    if args.port:
        ssh += ["-p", str(args.port)]
    ssh.append(f"{args.user}@{args.host}")
    cmd = "python3 - <<'PY_H3_PREFLIGHT'\n" + build_remote_py() + "\nPY_H3_PREFLIGHT"
    try:
        p = subprocess.run(ssh + [cmd], capture_output=True, text=True, timeout=90)
    except subprocess.TimeoutExpired:
        return None, "SSH 超时（90s）"
    except FileNotFoundError:
        return None, "本机未找到 ssh 命令"
    line = next((l for l in p.stdout.splitlines() if l.startswith("PREFLIGHT_JSON=")), None)
    if not line:
        return None, (p.stderr or p.stdout or "SSH 未返回 PREFLIGHT_JSON").strip()[:400]
    try:
        return json.loads(line[len("PREFLIGHT_JSON="):]), None
    except json.JSONDecodeError as e:
        return None, f"远程 JSON 解析失败: {e}"


def check_workflow(path):
    """可选：本地画布 JSON 校验（SOP §3：widgets_values_named 残留 + 首帧断链）。"""
    issues = []
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception as e:
        return [f"BLOCK 工作流 JSON 读取失败: {e}"]
    nodes = data.get("nodes", []) if isinstance(data, dict) else []
    named = [n.get("id") for n in nodes if isinstance(n, dict) and n.get("widgets_values_named")]
    if named:
        issues.append(f"BLOCK 画布存在 widgets_values_named 残留（节点 {named[:8]}）→ 画布显示与 API 执行会错位，先删除")
    # 首帧断链：常见首帧输入键名
    linked = []
    for n in nodes:
        if not isinstance(n, dict):
            continue
        ct = str(n.get("class_type") or n.get("type") or "")
        if re.search(r"LoadVideo|LoadImage|FirstFrame", ct, re.I):
            for inp in (n.get("inputs") or []):
                if isinstance(inp, dict) and inp.get("link") is not None and re.search(r"first|frame|image|video", str(inp.get("name", "")), re.I):
                    linked.append(n.get("id"))
    if linked:
        issues.append(f"WARN 检测到疑似首帧/参考视频连接（节点 {linked[:8]}）；v11 纯 T2V 要求首帧 link=None，续写场景请确认是否符合预期")
    return issues


def evaluate(R):
    items = []

    def add(level, key, msg):
        items.append({"level": level, "key": key, "msg": msg})

    # T-15 核心两项
    envs = R.get("comfy_env") or {}
    if not R.get("comfy_pids"):
        add("BLOCK", "comfyui", "未找到 ComfyUI 进程（先启动 8188 再提交）")
    else:
        vals = [v.get("TELA_EXECUTABLE") for v in envs.values() if isinstance(v, dict) and v.get("TELA_EXECUTABLE")]
        if not vals:
            add("BLOCK", "tela_env", "T-15 命中：ComfyUI 进程环境无 TELA_EXECUTABLE → 插件会回落自下载版本；需停服→删 .runtime→注入 env 重启（见 T-15）")
        elif any(v != EXPECTED_TELA_ENV for v in vals):
            add("BLOCK", "tela_env", f"TELA_EXECUTABLE 不是 {EXPECTED_TELA_ENV}：{vals}")
        else:
            add("PASS", "tela_env", f"TELA_EXECUTABLE={EXPECTED_TELA_ENV}")

    if R.get("plugin_runtime_exists"):
        add("BLOCK", "plugin_runtime", "T-15 命中：插件 .runtime/ 存在（误下载 0.5.26 风险）；需停服后删除，勿擅自停服，见 T-15")
    else:
        add("PASS", "plugin_runtime", "插件无 .runtime/ 误下载目录")

    ver = str(R.get("tela_0522_version") or "")
    if EXPECTED_VERSION_HINT not in ver or EXPECTED_ABI_HINT not in ver:
        add("BLOCK", "tela_version", f"/opt/tela0522/bin/tela --version 异常：{ver or '无输出'}")
    else:
        add("PASS", "tela_version", ver)

    if not R.get("plugin_exists"):
        add("BLOCK", "plugin", f"缺插件目录 {PLUGIN_DIR}")
    else:
        md5s = R.get("plugin_md5") or {}
        bad = {k: md5s.get(k) for k, exp in PLUGIN_MD5.items() if md5s.get(k) != exp}
        if bad:
            add("BLOCK", "plugin_md5", f"插件文件 md5 与实部署基准不符 {bad} → 可能已被 git pull 覆盖 57 项补丁")
        else:
            add("PASS", "plugin_md5", "插件 md5 与实部署基准一致（57 项补丁完整）")

    present = R.get("models_present") or {}
    miss = [k for k, v in present.items() if not v]
    if miss:
        add("BLOCK", "models", f"缺 {len(miss)} 个权重/LoRA/RefMod：{miss[:4]}{'...' if len(miss)>4 else ''}")
    else:
        add("PASS", "models", f"{len(present)} 个权重/LoRA/RefMod 均就位")

    qr = R.get("queue_running")
    qp = R.get("queue_pending")
    if R.get("queue_error"):
        add("BLOCK", "queue", f"8188 /queue 不可达：{R['queue_error']}")
    elif qr or qp:
        add("WARN", "queue", f"8188 队列忙：running={qr} pending={qp}（勿并发提交）")
    else:
        add("PASS", "queue", "8188 /queue 空闲")

    used = R.get("gpu_used_mib")
    total = R.get("gpu_total_mib")
    if used is not None:
        level = "WARN" if used > 20480 else "PASS"
        add(level, "gpu", f"显存 {used}/{total} MiB" + ("（占用高，留意 OOM）" if level == "WARN" else ""))
    else:
        add("WARN", "gpu", f"nvidia-smi 未读到显存数值：{R.get('gpu')}")

    status = "BLOCK" if any(i["level"] == "BLOCK" for i in items) else ("WARN" if any(i["level"] == "WARN" for i in items) else "PASS")
    return status, items


def main():
    ap = argparse.ArgumentParser(description="H3/Tela 运行时 preflight（只读、单次 SSH、T-15 脚本化）")
    ap.add_argument("--host", required=True, help="GPU 主机（真实地址不入库，由命令行传入）")
    ap.add_argument("--port", required=True, help="SSH 端口")
    ap.add_argument("--user", default="root")
    ap.add_argument("--identity", default="~/.ssh/id_ed25519", help="SSH 私钥路径；传 '' 则不指定")
    ap.add_argument("--workflow", help="可选：本地画布 JSON，检查 widgets_values_named 与首帧断链")
    ap.add_argument("--json", action="store_true", help="输出机器可读 JSON")
    args = ap.parse_args()

    R, err = run_ssh(args)
    if err:
        if args.json:
            print(json.dumps({"status": "BLOCK", "error": err}, ensure_ascii=False))
        else:
            print(f"[BLOCK] 远程探测失败：{err}")
        return 2

    status, items = evaluate(R)
    if args.workflow:
        for msg in check_workflow(args.workflow):
            lvl = msg.split()[0]
            items.append({"level": lvl, "key": "workflow", "msg": msg.split(" ", 1)[1]})
            if lvl == "BLOCK":
                status = "BLOCK"
            elif lvl == "WARN" and status == "PASS":
                status = "WARN"

    if args.json:
        print(json.dumps({"status": status, "remote": R, "items": items}, ensure_ascii=False, indent=2))
    else:
        print(f"=== H3/Tela runtime preflight : {status} ===")
        for i in items:
            print(f"  [{i['level']:5s}] {i['key']:15s} {i['msg']}")
        print("  --- 信息 ---")
        print(f"  GPU: {R.get('gpu')} | /opt/tela061: {R.get('tela_061_exists')} | 最近成片: {[o['name'] for o in R.get('recent_outputs', [])][:3]}")
        if status == "BLOCK":
            print("  修法（T-15，需用户同意后再动服务器）：停 ComfyUI → 删 .runtime/ → 注入 TELA_EXECUTABLE=/opt/tela0522/bin/tela 重启 → 复查本脚本。")
    return 0 if status != "BLOCK" else 1


if __name__ == "__main__":
    sys.exit(main())
