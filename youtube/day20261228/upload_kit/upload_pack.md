# YouTube 上传包 — 2026-12-28 全天技术研究复盘

## 文件
- 成片：`H3实战_全天复盘_串位_长片_小脸_上限_中英双语.mp4`（1920×1080 / 364.4s / 中英双语旁白 + 双语字幕 / 常驻「云智慧」角标）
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
