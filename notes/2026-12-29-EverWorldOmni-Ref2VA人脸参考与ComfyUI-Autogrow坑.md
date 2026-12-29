# EverWorld Omni 1.0 · Ref2VA 人脸/身份参考实测与 ComfyUI Autogrow 输入坑

## 环境
- vGPU-32GB，ComfyUI 0.49.0（核心已含 `MiniMaxH3ReferenceToVideo` / `use_adaln_curves`），PyTorch 2.9.1+cu128。
- 官方权重 `everworld_omni_1.0_turbo_pruned_int8_convrot.safetensors`（19.68 GiB，SHA256 对齐官方 `SHA256SUMS`），文本编码器 `qwen3vl_32b_minimax_h3_int8_convrot.safetensors`（本机非官方推荐 nvfp4_awq，实测可用），双 VAE `minimax_h3_video_vae_int8_convrot` + `minimax_h3_audio_vae_fp32`。
- 官方 5 套工作流 JSON 在 `/appdata/everworld_omni/workflows/`；未挂任何外部加速 LoRA。

## 参数出处（先查官方再落值）
- `docs/COMFYUI.md` §Low-VRAM Golden Stack：Turbo 6 步、`Use Base schedule=off`、起始 `768×448 / 124 帧`、`ref_image_size=match`、`ManualSigmas` 七节点 + `lcm` re-noise + CFG 1、禁叠 LightX2V/PDD Turbo LoRA。
- `docs/TECHNICAL_NOTES.md` §Inputs：REF2VA 六段式提示词 `subject_definitions / summary / retention_analysis / detailed_description / overall_soundscape / non_diegetic_music`。
- `comfy_extras/nodes_minimax_h3.py` 节点 tooltip：`ref_image_size=max` 用 2048px 短边、参考 token 贯穿每步，身份保真最高但更慢。

## 三轮单变量对照（人脸替换/身份参考效果）

| 轮次 | `<Picture 1>` 参考图 | `ref_image_size` | 参考图输入键 | 结果 |
|---|---|---|---|---|
| face01 | `01_林怡.png`（多图拼贴婚纱照，含 4 小图 + 红衣特写） | `match` | 嵌套 `ref_images:{...}`（错） | 出棕发白人女性，与参考完全不符；~10.5s/步 |
| face02 | `female_lin_face_no_scarf_1024.jpg`（单人脸特写） | `max` | 嵌套 `ref_images:{...}`（错） | 与 face01 几乎逐帧一致，仍是同一棕发女性；~10.5s/步 |
| face03 | 同上单人脸特写 | `max` | **展平 `ref_images.ref_image_0` / `ref_images.ref_image_1`** | **红衣黑发亚洲女性走入大厅前景，五官/发型/红领与参考一致，场景来自 `<Picture 2>`**；~14.4s/步，120.6s，28.17 GiB |

## 根因：ComfyUI 0.49 Autogrow 动态输入必须展平
- 官方 UI 工作流里连线显示为 `ref_images.ref_image_0` / `ref_images.ref_image_1`。
- `comfy_api/latest/_io.py` 的 `Autogrow._expand_schema_for_dynamic` 用 `expected_id = finalize_prefix(curr_prefix, name)` 检查 `live_inputs`。API 提交时若写嵌套 `"ref_images": {"ref_image_0": ["6", 0], ...}`，`expected_id` 全部不命中 → 走 `dynamic_paths_default_value = EMPTY_DICT` 分支 → 执行时 `ref_images = {}`，**参考图静默被丢弃且不报错**。
- 正确写法（API prompt 顶层键）：`"ref_images.ref_image_0": ["6", 0], "ref_images.ref_image_1": ["7", 0]`。
- **快速判据**：参考图真正生效时采样每步耗时明显上升（本例 10.5s → 14.4s），且输出文件大小与画面显著变化；若两轮换图却几乎逐帧相同，必是参考图没进模型。

## 效果与边界
- face03：`768×448 / 124 帧 / 5.167s / 24fps / 32kHz 立体声`，Turbo 6 步，120.6s，成片 `EverWorld_Omni_REF2VA_face03_云智慧.mp4`（交付版已常驻云智慧角标）。
- 身份迁移**成立但不是像素级 faceswap**：五官、黑发、红领高度贴合 `<Picture 1>`，细部仍有零样本生成漂移；首帧先延续 `<Picture 2>` 场景惯性，约第 60 帧主体走到前景。
- 素材要求：`<Picture 1>` 必须是单主体清晰图，拼贴图/合照会稀释身份锚定；开场务必先看一眼实际素材再提交。
- 另注：手写 API 时 `BasicGuider.conditioning` 取 `MiniMaxH3ReferenceToVideo` 的输出槽 0（CONDITIONING），输出槽 1 才是 LATENT（送 `SamplerCustomAdvanced.latent_image`），与官方 link 表一致。
