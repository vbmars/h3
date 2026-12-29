# 2026-12-29 handtie + Pika 8 步用法归一

## 起因

2026-12-29 用户对比 RunningHub p81 / p82 后确认 p82 是 handtie 系（`handtie_v2_core_turbo_int8_minmaxxed` + `pika_h3_flex_turbo_8step_hd_fl2va`），并反馈「加了 pika 8 步之后速度上了不少」，要求把 handtie 的用法归一到 GitHub，供新会话直接按规范使用。

## 归一内容（新增 `skills/h3-fight-pipeline/references/handtie-pika-turbo.md`）

把三套容易混淆的东西分开：
- RunningHub `handtie_v2_core_turbo_int8_minmaxxed`（core 版，配 pika 8step HD）
- 本机 `minimax_h3_handtie_v2Sing_hybrid_anatomy_turbo_int8_minmaxxed`（v2Sing hybrid anatomy 版，10 步 + 格斗三件套）
- 对照组 `everworld_omni_1.0_turbo_fp8_scaled`

**参数先查官方推荐**（Pika-Labs `Pika-H3-Flex-Turbo-LoRA` 官方模型卡）：
- 7 文件按变换器（FL2VA 走 T2V/I2V、Ref2VA 走参考图/Singularity）× 步数（2 草稿 / 4 主力 / 8 HD）选型
- `LoraLoaderModelOnly` 强度 **1.0**、CFG **1.0**、steps 与文件名匹配、sampler `euler`/`lcm`/`res_multistep` + `simple`、flow shift 视频 6.0(FL2VA)/12.0(Ref2VA)、音频 3.0；<6 步音频劣化，勿在 2/4 步文件上叠加强 LoRA
- 官方实测：H200 4 步 40s vs 官方 6 步 60s（1.5×），A100 66s vs 109.3s（1.66×）

**RunningHub p82 实跑配方与官方的偏离（显式标注，勿当官方值照抄）**：strength 0.75、8step 文件跑 `ManualSigmas` 10 步、`er_sde`、omni_reference 下 `shift_video=12.2`。这些是实跑有效值，但本机上机前需说明理由并获认可。

## 验收与边界

- p82 在同提示词/同参考图/同 seed 下锐度 +14%、动作与光影更清晰，见 `notes/2026-12-29-RunningHub双底座单变量对照.md`。
- 本机格斗 SOP 暂不动（仍是 handtie_v2Sing 10 步 + 格斗三件套）；pika 8 步作为加速支线，新增 TODO **T-17**：按官方推荐值做本机单变量 A/B（画质/速度/拖影/音频）。
- 官方高动态压力测试提示少步模型在快速运动上最弱，格斗场景必须过四道 gate + 抽帧判分卡，不能只看速度。
