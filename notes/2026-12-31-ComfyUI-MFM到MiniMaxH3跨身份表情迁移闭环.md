# 2026-12-31 ComfyUI-MFM → MiniMax H3 跨身份表情迁移闭环（AMD ROCm 实测）

> 面向没参与过的人：目标是把「一段真人表情视频」的**表情动作**迁移到「另一张人物照片」上，输出带目标人物肤色/发型的写实视频。本文记录从官方 GNM CPU 直套（有嘴角穿模）到社区 ComfyUI-MFM + MiniMax H3 路线跑通的完整做法、参数出处与踩坑。

## 1. 问题与路线选择

- 前置实测（见 `notes/2026-12-31-GNM表情迁移实测与社区方案.md`）：Google GNM 官方 API 可解耦 identity(253) / expression(383)，但 CPU LiteRT 全帧拟合太慢（~35s/帧），跨身份直套白膜在嘴角出现白缝/口腔穿模。
- 社区成熟路线（Alissonerdx Face Motion v1.0 + ComfyUI-MFM，1038lab ComfyUI-GNM 同思路）：源视频 → MFM 拟合 GNM v4 并渲染「蓝脸网格引导视频」→ H3 Ref2VA + Face Motion LoRA + `face_motion:` 六行提示词 → 写实成片。
- 关键优势：MFM 在 PyTorch/GPU 上执行，实测 124 帧引导仅 43.6 秒（models 8.9s / track_landmarks 10.8s / gm 0.7s / pnp 1.1s / fit 22.0s），比 CPU LiteRT 快约两个数量级；`prior_swapped_mesh` / `gmr_expression_init` 专门缓解跨身份嘴角穿模。

## 2. 参数出处（遵守【HARD 先查官方推荐】）

| 项 | 采用值 | 出处 |
|---|---|---|
| ComfyUI 版本 | master（2026-12-31），1197 节点 | 官方 ComfyUI H3 文档要求 0.30.0+，稀疏 attention 需 0.35.0+ |
| MFM 节点 | `ComfyUI-MFM` main（alisson-anjos/ComfyUI-MFM） | 官方 Face Motion v1.0 工作流 `minimax_h3_face_motion_mesh_guide_v1.0.json`（128 节点） |
| 引导分辨率 / 长度 | 672×384 / 107 帧（24fps，≈4.46s） | 官方工作流 `MiniMaxH3ReferenceToVideo` 节点 widgets `672, 384, 107, 'match'` |
| 主模型 | `minimax_h3_ref2va_pruned_int8_convrot.safetensors` (20.97GB) | 官方 H3 模板默认 |
| 文本编码器 | `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` (15.69GB) | 官方 H3 模板默认；ROCm 无原生 FP4，`comfy/ops.py` 走 emulated ops（加载时 `_full_precision_mm=True`，前向 `weight.dequantize()` 后普通 bf16 linear） |
| VAE | `minimax_h3_video_vae_fp16.safetensors` + `minimax_h3_audio_vae_fp32.safetensors` | 官方 H3 模板默认 |
| LoRA | `pika/pika_h3_flex_ref2va_v1_bf16.safetensors` (1.0) + `minimax_h3_face_motion_v1.0_ref2va_fro98_384p.safetensors` (1.0) | 官方推荐先试 `fro98`；384p 档配 384p 引导 |
| 采样 | `lcm` + `simple` + `steps=6` + `denoise=1.0` + `cfg=1.0` + `MiniMaxH3SigmaShift(12.0, 3.0)` + `seed=42` | 官方工作流 |
| 提示词 | `face_motion:` 六行固定结构（subject_definitions / detailed_description / overall_soundscape / non_diegetic_music） | 官方 Face Motion v1.0 |

## 3. 结果（目视验收通过）

- Step1 MFM：43.6s 生成 124 帧 768×432 蓝脸引导 `/workspace/ComfyUI/output/MFM/guide_expr07_00001_.mp4`（128,138 B）；用 `/usr/bin/ffmpeg -vf scale=672:384 -frames:v 107` 裁成 107 帧喂给 H3。
- Step2 H3：`Prompt executed in 235.51 seconds`，输出 `/workspace/ComfyUI/output/H3/face_motion_result_00001_.mp4`（333,020 B；672×384 / 24fps / 107 帧 / ≈4.46s / 588 kb/s）。
- 目视 6 时点对照（0.1 / 0.9 / 1.7 / 2.5 / 3.3 / 4.1s）：目标照片身份与服装/发型保持，表情序列「平静→张嘴→瞪眼嘟嘴→吐舌皱眉→大笑」与源视频同步，**无蓝脸网格泄漏、无嘴角白缝**。本机交付版按品牌规范每帧常驻「云智慧」角标。
- 成本：整个 AMD W7900D 48G 会话约 2h50m、累计 3 积分；ROCm 7.2.4 / torch 2.10.0+rocm7.2.4；`supports_int8_compute=True`、`supports_fp4_compute=False`、`comfy_kitchen==0.2.45` 带 HIP backend。

