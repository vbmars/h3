#!/usr/bin/env bash
# 路线 2（实测唯一有效的锁构图事后路线）· Tela 0.6.1 潜空间两阶段放大到 2K
# 参数出处：Tela 0.6.1 官方 §10b（--latent-upscaler，0.5.24–0.5.26 引入）
#          官方最佳画质档 2K = 1920x1088；:6+2 要求 --steps = S1+S2 = 8
# 偏离说明：无偏离；4K 为自行压测（240s / 30.62 GiB，缩回同尺寸后锐度反低于 2K），不作推荐。
# 互斥约束：与 --window-frames / --facefix / --upscaler / --denoise<1 互斥，只做 <=73 帧单窗。
# 实测：51–79 s / 23.76 GiB；小脸 ROI 拉普拉斯 119.04 -> 252.04 (+112%)；7 人站位零漂移。
# 诚实边界：24–39px 极小脸只是边缘更实，无法恢复大脸级五官（源像素上限）。
set -euo pipefail

UPSCALER="${UPSCALER:-minimax_h3_latent_upscaler_3d_conv_v1_fp16.safetensors:6+2:size=1920x1088}"
PROMPT_FILE="${PROMPT_FILE:-prompt.txt}"
START_FRAME="${START_FRAME:-start_frame.png}"
OUT_DIR="${OUT_DIR:-out_latent_2stage}"

# 上机前机械检查：:6+2 必须 --steps 8；禁止与互斥项同传
STEPS="${STEPS:-8}"
python3 - "$STEPS" "$*" <<'PY'
import sys
steps = int(sys.argv[1])
args = sys.argv[2:]
if steps != 8:
    raise SystemExit(f"拒绝执行：:6+2 要求 --steps=8，当前 {steps}")
for bad in ("--window-frames", "--facefix", "--upscaler"):
    if bad in args:
        raise SystemExit(f"拒绝执行：--latent-upscaler 与 {bad} 互斥（官方 §10b）")
print("[gate] steps=8 且无互斥项，符合官方 §10b")
PY

echo "[run] 路线 2 · 潜空间两阶段 2K（锁构图）"
tela generate \
  --latent-upscaler "$UPSCALER" \
  --steps "$STEPS" \
  --spark on --spark-warmup 0 \
  --prompt "@$PROMPT_FILE" \
  --input "$START_FRAME" \
  --output "$OUT_DIR"

echo "[验收] 与 BASE 同帧 1:1 目视；确认无第 8 人、无傻笑、桌椅与站位零漂移"
