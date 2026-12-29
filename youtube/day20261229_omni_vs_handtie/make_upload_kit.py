# -*- coding: utf-8 -*-
"""生成封面、双语 SRT 与 YouTube 上传包。"""
import os, re, sys, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import engine as E

cands = sorted(HERE.glob("*.mp4"), key=lambda p: p.stat().st_mtime, reverse=True)
VIDEO = cands[0]
ASS = HERE / "tech_video" / "subs.ass"
OUT = HERE / "upload_kit"
OUT.mkdir(exist_ok=True)

F_BD = "C:/Windows/Fonts/msyhbd.ttc"
F_EN = "C:/Windows/Fonts/segoeuib.ttf"
F_MONO = "C:/Windows/Fonts/consola.ttf"
def f(sz, p=F_BD): return ImageFont.truetype(p, sz)

# ---- Cover 1280x720 ----
im = Image.new("RGB", (1280, 720), (10, 15, 30))
d = ImageDraw.Draw(im)
for y in range(720):
    t = y / 720
    d.line([(0, y), (1280, y)], fill=(int(10 + 14 * t), int(15 + 16 * t), int(30 + 28 * t)))
d.rectangle([0, 0, 1280, 8], fill=E.CYAN)
for x in range(0, 1280, 80):
    d.line([(x, 0), (x, 720)], fill=(26, 36, 62))
for y in range(0, 720, 80):
    d.line([(0, y), (1280, y)], fill=(26, 36, 62))

lg = Image.open(HERE / "assets" / "logo_yunzhihui.png").convert("RGBA").resize((56, 34), Image.LANCZOS)
im.paste(lg, (56, 34), lg)
d.text((124, 34), "云智慧", font=f(25), fill=E.WHITE)
d.text((210, 39), " · EverWorld Omni vs HandTie", font=f(22), fill=E.MUTED)

d.text((56, 126), "两种 H3 底模，谁更贴合参考脸？", font=f(56), fill=E.WHITE)
d.text((56, 210), "Omni 剪枝 6 步  vs  HandTie 8 步蒸馏", font=f(42), fill=E.CYAN)
d.text((58, 286), "Same Ref2VA Pipeline · Close / Medium / Wide · Identity & VRAM", font=f(24, F_EN), fill=(170, 188, 214))

tags = [
    ("19.68 GiB", "Omni AdaLN 剪枝 · 6 步 lcm", E.CYAN),
    ("21.5 GiB", "HandTie 8 步蒸馏 · euler", E.GREEN),
    ("28.17 GiB", "Omni 120.6s / HandTie 140–161s", E.ORANGE),
]
for k, (big, sub, col) in enumerate(tags):
    x = 56 + k * 396
    d.rounded_rectangle([x, 372, x + 372, 510], radius=14, fill=(20, 30, 54), outline=col, width=3)
    d.text((x + 22, 392), big, font=f(44), fill=col)
    d.text((x + 22, 458), sub, font=f(20), fill=E.WHITE)

d.rounded_rectangle([56, 552, 1224, 650], radius=12, fill=(14, 22, 42), outline=E.VIOLET, width=2)
d.text((80, 566), "Autogrow 展平键坑 · 远中近景单变量 · 远景小脸边界", font=f(29), fill=E.WHITE)
d.text((80, 610), "Recipes, evidence and gotchas on GitHub: vbmars/h3", font=f(20, F_EN), fill=(158, 176, 204))
d.text((1020, 672), "2026-12-29", font=f(18, F_MONO), fill=E.EN_DIM)
cover = OUT / "thumbnail_Omni_vs_HandTie_1280x720.png"
im.save(cover)
im.save(OUT / "thumbnail_Omni_vs_HandTie_1280x720.jpg", "JPEG", quality=92)
print("COVER", cover)

# ---- ASS -> SRT (CN + EN) ----
def ts_ass(s):
    h, m, sec = s.split(":")
    return ("%02d:%02d:%06.3f" % (int(h), int(m), float(sec))).replace(".", ",")

