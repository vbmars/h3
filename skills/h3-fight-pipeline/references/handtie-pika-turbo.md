# handtie + Pika H3 Flex Turbo 8 步用法归一（2026-12-29）

> 面向新会话：把 handtie 系底座与 Pika 8 步 turbo LoRA 的**官方推荐配方**、**RunningHub 实跑配方**与**本机基线边界**分开写清，
> 避免「把社区/云端实跑值当成官方推荐」或「把 handtie_v2_core 当成机上的 handtie_v2Sing」。
> 参数出处已按【HARD 纪律：参数先查官方推荐】核对（Pika-Labs `Pika-H3-Flex-Turbo-LoRA` 官方模型卡，ModelScope/HF 镜像，2026-11-03 更新）。

## 1. 先分清三个 handtie / 两套配方

| 名称 | 来源 | 说明 |
|---|---|---|
| `handtie_v2_core_turbo_int8_minmaxxed.safetensors` | RunningHub p82 工作流 `[324]` | **handtie 系 core 版**，已 turbo int8；配 `pika_h3_flex_turbo_8step_hd_fl2va` 0.75 |
| `minimax_h3_handtie_v2Sing_hybrid_anatomy_turbo_int8_minmaxxed.safetensors` | 本机 GPU 服务器 `models/diffusion_models/`（22.5GB，软链自 `handtie_v2Sing_...`） | 本机 G 版基线，**v2Sing hybrid anatomy 版**；10 步 euler / CFG 1.0 + 格斗三件套 LoRA（0.65/0.5/0.25） |
| `everworld_omni_1.0_turbo_fp8_scaled.safetensors` | RunningHub p81 工作流 `[324]` | 对照组底座，非 handtie；配 `minimax_h3_ref2v_turbo_8step_v1.0_768p_comfyui_bf16` 0.75 |

**不可互换**：p82 用 core 版不等于本机用 v2Sing 版；两者都叫 handtie，但权重文件、配套 LoRA 与步数不同。

## 2. 官方推荐配方（Pika-Labs 模型卡，先查再上机）

7 个单文件 LoRA，按「变换器 → 步数 → 体积」选型：

| 文件 | 变换器 / 步数 | 定位 |
|---|---|---|
| `pika_h3_flex_turbo_2step_draft_ref2va.safetensors` | Ref2VA / 2 | **仅草稿**，快速试构图/动作，偶发场景崩坏 |
| `pika_h3_flex_turbo_4step_fl2va.safetensors` | FL2VA / 4 | 速度优先量产（T2V/I2V） |
| `pika_h3_flex_turbo_4step_ref2va.safetensors` | Ref2VA / 4 | 速度 + 多参考图身份一致（Singularity 推荐组合） |
| `pika_h3_flex_turbo_8step_hd_fl2va.safetensors` | FL2VA / 8 | 最高画质（T2V/I2V） |
| `pika_h3_flex_turbo_8step_hd_ref2va.safetensors` | Ref2VA / 8 | 最高画质 + 多参考身份 |
| `*_4step_*_lite_r32.safetensors` | 4 / 0.31GB | rank-32 压缩，保留 96.1% 谱能量 |

**官方参数（ComfyUI）**：
- `LoraLoaderModelOnly` 强度 **1.0**（Flex 风格已烘焙：2/4 步 0.5、8 步 HD 0.6）
- steps 与文件名严格匹配（2 / 4 / 8；8 步 HD 文件 6–8 步均可）
- **CFG 1.0**（蒸馏模型锁死 1.0，拉高会过饱和/发灰）
- sampler `euler` / `lcm` / `res_multistep`，scheduler `simple`
- flow shift：视频 **6.0**（FL2VA）/ **12.0**（Ref2VA），音频 **3.0**
- 音频在 <6 步会劣化，最终成片至少 4 步；**不要在 2/4 步文件上再叠加强风格/运动 LoRA**

官方实测加速（848×480 / 121 帧 / 立体声，同底座同种子）：H200 4 步 40s vs 官方 6 步 60s（1.5×），A100 66s vs 109.3s（1.66×）；2 步草稿约 25s；8 步 HD 70s（画质优先）。提速全部来自推理次数减少，非单步变快。

## 3. RunningHub p82 实跑配方（来自 MP4 `comment` tag 内嵌的 22 节点 JSON）

p82 与 p81 是严格单变量对照（22 节点 ID 一致，仅底座与 turbo LoRA 两处不同；详见 `notes/2026-12-29-RunningHub双底座单变量对照.md`）。

