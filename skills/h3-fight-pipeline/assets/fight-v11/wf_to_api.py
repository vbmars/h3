# -*- coding: utf-8 -*-
"""从 ComfyUI 画布工作流 JSON 精确导出 API prompt，杜绝 widgets_values 与 API 参数错位。"""
import json, urllib.request, sys
from pathlib import Path

WF = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/root/ComfyUI/user/default/workflows/2026/20261223_h3_tela_G_director_30s_windowed.json')
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path('/root/30s_windowed_api.json')
SOCKET_TYPES = {'IMAGE', 'VIDEO', 'AUDIO', 'LATENT', 'LORA_STACK', 'MASK', 'MODEL', 'CONDITIONING'}

with urllib.request.urlopen('http://127.0.0.1:8188/object_info/DsaiH3TelaSampler', timeout=15) as r:
    info = json.load(r)['DsaiH3TelaSampler']['input']
widget_names = []
input_types = {}
for sec in ('required', 'optional'):
    for name, spec in info.get(sec, {}).items():
        t = spec[0] if isinstance(spec, list) else spec
        if isinstance(t, list):
            t = 'COMBO'
        input_types[name] = t
        if t not in SOCKET_TYPES:
            widget_names.append(name)

wf = json.loads(WF.read_text(encoding='utf-8'))
nodes = {n['id']: n for n in wf['nodes']}
FALLBACK = Path('/root/30s_windowed_api.json')
base_api = json.loads(FALLBACK.read_text(encoding='utf-8')) if FALLBACK.exists() else {}
api = {}
for n in wf['nodes']:
    sid = str(n['id'])
    if n['type'] == 'DsaiH3TelaSampler':
        api[sid] = {'class_type': n['type'], 'inputs': {}}
        for i, val in enumerate(n.get('widgets_values', [])):
            api[sid]['inputs'][widget_names[i]] = val
    else:
        prev = base_api.get(sid, {})
        api[sid] = {'class_type': n['type'], 'inputs': dict(prev.get('inputs', {}))}

s = nodes[1006]
assert len(widget_names) == len(s['widgets_values']), (len(widget_names), len(s['widgets_values']))
for i, inp in enumerate(s.get('inputs', [])):
    if inp.get('link') is None:
        continue
    link = next(l for l in wf['links'] if l[0] == inp['link'])
    src_id, src_slot = link[1], link[2]
    api['1006']['inputs'][inp['name']] = [str(src_id), src_slot]

# 其他节点的控件按 object_info 顺序精确映射（可识别时）
with urllib.request.urlopen('http://127.0.0.1:8188/object_info', timeout=20) as r:
    all_info = json.load(r)
for sid in list(api):
    if api[sid]['class_type'] not in all_info:
        del api[sid]  # 例如 Note 仅 UI 使用，API 不接受
for n in wf['nodes']:
    if n['type'] == 'DsaiH3TelaSampler' or n['type'] not in all_info:
        continue
    ti = all_info[n['type']]['input']
    names = []
    for sec in ('required', 'optional'):
        for name, spec in ti.get(sec, {}).items():
            t = spec[0] if isinstance(spec, list) else spec
            if isinstance(t, list):
                t = 'COMBO'
            if t not in SOCKET_TYPES:
                names.append(name)
    wv = n.get('widgets_values', [])
    if len(names) == len(wv):
        for k, v in zip(names, wv):
            api[str(n['id'])]['inputs'][k] = v
    else:
        print('WARN widget mismatch for', n['type'], len(names), len(wv), wv)

for n in wf['nodes']:
    sid = str(n['id'])
    wv = n.get('widgets_values', [])
    if n['type'] == 'LoadImage' and wv:
        api[sid]['inputs']['image'] = wv[0]
    elif n['type'] == 'SaveVideo' and wv:
        api[sid]['inputs']['filename_prefix'] = wv[0]
    elif n['type'] == 'CreateVideo' and wv:
        api[sid]['inputs']['fps'] = wv[0]

for link in wf['links']:
    _, src, src_slot, dst, dst_slot, typ = link
    dn = nodes[dst]
    name = dn['inputs'][dst_slot]['name']
    api[str(dst)]['inputs'][name] = [str(src), src_slot]

OUT.write_text(json.dumps(api, ensure_ascii=False, indent=2), encoding='utf-8')
print('WROTE', OUT)
for k in ['模式','宽','高','时长秒','步数','采样器','CFG','声音','显存预算','加速模式','视频VAE解码路径','调度偏移','refmod列表','分段数量','重叠帧数','窗口帧数覆盖','窗口混合参数','首帧','参考图1','参考图2','LoRA栈']:
    print(' ', k, '=', repr(api['1006']['inputs'].get(k))[:100])
print('prompt chars:', len(api['1006']['inputs']['提示词']), 'beats:', api['1006']['inputs']['提示词'].count('||') + 1)
