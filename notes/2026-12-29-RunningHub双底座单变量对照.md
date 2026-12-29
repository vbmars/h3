# 2026-12-29 RunningHub 双底座单变量对照（p81 everworld vs p82 handtie）

## 背景

用户给出两条 RunningHub 国际站输出（同一工作流 `2130486442573361154` 的两个输出文件，832×1504 / 24fps / 175 帧 / 7.29s / 带音轨），问哪个更好、p82 是不是 handtie。

## 关键发现：MP4 容器 `comment` tag 内嵌完整 ComfyUI prompt JSON

不必有 RunningHub API Key 也能拿到工作流参数：`ffprobe -show_format -of json` 的 `format.tags.comment` 是 JSON，其中 `prompt` 字段就是 22 节点完整 API 图（`AIGC` tag 另含 ProduceID / PropagateID，公开仓库不记原值）。

## 单变量对照结果（两版 22 个节点 ID 完全一致，仅 2 处不同）

| 节点 | p81（v1） | p82（v2） |
|---|---|---|
| `[324] UNETLoader.unet_name` | `everworld_omni_1.0_turbo_fp8_scaled.safetensors` | **`handtie_v2_core_turbo_int8_minmaxxed.safetensors`** |
| `[323] LoraLoaderModelOnly.lora_name` | `minimax_h3_ref2v_turbo_8step_v1.0_768p_comfyui_bf16.safetensors`（0.75） | **`pika_h3_flex_turbo_8step_hd_fl2va.safetensors`**（0.75） |

其余 20 节点（3 张参考图、`MiniMaxH3Unified` `mode=omni_reference` / `duration=7.0` / `mode.ref_image_size=match`、`qwen3vl_32b_minimax_h3_nvfp4_awq` CLIP、`minimax_h3_video_vae_fp16` + `audio_vae_fp32`、`er_sde`、提示词与 seed）完全相同 → **严格单变量（底座+8步 turbo LoRA 组合）对照**。

## 判读：p82（handtie 系）胜出

逐帧联系表与关键帧 1:1 目视 + 客观指标（每段 2fps 抽 15 帧）：

- 全帧锐度（拉普拉斯方差均值）：p81 16.0 vs **p82 18.3**（+14%）；人物主体区 11.4 vs **13.6**
- 动作可读性：p81 中段 1–3s 拳脚糊成红/蓝拖块、接触点不清；p82 踢击→格挡→跪地→压倒→起身每拍清楚
- 光影：p81 单一青灰冷光；p82 暖橙顶灯 + 青蓝侧光，地板/护甲质感更立体；首尾特写身份也以 p82 更稳
- 运动量（帧间差均值）：p81 34.7 vs p82 44.3，p82 动作更利落且未见双影
- 音频：p81 -20.2 dB 均值 / -1.8 dB 峰值；p82 -15.6 dB / 0.0 dB（打击感更足，贴顶需留意混音）

## 边界与注意

- p82 是 **handtie 系**，但**不是本机那份** `minimax_h3_handtie_v2Sing_hybrid_anatomy_turbo_int8_minmaxxed.safetensors`：RunningHub 用的是 `handtie_v2_core_turbo_int8_minmaxxed.safetensors`（core 版），且搭配 `pika_h3_flex_turbo_8step_hd_fl2va` LoRA 0.75，而非本机格斗三件套。
- 这条对照只证明「相同三图 omni_reference + 8 步 turbo 配置下，handtie_v2_core + pika flex 组合优于 everworld_omni_1.0 + ref2v turbo」，不能外推到本机 10 步 handtie_v2Sing 基线。
- 对照素材在 `research/rh_compare/`（`contact_all.png`、`pair_keyframes.png`、解析脚本 `meta.py`）。
