# 交接：多人 H3 视频「真·去模糊 / 去拖影」怎么做

> 写给 2026-12-26 新开的对话。读完这一份就知道今天错在哪、正确基线是什么、真 desmear 链路怎么跑。
> 写于 2026-12-26 11:10；当时服务器 `<GPU_HOST>:<GPU_PORT_OLD>` 处于关机状态，未提交任何 GPU 任务。

## 0. 一句话结论

`wedding_video_desmear_api.json` / `Wedding_03_Chase_Desmear.json` / `wedding_chase_desmear_00001_.mp4` **不是去模糊工作流**，只是提示词里加了 `SHARPNESS` 的普通 T2V 生成（11 个节点，0 个 desmear 节点）。这一版看着清楚，靠的是**去掉 `Cinematic` + 改 `locked-off` 中景 + 步数 4→10**，不是靠任何时间维去模糊技术。要「多人也去模糊」，必须按第 3、4 节走。

---

## 1. 今天犯了哪些错（逐条带证据）

| # | 错误 | 证据 | 后果 / 正确做法 |
|---|---|---|---|
| 1 | **挂 desmear 的名，跑的是普通 T2V** | `wedding_video_desmear_api.json` 与 `workflows_ui/Wedding_03_Chase_Desmear.json` 全部 11 个节点：`UNETLoader → CLIPLoader → VAELoader → BExplainsLoadRefPacksReferences → BExplainsRefPackToH3 → KSampler → VAEDecode / VAEDecodeAudio → CreateVideo → SaveVideo`。全目录 grep `TemporalUpscaler\|Desmear\|DeGhost\|CropMotionWindow\|MergeMotionWindow\|TemporalVAEDecode\|sol_vae` 只命中账本文字和 `filename_prefix` | 从未验证过真正的时间维去模糊；账本 `H3-001` 却把「加 SHARPNESS」当成拖影解法入账。以后文件名/workflow 名不许叫 desmear，除非图中真有 `MiniMaxH3TemporalUpscaler` 等节点 |
| 2 | **用回了 12/23 实锤拖影的 L0 基线** | `UNETLoader=minimax_h3_ref2va_pruned_int8_convrot.safetensors`，`CLIPLoader=qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` | 这正是 `C:/Users/Administrator/WorkBuddy/2026-12-23-08-21-13/research/compat_report.md` §10 里「手臂/躯干大面积拖影、脸崩」的第 9 节配置；`~/.workbuddy/skills/video-error-guardrails/references/h3-desmear.md` 也明写 NVFP4 AWQ 在 4090/ROCm 都不能用。必须先锁第 3 节基线，再谈去模糊 |
| 3 | **把模糊诱导词塞进 negative_prompt** | `negative_prompt` 含 `motion blur, temporal smear, trailing ghosts, double edges, cinematic, high detail, soft focus, dreamy, slow motion` | `video_gate.py` 报「「禁止」这类否定在该引擎会被当内容」；`desmear_gate.py` 对 `gate_ok.txt` 判 FAIL 1 项。H3 的 Qwen3VL 文本编码器对否定词不可靠，这些词**在任何位置（含负向词）都不要写**，只用正向 `SHARPNESS` 槽位 + 具体焦段/光线/曝光 |
| 4 | **先拿分辨率试错** | `wedding_chase_2mp_00001_.mp4` 1888×1088 / 4 步 / `Cinematic`，联系表 `output/wedding_contact_2mp.png` 仍大面积拉丝 | 印证 `h3-desmear.md`「提分辨率无效」；时间维 4× 压缩是 latent 问题。注意区分：**不是步数无效**，4→10/12 步确实有帮助，但配置跑偏时单靠步数救不了 `Cinematic + handheld` |
| 5 | **时间预算超载** | 56 帧 = 2.333s，3 段（0.0–0.8 / 0.8–1.6 / 1.6–2.33s）里塞了 7 人扑近、扭身、撞肩、拉围巾、钻过、拍臂、定格笑 | 每段 0.8s 要装 2–3 人的连续动作，24fps 下每人不到 10 帧。多人场景每 0.8s 每人最多一个动作，宁可减拍或加长到 `17n+5` 的下一档（73 帧 / 3.042s） |
| 6 | **没有按判分卡逐帧验收并入账** | 只生成了 `wedding_contact_desmear.png` / `wedding_desmear_mid.png`，没有按 `h3-desmear.md` §5 对爆发段起/中/收 + 第 1/2/3 秒逐帧记「手臂/头发/脸/双影/悬空色块」结论 | 出片是否真无拖影只能目视，不能靠 gate 分数。判分卡一票否决 |
| 7 | **命令拆分复发（OPS-001，count=2，已升 L0）** | 本会话账本自己记了「SSH 探测拆成 5+ 条命令」 | 对同一台机器的所有探测与操作**必须合并成单段脚本一次发出**，禁止拆成多条试探命令 |

---

## 2. 四版对照：到底哪个变量起了作用