cn, en = [], []
if ASS.exists():
    for ln in ASS.read_text(encoding="utf-8-sig").splitlines():
        if not ln.startswith("Dialogue:"):
            continue
        parts = ln.split(",", 9)
        st, et, txt = parts[1], parts[2], parts[9]
        m = re.split(r"\\N\{\\fs25[^}]*\}", txt, maxsplit=1)
        c = m[0].replace("\\N", "\n")
        e = re.sub(r"\{[^}]*\}", "", m[1]).replace("\\N", "\n") if len(m) > 1 else ""
        cn.append((st, et, c))
        if e.strip():
            en.append((st, et, e))

def write_srt(path, cues):
    with open(path, "w", encoding="utf-8") as f:
        for i, (st, et, txt) in enumerate(cues, 1):
            f.write("%d\n%s --> %s\n%s\n\n" % (i, ts_ass(st), ts_ass(et), txt))

write_srt(OUT / "subs_cn.srt", cn)
write_srt(OUT / "subs_en.srt", en)
print("SRT cues:", len(cn), len(en))

dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "default=nw=1:nk=1", str(VIDEO)], capture_output=True, text=True).stdout.strip())
print("VIDEO", VIDEO.name, "dur=%.1fs" % dur, "size=%.1fMB" % (VIDEO.stat().st_size / 1e6))

pack = f"""# YouTube 上传包 — EverWorld Omni 1.0 vs HandTie 双模型 Ref2VA 比对

## 文件
- 成片：`{VIDEO.name}`（1920×1080 / {dur:.1f}s / 中英双语旁白 + 双语字幕 / 常驻「云智慧」角标）
- 封面：`thumbnail_Omni_vs_HandTie_1280x720.jpg`（1280×720）
- 字幕：`subs_cn.srt` / `subs_en.srt`

## 建议标题
**两种 H3 底模实测对比：EverWorld Omni 剪枝 6 步 vs HandTie 8 步蒸馏｜Ref2VA 人脸参考 + 远中近景（中英双语）**
EN: EverWorld Omni Pruned vs HandTie 8-Step Distill — Head-to-Head Ref2VA Identity Test (Bilingual)

## 简介
Same references, same prompt, same resolution — only the checkpoint and its matching official schedule changed.

- **EverWorld Omni 1.0 pruned Turbo INT8** (19.68 GiB): AdaLN-curve pruned, 6-step lcm, `Use Base schedule=off`, 120.6 s / 28.17 GiB. Red-outfit black-haired woman; identity transfer succeeded but wardrobe drifted from the veil-and-scarf reference.
- **HandTie 8-step distill** (21.5 GiB): unpruned INT8 ConvRot with `adaln_proj` + `adaln_t_table`, so it uses the official ComfyUI baseline `BasicScheduler(simple, 8, 1.0) + euler + BasicGuider`. 140.4–160.8 s across close/medium/wide, 31.96 / 32 GiB peak. Veil + red scarf + black updo stayed locked; no identity swaps or collapse.

Also covered: the ComfyUI 0.49 Autogrow flattened-key pitfall (`ref_images.ref_image_0`, nested dicts are silently ignored), `POST /free` before switching checkpoints, and the honest boundary on tiny distant faces — no latent upscaler or facefix was used in this test; the validated fix is Tela 0.6.1 `:6+2:size=1920x1088`.

Full notes, prompts and 1:1 evidence: `vbmars/h3`
- `notes/2026-12-29-EverWorldOmni-Ref2VA人脸参考与ComfyUI-Autogrow坑.md`
- `notes/2026-12-29-HandTie底模Ref2VA远景中景近景对照.md`

## 标签
EverWorld Omni, MiniMax H3, HandTie, ComfyUI, Tela, Ref2VA, identity reference, AI video, 6-step Turbo, 8-step distillation, 中英双语, 技术对比

## 章节
- 00:00 两位选手与测试底盘
- 02:00 Autogrow 展平键坑与 /free 腾显存
- 03:00 Omni 6 步实测
- 04:00 HandTie 近 / 中 / 远三档
- 06:00 同帧 1:1 与硬数据对照
- 08:00 远景小脸边界与选型建议
"""
(OUT / "upload_pack.md").write_text(pack, encoding="utf-8")
print("PACK OK", OUT)