p82 实际配置：
- `[324] UNETLoader`：`handtie_v2_core_turbo_int8_minmaxxed.safetensors`
- `[323] LoraLoaderModelOnly`：`pika_h3_flex_turbo_8step_hd_fl2va.safetensors`，**strength_model=0.75**
- `[270] MiniMaxH3Unified`：`mode=omni_reference`、`duration=7.0`、`mode.ref_image_size=match`，3 张参考图
- `[115] ResolutionSelector`：9:16、1.2MP、32 倍数；`[328] SamplerCustomAdvanced` + `[331] BasicGuider`（`[316] ConditioningZeroOut` → 等效 CFG 1.0）+ `[329] RandomNoise` + `[332] er_sde`
- `[207] MiniMaxH3SigmaShift`：`shift_video=12.2`、`shift_audio=3.0`
- `[326] ManualSigmas`：`1, .9882, .973, .9524, .9231, .878, .8, .6316, .4737, .1579, 0`（**10 次评估**）
- `[128] qwen3vl_32b_minimax_h3_nvfp4_awq`、`[119] minimax_h3_video_vae_fp16`、`[120] minimax_h3_audio_vae_fp32`、`[325] BlockSparseAttention(sol-attn, tau=1.3, extra_tokens=256)`、`[160] SageAttentionPatch`

**与官方推荐的偏离（必须显式标注，勿当作官方值照抄）**：
1. LoRA 强度 **0.75**（官方推荐 1.0）；
2. 文件名标 8step，实际 `ManualSigmas` 为 **10 步**采样（官方 8 步 HD 推荐 6–8 步）；
3. 采样器 `er_sde` 配 `ManualSigmas`（官方推荐 euler/lcm/res_multistep + simple）；
4. `shift_video=12.2` 属 Ref2VA 区间（12.0），而文件名是 FL2VA 变体（官方 FL2VA 推荐 6.0）——因工作流是 `omni_reference` 三图模式，按参考图分支取值。

> 这些是 RunningHub 线上已跑出好片的**实测值**，不是官方推荐；本机若照搬需先说明理由并获用户认可。

## 4. 实跑对照结论（832×1504 / 24fps / 175f / 7.29s）

| 指标 | p81 everworld + ref2v turbo | p82 handtie_v2_core + pika 8step HD |
|---|---|---|
| 全帧锐度（拉普拉斯方差均值） | 16.0 | **18.3**（+14%） |
| 人物主体区锐度 | 11.4 | **13.6** |
| 动作可读性 | 1–3s 中段糊、拳脚拖块 | 踢击→格挡→跪地→压倒→起身清楚 |
| 光影 / 身份 | 单一冷光、首尾略糊 | 暖橙+青蓝、首尾特写更稳 |
| 音频 | -20.2 dB 均值 | -15.6 dB（打击更足，峰值贴顶） |

**结论**：同提示词/同参考图/同 seed 下，handtie_v2_core + pika 8step HD 组合明显胜出；用户本地加 pika 8 步后也反馈速度明显提升，与官方「少步蒸馏大幅提速」的机制一致。

## 5. 归一用法与边界

1. **选型**：多参考图/身份锁定走 `*_ref2va`（4step_ref2va 速度与身份平衡；8step_hd_ref2va 画质上限）；纯 T2V/I2V 走 `*_fl2va`。
2. **本机基线不动**：当前格斗成片 SOP 仍是 `handtie_v2Sing_hybrid_anatomy` 10 步 + 格斗三件套 LoRA（见 `pipeline-sop.md` §2 与 `assets/fight-v11/`）；pika 8 步属于加速支线，**先按官方推荐值（strength 1.0、8 步、CFG 1.0、对应 shift）单变量做本机 A/B**，不要直接把 RunningHub 的 0.75/10 步/er_sde 混进来。
3. **格斗适配风险**：官方高动态压力测试显示少步模型在快速运动上最弱；是否保留格斗三件套 LoRA、拖影是否反弹、打击音效是否退化，必须按四道 gate + `assets/scorecard.md` 抽帧验收，不能只看速度。
4. **不要混用**：不把 pika turbo 叠在 2/4 步文件上再加其他强 LoRA；与 `--facefix` / `--latent-upscaler` 的组合未验证。
5. **待验证（TODO T-17）**：本机 `handtie_v2Sing` + pika 8step 的官方配方单变量 A/B（画质/速度/拖影/音频四项）。