| 成片 | 步数 | 分辨率 | 镜头 | 提示词关键 | 目视结果 |
|---|---|---|---|---|---|
| `wedding_chase_00001_.mp4` | 4 | 1344×768 | handheld tracking | `Cinematic` + 快追逐 | 极糊、人物融成色块、背景拉丝（`output/wedding_contact.png`） |
| `wedding_chase_2mp_00001_.mp4` | 4 | 1888×1088 | steady | `Cinematic` + 快追逐 | 仍严重拖影，证明提分辨率无效（`output/wedding_contact_2mp.png`） |
| `wedding_chase_calm_00001_.mp4` | 12 | 1344×768 | locked-off | calm，无 SHARPNESS | 已经清晰（`output/wedding_contact_calm.png`） |
| `wedding_chase_desmear_00001_.mp4` | 10 | 1344×768 | locked-off waist-up | 去 `Cinematic` + `SHARPNESS` | 七人清晰、脸锐利、无明显拖影（`output/wedding_contact_desmear.png`） |

**准确归因**：变清晰 = 去掉 `Cinematic` 模糊诱导 + `handheld` 改 `locked-off` + 4 步提到 10–12 步 + `SHARPNESS` 正向约束，把动作压进 H3 时间维 4× 压缩能干净解码的安全区。**没有发生任何时间维去模糊修复。**

---

## 3. 正确的 L0 基线（先锁这个，一次只改一个变量）

### 路线 A · tela 0.5.22（我们格斗片验证过，推荐作为出片主路线）

- `TELA_EXECUTABLE=/opt/tela0522/bin/tela`，**SSH 重启后环境变量会丢，必须重新注入**，否则 `.runtime/` 会误下载 0.5.26。
- 基底 `handtie_v2Sing_hybrid_anatomy_turbo_int8_minmaxxed`；文本编码器 `qwen3vl_32b_minimax_h3_int8_convrot`；视频 VAE **`fp16` 编码 + `int8_convrot` 解码**；音频 VAE `fp32`。
- `10 步 euler` + `--shift 12/3` + `dense` + `cuda_graph ON` + `CFG 1.0` + 种子 42；帧数严格 `17k+5`（124 / 192 / 243…）。
- 身份：用 `--refmod` 烘焙（格斗片是 `woman_qipao_1mp,man_suit_1mp`）；多人可逐个烘焙 RefMod，或保留 BExplains RefPack 只做身份注入，但**底座/调度/VAE 不动**。

### 路线 B · ComfyUI 原生（走真 desmear 时必须用这套）

- `UNETLoader=handtie_v2Sing_hybrid_anatomy_turbo_int8_minmaxxed.safetensors`
- `CLIPLoader=qwen3vl_32b_minimax_h3_int8_convrot.safetensors`（**禁 NVFP4 AWQ**）
- `VAELoader=fast_h3_vae_noncausal_24l.safetensors`（视频/时序）+ `minimax_h3_audio_vae_fp32.safetensors`（音频）
- `MiniMaxH3FastPatch.attention_mode = dense_comfy_kitchen`（**禁 `auto_spark` / 稀疏路径**）
- 具体接线直接复用 `C:/Users/Administrator/WorkBuddy/2026-12-21-07-03-23/api_4080s_desmear_smoke.json` 的 22 节点。

### 提示词层（L1，所有路线通用）

- 用正向 `SHARPNESS: crisp fast-moving limbs, hair and fists, no temporal smear, no trailing ghosts, no double edges, no motion blur, 24 fps.`
- **禁词（包括 negative_prompt）**：`natural motion blur / cinematic / high detail / soft focus / dreamy / slow motion`。
- 注：`~/.workbuddy/skills/h3-fight-pipeline/scripts/desmear_gate.py` 对 `SHARPNESS:` 行内的 `no motion blur` 会误报 1 项（正则未豁免槽位），该行按模板保留即可；但**正文与负向提示词里不要出现这些词**。
- 运镜：`locked-off` 固定机位或缓慢横移 dolly 优先；多人场景禁手持甩镜/环绕/快速推拉。

---

## 4. 真正的「时间维去模糊」：V2 Desmear 链路

本机 **4080S vGPU 已烟测通过**（2026-12-22 10:18，见 `C:/Users/Administrator/WorkBuddy/2026-12-21-07-03-23/.workbuddy/memory/2026-12-22.md`）：

- 画布工作流 `H3_动作糊修正_4080S_本机适配.json`（30 节点 / 41 连线），生成脚本 `make_4080s_desmear.py`，API `api_4080s_desmear_smoke.json`（22 节点）。
- 权重 `minimax_h3_temporal_upscaler_4x_desmear_v2_bf16.safetensors`（含 `DeGhostTemporalBridge`），已在本机 `models/h3_temporal_models/`。
- 链路：
  ```
  MiniMaxH3ImageToVideo → MiniMaxH3FastPatch(dense_comfy_kitchen)
    → MiniMaxH3UpscaleSchedule(beta, 12步) → SamplerCustomAdvanced  [Pass 1]
    → MiniMaxH3TemporalUpscaler(auto_adaptive_4x, 1x/2x/3x/4x, 按17帧块)
    → MiniMaxH3CropMotionWindow(handle_blocks=1，只裁动作块+锚点块)
    → MiniMaxH3UpscaleSchedule(distilled_2step, inject=0.42) → SamplerCustomAdvanced  [Pass 2, 仅2步]
    → MiniMaxH3MergeMotionWindow → MiniMaxH3TemporalVAEDecode(hold_map)
    → CreateVideo + VAEDecodeAudio(原Pass1音频) → SaveVideo
  ```
