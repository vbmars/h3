#!/usr/bin/env bash
# 路线 1 · Tela 官方 --facefix（24–100px 且人脸集中）
# 参数出处：Tela docs/cli.md 官方推荐 denoise 0.55–0.75（示例 0.65）
#           + --refmod 锁身份 + --spark on + :feather=12
# 偏离说明：无偏离；严禁自造 0.45（低于官方区间，实测 PSNR 高但五官未变实）。
# 失效边界：7 人分散婚礼场景跨帧 mask 并集会铺满全幅，退化成 1920x1088 全幅重渲
#           （31.7 GiB，23 min 未落盘）；分散人群改用 02_latent_2stage.sh 或 04_camera_stage_tokens.txt。
set -euo pipefail

MODEL="${MODEL:-<tela_h3_checkpoint>}"
PROMPT_FILE="${PROMPT_FILE:-prompt.txt}"
REF_FACE="${REF_FACE:-ref_face.jpg}"
START_FRAME="${START_FRAME:-start_frame.png}"
OUT_DIR="${OUT_DIR:-out_facefix}"

# 上机前机械检查：denoise 必须落在官方推荐区间
DENOISE="${DENOISE:-0.65}"
python3 - "$DENOISE" <<'PY'
import sys
v = float(sys.argv[1])
if not (0.55 <= v <= 0.75):
    raise SystemExit(f"拒绝执行：denoise={v} 超出 Tela 官方推荐区间 0.55-0.75（示例 0.65）")
print(f"[gate] denoise={v} 在官方推荐区间内")
PY

echo "[run] 路线 1 · 官方 facefix；若具体 flag 拼写与本机 tela --help 不一致，以本机 help 为准"
tela generate \
  --model "$MODEL" \
  --prompt "@$PROMPT_FILE" \
  --facefix "denoise=${DENOISE}:feather=12" \
  --refmod "$REF_FACE" \
  --spark on \
  --input "$START_FRAME" \
  --output "$OUT_DIR"

echo "[验收] 同帧 1:1 目视 + 帧间差/首末差 + YuNet 脸高分布 + ROI 拉普拉斯/PSNR"
