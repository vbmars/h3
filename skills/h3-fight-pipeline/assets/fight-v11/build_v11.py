# -*- coding: utf-8 -*-
"""v11：v10 实测已修好受力方向与倒地；砍掉倒地后单腿高扫（双窗下会被模型回放成第二轮打斗），改为倒地+双方喘息收尾。"""
import base64
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE / "2026" / "20261223_h3_tela_G_director_10s_source_v6.json"
BUNDLE = HERE / "deploy_source_v11_bundle.sh"
TAG = "source_v11_10s"
PROMPT = HERE / "tela_prompt_fight_10s_source_v11.txt"
WF_OUT = HERE / "2026" / "20261223_h3_tela_G_director_10s_source_v11.json"
DURATION = 10.125
FRAMES = 243
NOTE = (
    "20261223 10.125s(243帧) 源片完整动作 v11 · v10 实测修正版：受力向后 + 真实向后坐倒；去掉单腿高扫回环\n\n"
    "· v10 实测（14:34 出片）：前 4 拍一次过——低踢被挡、高扫踢胸后仰、双掌推、3.5s 被低扫踢掉脚跟→向后坐倒→背砸地\n"
    "  全部成立、无空翻；但 5.0s 后模型起身并把第 5 拍单腿高扫回放成第二轮「踢-推-再倒」→ v11 砍掉该动作\n"
    "· v11 改动：第 5 拍改为 AFTERMATH 纯收势（他留在地板单掌撑、起不来；女方退一步低护架喘气；dolly 缓停定格）\n"
    "· 四闸全过：hit_reality / impact / desmear / time_budget（窗 1.4/1.2/1.2/2.8/3.5s）\n"
    "· 768x1376 / 243帧=17*14+5 / euler 10 / 生成声音 / 首帧断链"
)

assert (FRAMES - 5) % 17 == 0
ptxt = PROMPT.read_text(encoding="utf-8").strip()
for gate in ("hit_reality_gate.py", "impact_gate.py"):
    chk = subprocess.run([sys.executable, str(HERE / gate), "check", str(PROMPT)], capture_output=True, text=True)
    assert chk.returncode == 0, f"{gate}: {chk.stdout}"
    print(gate, chk.stdout.strip().splitlines()[0])
SK = Path("C:/Users/Administrator/.workbuddy/skills/h3-fight-pipeline/scripts")
chk = subprocess.run([sys.executable, str(SK / "desmear_gate.py"), str(PROMPT)], capture_output=True, text=True)
assert chk.returncode == 0, chk.stdout
print("desmear_gate", chk.stdout.strip().splitlines()[0])
chk = subprocess.run([sys.executable, str(SK / "time_budget_gate.py"), str(PROMPT)], capture_output=True, text=True)
assert chk.returncode == 0, chk.stdout
print("time_budget_gate", [l for l in chk.stdout.splitlines() if l.startswith("TIME")][0])

wf = json.loads(BASE.read_text(encoding="utf-8"))
for n in wf["nodes"]:
    n.pop("widgets_values_named", None)
    if n["id"] == 1006:
        wv = n["widgets_values"]
        assert len(wv) == 57
        wv[1] = ptxt
        wv[4] = DURATION
        for i in n["inputs"]:
            if i["name"] == "首帧":
                i["link"] = None
    elif n["id"] == 1008:
        n["widgets_values"][0] = f"video/h3_tela_{TAG}"
    elif n["id"] == 1009:
        n["widgets_values"][0] = NOTE
assert sum(1 for n in wf["nodes"] if "widgets_values_named" in n) == 0
WF_OUT.write_text(json.dumps(wf, ensure_ascii=False, indent=2), encoding="utf-8")

files = {
    f"/root/ComfyUI/user/default/workflows/2026/{WF_OUT.name}": WF_OUT,
    f"/root/prompt_{TAG}.txt": PROMPT,
    "/root/wf_to_api.py": HERE / "wf_to_api.py",
}
lines = ["#!/bin/bash", "set -e"]
for dest, src in files.items():
    b64 = base64.b64encode(src.read_bytes()).decode()
    lines.append(f"base64 -d > {dest} <<'B64EOF'\n{b64}\nB64EOF")
lines.append(f"""
python3 /root/wf_to_api.py /root/ComfyUI/user/default/workflows/2026/{WF_OUT.name} /root/{TAG}_api.json
PID=$(python3 - <<'PYEOF'
import json, urllib.request
api = json.load(open('/root/{TAG}_api.json'))
req = urllib.request.Request('http://127.0.0.1:8188/prompt',
    data=json.dumps({{'prompt': api, 'client_id': '{TAG}'}}).encode(),
    headers={{'Content-Type': 'application/json'}})
print(json.loads(urllib.request.urlopen(req, timeout=30).read().decode())['prompt_id'])
PYEOF
)
echo "{TAG} PROMPT_ID=$PID"
""")
BUNDLE.write_bytes(("\n".join(lines)).encode("utf-8"))
print(f"OK {TAG} | {FRAMES}f={DURATION}s | prompt {len(ptxt)} chars | BUNDLE {BUNDLE.stat().st_size} bytes | CR {BUNDLE.read_bytes().count(b'\\r')}")