- **生效判据（看日志，不靠猜）**：`scores=[0.671,0.669,0.703,0.786,0.515]` → `per-block dilations=[1,1,1,3,1]`（动作块真的 4× 展开）、`CropMotionWindow` 裁 tokens、`Pass2 distilled_2step`、`Working 107f → Final 73f`；总耗时 74.80s、零 node_errors。
- 烟测成片 `wushu_desmear_4080s_smoke.mp4`（672×384 / 24fps / 73 帧 / 3.042s），9 宫格抽帧边缘干净、无明显双影。

### 两个必须记住的边界

1. **烟测是 T2V 生成链路验证，不是对已有成片做 V2V 修复。** 要修 `wedding_chase_desmear_00001_.mp4` 或格斗 v6/v7/v8，须另做「输入视频版 desmear 图」：把 Pass 1 换成读已有 mp4 → 编码成 latent，音频直接取原片音轨，Pass 2 之后同上。
2. **tela 与 ComfyUI desmear 不能合并，必须串联**：tela 是独立 CLI/HTTP 引擎，读不了 ComfyUI 自定义节点和 `desmear_v2` 权重；tela 自带 `--latent-upscaler` 是空间超分，对时间维双影无效。串联顺序：tela 出片 → ComfyUI V2 Desmear 修重影。显存不足时先停 ComfyUI 再跑 tela。

---

## 5. 多人场景额外规则（本次要解决的目标）

1. **RefPack / RefMod 只锁身份，不修拖影。** 七人用 `BExplainsLoadRefPacksReferences + BExplainsRefPackToH3` 保证不串脸是对的，但多人同帧运动 token 更多、时间维 4× 压缩更吃紧，反而比双人更容易糊。身份方案和去模糊方案是两件事，必须叠加。
2. **先降运动幅度再谈修复**：`locked-off` 中景、每人每 0.8s 最多一个动作、避免 7 人同时扑向画面中心；56 帧装不下就把动作摊到 73 帧（3.042s）。
3. **判定顺序**：L0 基线是否跑偏 → 提示词是否有诱导词 + `SHARPNESS` → 时间预算是否超载 → 抽帧判分 → 如果仍是引擎固有拖影，才上第 4 节 V2 Desmear。
4. **判分卡（一票否决）**：爆发段起/中/收各 1 帧 + 第 1/2/3 秒附近，至少 6 帧；逐帧看手臂/脚踝/头发边缘、转身时躯干边界、脸与手是否有半透明拖尾、双脸、手指融化、悬空小色块。任一帧出现即判失败。

---

## 6. 开机后照做

1. 连 `ssh <GPU_USER>@<GPU_HOST> -p <GPU_PORT_OLD>`；先在一个脚本里批量查 `TELA_EXECUTABLE`、8188 队列、desmear 权重与节点是否存在。
2. 所有探测与操作**合并成单段脚本一次发出**（OPS-001）；不要用长 SSH 等待循环，改成「单次提交 + 短连接查 `/history` 与输出文件」。
3. 第一步：按第 3 节路线 A/B 重跑婚礼多人，**新文件名不要叫 desmear**（例如 `wedding_chase_baseline`），验证 L0 基线是否让多人也清晰。
4. 第二步：若仍有拖影，做「输入视频版 desmear 图」对该成片做 V2V 修复，核对 `dilations` 日志判据，抽帧按第 5 节判分卡验收。
5. 第三步：把目视结论和失败回归写进 `video-ledger.json`，**不要把「加 SHARPNESS」记成 desmear 已解决**。

## 7. 证据路径

- 今日错误现场：`C:/Users/Administrator/WorkBuddy/2026-12-26-09-59-36/`（`wedding_video_desmear_api.json`、`workflows_ui/Wedding_03_Chase_Desmear.json`、`output/wedding_contact*.png`、`video-ledger.json`）
- 拖影成因与分层处方：`C:/Users/Administrator/.workbuddy/skills/h3-fight-pipeline/references/h3-desmear.md`
- 已验证 desmear 链路：`C:/Users/Administrator/WorkBuddy/2026-12-21-07-03-23/`（`api_4080s_desmear_smoke.json`、`H3_动作糊修正_4080S_本机适配.json`、`make_4080s_desmear.py`、`wushu_desmear_4080s_smoke.mp4`、`H3_动作糊修正_desmear_可行性核验.md`）
- G 版基线纠偏对照：`C:/Users/Administrator/WorkBuddy/2026-12-23-08-21-13/research/compat_report.md` §10、§11
