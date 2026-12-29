# YouTube 上传包 — EverWorld Omni 1.0 vs HandTie 双模型 Ref2VA 比对

## 文件
- 成片：`EverWorld_Omni_vs_HandTie_双模型Ref2VA比对_中英双语.mp4`（1920×1080 / 333.1s / 中英双语旁白 + 双语字幕 / 常驻「云智慧」角标）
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
