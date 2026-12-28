# -*- coding: utf-8 -*-
"""生成封面、双语 SRT 与 YouTube 上传包。"""
import os, re, sys, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import engine as E

VIDEO = HERE / E.BRAND_CN.split("  ·  ")[0] if False else None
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
d.text((210, 39), " · MiniMax H3 实战", font=f(22), fill=E.MUTED)

d.text((56, 126), "一天踩完三个坑", font=f(68), fill=E.WHITE)
d.text((56, 214), "串位 · 长片崩 · 小脸糊", font=f(54), fill=E.CYAN)
d.text((58, 292), "One Day, Three Traps: Identity, Long Takes & Tiny Faces", font=f(25, F_EN), fill=(170, 188, 214))

tags = [
    ("7/7 身份闸", "首帧真锚 + 逐人座位表", E.GREEN),
    ("0.38–1.56×", "A 路线窗口化接缝", E.CYAN),
    ("2K > 4K", "潜空间两阶段上限", E.ORANGE),
]
for k, (big, sub, col) in enumerate(tags):
    x = 56 + k * 396
    d.rounded_rectangle([x, 372, x + 372, 510], radius=14, fill=(20, 30, 54), outline=col, width=3)
    d.text((x + 22, 392), big, font=f(44), fill=col)
    d.text((x + 22, 458), sub, font=f(22), fill=E.WHITE)

d.rounded_rectangle([56, 552, 1224, 650], radius=12, fill=(14, 22, 42), outline=E.VIOLET, width=2)
d.text((80, 566), "挫折 · 教训 · 官方参数纪律 · 可复用 SOP", font=f(30), fill=E.WHITE)
d.text((80, 610), "Full post-mortem, failure matrix & runnable recipes on GitHub", font=f(20, F_EN), fill=(158, 176, 204))
d.text((1020, 672), "2026-12-28", font=f(18, F_MONO), fill=E.EN_DIM)
cover = OUT / "thumbnail_全天复盘_1280x720.png"
im.save(cover)
im.save(OUT / "thumbnail_全天复盘_1280x720.jpg", "JPEG", quality=92)
print("COVER", cover)

# ---- ASS -> SRT (CN + EN) ----
def ts_ass(s):
    h, m, sec = s.split(":")
    return ("%02d:%02d:%06.3f" % (int(h), int(m), float(sec))).replace(".", ",")

def ts_srt(t):
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    return "%02d:%02d:%06.3f" % (h, m, s).replace(".", ",")

cn, en = [], []
if ASS.exists():
    for ln in ASS.read_text(encoding="utf-8-sig").splitlines():
        if not ln.startswith("Dialogue:"):
            continue
        parts = ln.split(",", 9)
        st, et, txt = parts[1], parts[2], parts[9]
        # split CN / EN line (EN begins after \N{\fs25...})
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

pack = f"""# YouTube 上传包 — 2026-12-28 全天技术研究复盘

## 文件
- 成片：`{VIDEO.name}`（1920×1080 / {dur:.1f}s / 中英双语旁白 + 双语字幕 / 常驻「云智慧」角标）
- 封面：`thumbnail_全天复盘_1280x720.jpg`（1280×720）
- 字幕：`subs_cn.srt` / `subs_en.srt`（由 ASS 双语轨转换）

## 建议标题
**AI 视频一整天踩完三个坑：串位、长片崩、小脸糊｜MiniMax H3 实战复盘（中英双语）**
EN: One Day, Three AI Video Traps: Identity Swaps, Long Takes & Tiny Faces — MiniMax H3 Post-Mortem

## 简介
Today's full technical post-mortem: same checkpoint (handtie), no LoRA, 32 GB vGPU.
We started with seven-person identity swaps, moved to chairs flying away in long clips, and spent the afternoon trying to fix tiny distant faces. Most of the value is in what got overturned:

- Identity swaps came from prompt semantic collapse + an unconnected group photo, not competing RefMods.
- Flying chairs and phantom tables came from external 5-segment concat, not a prompt typo. Route A (single render, internal windowing 141/39/warmup:2:5/local) fixed it.
- Small faces: a full chain of facefix / SeedVR2 / official 0.65 recipes failed or underdelivered. Official section 10b `--latent-upscaler :6+2` on parallel Tela 0.6.1 gave zero-side-effect sharpness at 2K — but 24–39 px faces still cannot recover large-face features.
- Resolution ceiling on this 32 GB card: 4K renders (240 s / 30.62 GB), 2K wins on sharpness (79 s / 23.76 GB).

Two hard rules written into the repo: check official recommended parameters before running anything; batch shell probes into one send.

Full notes, failure matrix, runnable recipes and 1:1 evidence: `vbmars/h3` → `notes/2026-12-28-全天技术研究过程复盘-挫折教训与可复用做法.md`

## 标签
MiniMax H3, Tela, AI video, ComfyUI, video generation, identity consistency, latent upscaler, SeedVR2, facefix, 技术复盘, AI 视频, 中英双语

## 章节（按镜头大致时间）
- 00:00 三个坑与底盘审计
- 01:00 串位根因修正与首帧真锚
- 02:00 长片路线：为什么椅子会飞走
- 03:00 A1 翻车与 A2 锁机位
- 04:00 小脸失败矩阵与两条硬纪律
- 05:00 官方 §10b 两阶段转机
- 06:00 三次对照与由近拉远终判
- 07:00 2K vs 4K 上限与抄作业
"""
(OUT / "upload_pack.md").write_text(pack, encoding="utf-8")
print("PACK OK", OUT)
