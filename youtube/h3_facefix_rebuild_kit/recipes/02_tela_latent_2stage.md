# 配方 02 · Tela 0.6.1 潜空间两阶段到 2K（锁构图唯一有效事后路线）

## 官方出处
Tela 0.6.1 官方 §10b（`--latent-upscaler`，0.5.24–0.5.26 引入）。最佳画质档为 **2K (`1920×1088`)**。

## 命令模板
```bash
tela generate \
  --latent-upscaler minimax_h3_latent_upscaler_3d_conv_v1_fp16.safetensors:6+2:size=1920x1088 \
  --steps 8 \
  --spark on --spark-warmup 0 \
  --prompt @prompt.txt \
  --input <start_frame.png> --output <out_dir>
```

## 硬性约束（官方）
- `:6+2` 要求 `--steps` = S1 + S2 = **8**；
- `--spark on --spark-warmup 0`；
- `--prompt` 必填（长文本用 `@file`）；
- split 与 `--window-frames` / `--facefix` / `--upscaler` / `--denoise<1` **互斥**，只做 ≤ 73 帧单窗。

## 实测结果（同一 7 人婚礼场景）
| 项 | 值 |
|---|---|
| 耗时 / 显存 | **51–79 s / 23.76 GiB** |
| 小脸 ROI 拉普拉斯 | **119.04 → 252.04（+112%）** |
| 构图 / 身份 | 7 人站位、服装、桌椅零漂移；无第 8 人、无傻笑 |
| 2K vs 4K | **2K 优于 4K**（4K 能出但缩回同尺寸后锐度反低于 2K，PSNR 24.02 dB） |
| 诚实边界 | 24–39px 极小脸只是边缘更实，**无法恢复大脸级五官** |

## 1:1 验收
`../evidence/ev_lu3s_1to1.png`（BASE vs LATENT :6+2 → 2K，同坐标放大）。