## 4. 踩坑与可复用解法（重点）

1. **网络**：`github.com` / `huggingface.co` 超时或 503；源码走 `codeload.github.com`，权重走 `hf-mirror.com`，并把 MFM 节点内硬编码 `https://huggingface.co` 替换为镜像后重启 ComfyUI。
2. **依赖**：`pip -r requirements.txt` 因不存在的 `comfyui-workflow-templates-media-assets==0.2.0.1.36` 整批回滚；改为逐行安装并跳过 torch 系列，保留 ROCm torch。
3. **ComfyUI API 的 `COMFY_AUTOGROW_V3` 展平键（最大坑）**：`object_info` 显示 `ref_images` 是 autogrow，但 API 提交时不能用 `ref_image_0`，也不能用 `{'image': [...]}` 包一层。正确写法是**点号分隔的 final_id 直接连 IMAGE 节点**：
   ```python
   '18': {'class_type': 'MiniMaxH3ReferenceToVideo', 'inputs': {
       ..., 'ref_images.ref_image_0': ['17', 0]}}
   ```
   依据 `comfy_api/latest/_io.py` 的 `Autogrow.expand_schema_for_dynamic` + `execution.py` 的 `dynamic_paths` 重组，以及节点 `execute()` 中 `for img in (ref_images or {}).values(): h, w = img.shape[1], img.shape[2]`。
4. **LoadVideo → AddGuide 类型**：`LoadVideo` 输出 `VIDEO`，`MiniMaxH3AddGuide.image` 需 `IMAGE`；中间必须加 `GetVideoComponents`（`['20', 0]` → `['21', 0]`），且 `LoadVideo` 的输入键是 `file` 不是 `video`。
5. **guide 帧数必须 ≤ 生成长度**：`MiniMaxH3AddGuide` 要求引导 clip 落在 `17k+5` 合法长度（5/22/39/56/73/90/107…）内；124 帧 guide 喂 107 帧生成会报 `A 124 frame guide clip at frame_idx 0 does not fit in the video's 107 frames`。
6. **ComfyUI 输出文件名带尾部下划线**：实际写盘为 `guide_expr07_00001_.mp4` / `face_motion_result_00001_.mp4`，不要按无下划线路径硬编码查找。
7. **终端粘贴纪律**：长命令用剪贴板 + Ctrl+V 一次发；`\n` 字面量会把 heredoc 卡在续行，且含自复制 `shutil.copyfile(guide, 同一路径)` 的旧脚本会反复覆盖修好的 guide。最终改用本地干净脚本 base64 一次落盘再执行，避免多次补丁式短命令。

## 5. 表情控制能力的边界（用户问「是否必须手机拍一段，提示词没办法」）

- **精确表情（具体动作、顺序、幅度、时点）确实靠驱动视频/引导轨，不靠提示词**。本次 4.46s 里每一次张嘴、瞪眼、吐舌都由源表情视频的 GNM mesh guide 锁定；删掉 guide 只留提示词，H3 只能按语义大致「做个表情」，时点与口型精度不可控。
- **但不必一定用手机现拍**：任何合法正脸表情视频都能走同一条 MFM→H3 链路（现有素材、网上授权视频），或用 GNM/OpenXR blendshape 参数程序化合成 guide；手机自拍只是最省事、最能精确按自己意图表演的方式。
- **提示词的有效位置**：负责身份描述、镜头、光线、背景与整体语气（`face_motion:` 六行结构），与 guide 配合而非替代 guide。
- **拍摄建议**：5–10s、正脸、固定机位、光线均匀、头发不遮挡五官、每个表情停 0.5–1s、头尽量不大幅转动；先做平静→张嘴→瞪眼/嘟嘴→皱眉/吐舌→回平静这类覆盖全脸的表情序列。

## 6. 未完与下一步

- AMD 实例仍在运行（约 3 积分），需用户决定是否销毁。
- 若要换成用户自己手机拍的表情视频：只需替换 `ComfyUI/input/expr_07_5s.mp4` 与 672×384/107 帧 guide，重跑 `h3_final.py`；参数不变。
