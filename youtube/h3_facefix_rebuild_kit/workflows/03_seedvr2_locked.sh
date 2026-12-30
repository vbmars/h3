#!/usr/bin/env bash
# 路线 3 · SeedVR2-7B 事后超分（构图锁定 / 高频纹理清晰档）
# 定位：发丝、西装、花束、酒杯明显更锐、站位零漂移，耗时 285 s；
#       但同坐标 1:1 放大后远处小脸三路同样软——治纹理，不治远景小脸五官缺失。
#      要小脸真清晰请转 04_camera_stage_tokens.txt 或 02_latent_2stage.sh。
# 参数出处：本路线为实测记录（SeedVR2-7B 事后超分），非 Tela 官方推荐档；
#          具体调用命令以你本机 SeedVR2 官方仓库/ComfyUI 节点说明为准，此处不臆造 flag。
set -euo pipefail

INPUT_VIDEO="${INPUT_VIDEO:-base.mp4}"
OUT_DIR="${OUT_DIR:-out_seedvr2}"

echo "[提示] 本脚本为路线占位与验收入口；请按本机 SeedVR2-7B 官方用法填入命令。"
echo "[输入] $INPUT_VIDEO -> [输出] $OUT_DIR"
echo "[判定] 只用来提升发丝/西装/花束/酒杯等高频质感；不要指望它把 24-39px 小脸补出五官。"
echo "[验收] 同帧 1:1 目视对比 BASE / 2MP 原生 / SeedVR2-7B，证据见 ../evidence/ev_clarity_1to1.png"
