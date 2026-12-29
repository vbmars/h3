# 2026-12-29 · HandTie 底模在 ComfyUI 原生 Ref2VA 链路的远/中/近景对照

> 环境：NVIDIA vGPU-32GB，ComfyUI 核心 `d01a94788`，`/root/ComfyUI` 常驻进程 PID 6802（未重启、未动 `/opt/tela0522`）。底模 `handtie_v2Sing_hybrid_anatomy_turbo_int8_minmaxxed.safetensors`，无 pika LoRA。连接信息脱敏为 `<GPU_HOST>` / `<GPU_PORT>`。

## 1. 问题与背景

上一轮用 EverWorld Omni 官方剪枝 Turbo INT8（`everworld_omni_1.0_turbo_pruned_int8_convrot.safetensors`）跑通了 Ref2VA 零样本身份参考；用户要求「用 handtie 跑一次，对比远景中近景」，即保持同一参考图、同一 ComfyUI 原生 Ref2VA 链路，**只换底模与对应调度**，看不同景别下人脸身份保真度。

## 2. 先查官方与既有配方（硬约束）

- handtie safetensors header 元数据：`h3_smm_distillation_bake` = `cleantie_PikaDMAD_audiosafe_8step_bf16.safetensors` strength 1.0 → **8 步蒸馏**；952 tensors，同时含 `adaln_proj` 与 `adaln_t_table`（未剪枝 31.7 GiB 架构的 INT8 ConvRot 量化，21.5 GiB）。
- 对照 EverWorld Omni `docs/COMFYUI.md`：Omni 剪枝版把 `adaln_proj` + `time_embedder` 换成 FP32 `adaln_t_table`，配 **6 步 ManualSigmas + `lcm` + `Use Base schedule=off`**；handtie 未剪枝，**不能套 Omni 的 6 步 lcm 手动 sigma 表**，应走官方 ComfyUI 基线 `BasicScheduler(simple, 8, 1.0) + KSamplerSelect(euler) + BasicGuider`（CFG 1.0，对应 Tela 8 步蒸馏配方，无 spark 概念）。
- 上一轮已验证的 ComfyUI 0.49 Autogrow 展平键必须沿用：`ref_images.ref_image_0` / `ref_images.ref_image_1`（嵌套 dict 会被静默丢弃）。

## 3. 显存处理

提交前 ComfyUI 常驻 Omni 权重占 28162 MiB / 32760 MiB，只剩 ~4.1 GiB。调用 `POST /free {"unload_models":true,"free_memory":true}` 返回空体（解析 JSON 报 `Expecting value`，但**确实释放了常驻模型**），随后 handtie 以 `Model MiniMaxH3 prepared for dynamic VRAM loading. 21464MB Staged` 动态块加载成功，采样峰值 31956 MiB / 32760 MiB，未 OOM、未重启 ComfyUI。

## 4. 单变量对照设计

继承 `run_ref2va.py` 中已验证成功的 face03 六段式提示词与两张参考图（`<Picture 1>` = `female_lin_face_no_scarf_1024.jpg` 单人脸特写，`<Picture 2>` = `wedding_hall_spread_p0_00001_.png` 大厅锚图），`ref_image_size=max`、768×448、124 帧、seed 42、24fps、无 LoRA；**仅改 `detailed_description` 首句景别 token**，其余逐字固定：

| 档位 | 景别 token | 耗时 | 出片 |
|---|---|---|---|
| CLOSE | `[CAMERA CLOSE-UP: tight portrait, her face fills most of the frame]` | 160.8s | `EverWorld_Omni_HandTie_CLOSE_00001_.mp4` |
| MEDIUM | `[CAMERA MEDIUM SHOT: framed from the waist up]` | 155.8s | `EverWorld_Omni_HandTie_MEDIUM_00001_.mp4` |
| WIDE | `[CAMERA WIDE SHOT: full hall interior, subject small in frame]` | 140.4s | `EverWorld_Omni_HandTie_WIDE_00001_.mp4` |

## 5. 目视判分结论

- **身份保真**：CLOSE f60 正面特写五官（眼型、鼻梁、唇形、脸型、发髻与珠花）与 `<Picture 1>` 高度贴合；MEDIUM f60 半身正面仍清晰可辨；WIDE 档人物小，五官不可细判但白纱 + 红围巾 + 黑发髻锚定稳定。三档全程**无串脸、无换人、无崩脸**。
- **景别控制**：三档确实拉开层级——CLOSE 面部充满画面，MEDIUM 腰上半身且大厅内出现其他人物，WIDE 为大厅全景、人物占比很小；景别 token 单变量生效。
- **与 Omni 剪枝版对照**：Omni face03 出「红衣黑发亚洲女性走入大厅」，handtie 出「白纱 + 红围巾新娘」，**更贴合参考图的婚纱造型**，中近景五官锐度与身份一致性略胜；代价是 8 步 euler + 动态块加载，单档 140–161s，慢于 Omni 的 6 步 120.6s，且显存峰值逼近 32GB 上限（31.96 GiB）。

## 6. 可复用要点

1. handtie 可以跑 ComfyUI 原生 `MiniMaxH3ReferenceToVideo` 链路，不必依赖 Tela；但**必须换回 8 步 euler simple 调度**，不能沿用 Omni 剪枝版 6 步 lcm 手动 sigma。
2. 从 Omni 切回 handtie 前先 `POST /free` 卸常驻模型（忽略其空响应），避免 28 GiB 常驻 + 21.5 GiB 新模型直接 OOM。
3. Autogrow 展平键规则对所有 H3 参考节点通用，与底模无关。
4. 交付成片左上角常驻「云智慧」角标（768×448 按 1080p 比例缩放：h=26、x=24、y=12、opacity=0.96）。

## 7. 交付与证据

- 贴标成片：`EverWorld_Omni_HandTie_{CLOSE,MEDIUM,WIDE}_云智慧.mp4`（768×448 / 124 帧 / 5.167s / 24fps / AAC 立体声）
- 判分图：`omni_handtie_shots_compare_big.png`（参考脸 + 三档 f0/f60 1:1 对照）
