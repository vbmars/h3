# H3 快速运动拖影 / 双影（De-Smear）专项处方

> 来源：2026-12-21～12-23 实测（AMD W7900D / RTX 4080S vGPU / RTX 4090）。
> 适用引擎：MiniMax H3 及其 CLI 封装 tela；其他引擎只借用「症状识别 + 判分卡」部分。

## 1. 症状与误诊

**典型症状（fast-motion smear / rope）**：

- 出拳手臂、头发、抬腿、转身边缘带半透明拖尾；
- 爆发段出现脸部/手臂融成双影、悬空小色块（残影）；
- 静止段清晰，只有每帧大位移的动作段糊。

**别误诊成**：分辨率低、步数不够、LoRA 不对、动作写太密。
对**时间维拖影/双影**而言，单纯**提分辨率、加步数、换 LoRA 均无效**；但步数 4→10/12 + 去模糊诱导词 + 稳镜头确实能把动作压进安全区（因此「无效」只针对把分辨率当拖影解药）。
**若症状是静止段也糊、小脸五官融化/扭曲（Face Melt），那是另一病因，走 `h3-face-melt-resolution.md` 的「原生高分辨率重渲染 + Lanczos 下采样」，不要套本文件。**

**成因**：H3 的 3D 视频 VAE 在**时间维压缩 4×**，快速动作在 latent 里被「抹」成一条轨迹，解码后就是拖影与双影。这是引擎的固有结构问题，不是提示词写错。

**但先排除配置错误**：同一引擎用错基线参数也会大面积拖影。2026-12-23 曾把手册第 7 节的标准示例命令误当成 G 版，导致手臂/躯干大面积拖影、脸崩；换回真正 G 版记录（`/root/tela_G.log` + `/root/tela_prompt_fight_10s_G_director.txt`）后，22 帧小样通过，243 帧正式片抽帧确认「无拖影、人物锐利、构图一致」。
**规则：先复现已通过版本的完整参数/提示词（L0 基线），再判断是不是引擎固有拖影。**

## 2. 分层强制（按 L0→L4 优先）

| 层 | 强制动作 | 说明 |
|---|---|---|
| L0 | 锁定已通过的引擎基线：checkpoint / quant / spark / sampler / steps / seed / 参考图映射 / 帧数网格 `17k+5` | 一次只改一个变量；基线提示词+参数+日志一起存档，用于 diff 与回归 |
| L1 | 提示词固定槽位内写入反拖影禁令，见第 3 节；禁止 `natural motion blur` / `cinematic` / `high detail` 等空泛词 | 空泛词会主动诱导模型输出柔化运动边缘 |
| L2 | `video_gate.py check --engine h3` 机械检查：禁模糊词 + 快动作必须有反拖影禁令 | 低于 85 分不发送 |
| L3 | 出片抽帧判分卡（第 5 节），一票否决 | 文本读不出像素，必须目视 |
| L4 | 仅作判断说明，不进账本 | 单独写「更清晰一点」无效 |

## 3. 提示词侧可直接复制的约束

**禁止**（出现在快动作提示词里即报错）：

```
natural motion blur, cinematic, high detail, soft focus, dreamy, slow motion（除非明确设计 0.2s 微慢镜）
```

**必须写进【禁止项】槽位**（英文写在英文提示词中，中文等价）：

```
SHARPNESS: crisp fast-moving limbs, hair and fists, no temporal smear,
no trailing ghosts, no double edges, no motion blur, 24 fps.
```

**正向写法**：用具体焦段、光线、曝光、材质替代形容词；按约每 0.5 秒一个关键节拍排时序，一拍一个因果事件 + 一处环境反馈。时间窗 ≠ 动作耗时，把 0.1 秒动作塞进 2.5 秒时间窗，模型会用慢动作/拖影填满。

## 4. 出片后修复：三条路的能力边界

| 路径 | 做法 | 能修 | 不能修 |
|---|---|---|---|
| **A · 轻量二采（治标）** | tela `--canvas out.mp4 --denoise 0.22 --sampler euler --steps 4 --audio out.mp4`；或 RunningHub V2V 二采 `BasicScheduler(simple, 4, denoise 0.22)` + `H3SigmaRefiner` | 运动边缘颗粒、细节发糊、轻微拖影、提锐度 | **已成型的双影和长拖尾** |
| **B · 空间超分（对拖影无关，对 Face Melt 也是反方向）** | `--upscaler relayvsr/seedvr2-7b`、`--latent-upscaler` | 分辨率与静态细节 | 时间维双影，完全无效；修 Face Melt 请用 `h3-face-melt-resolution.md` 的「原生高分辨率渲染 + 下采样」，不要事后放大 |
| **C · HyRo34 V2 Desmear（对症，治本）** | ComfyUI + `HyRo34/Minimax-H3-Temporal-Latent-Upscaler` v2.1 + `BobMcoy/MinimaxH3_Temporal_Upscaler4x` 的 `minimax_h3_temporal_upscaler_4x_desmear_v2_bf16.safetensors`（659 MiB，含 `DeGhostTemporalBridge`） | 在 latent 空间按 17 帧块对快速动作做 1x~4x 时间维展开，只裁动作块跑 2 步修复再缝回，音频时间轴同步对齐；根治大幅双影与长拖尾 | — |

**串联，不可合并**：tela 是独立 CLI/HTTP 引擎，不读 ComfyUI 工作流，也加载不了 ComfyUI 自定义节点和 desmear_v2 权重；tela 自带的 `--latent-upscaler` 是空间超分。必须 **Step A：tela 出片 → Step B：ComfyUI V2 Desmear 修重影**，两步串联。显存不足时先停 ComfyUI 再跑 tela，避免双进程 OOM。

**V2 Desmear 部署要点**：

- 额外依赖约 2.5 GiB：desmear_v2 权重 + `minimax_h3_sol_vae_int8_convrot.safetensors` + 音频 VAE 的 `_comfy` 后缀副本；文本编码器需 INT8 convrot 或 W4A8 INT4，**NVFP4 AWQ 在 4090/ROCm 都不能用**。
- `MiniMaxH3FastPatch.attention_mode`：AMD ROCm 必须锁 `dense_comfy_kitchen` 避开稀疏慢路径；4080S/4090 上 `auto_spark` 是加速路径，但首次验证仍先用 `dense_comfy_kitchen` 排除干扰，确认 desmear 生效后再切。
- 已验证工作流（30 节点 / 41 连线，4080S 实测烟测通过）：`H3_动作糊修正_4080S_本机适配.json`（AMD 版 `H3_动作糊修正_AMD适配.json`），生成脚本 `make_4080s_desmear.py`。
- **生效判据（看日志，不靠猜）**：自适应检测输出 `scores=[...]` → `per-block dilations=[...]`（如烟测的 `[1,1,1,3,1]` = 第 4 块真的做了 4× 展开；全 1 = 该镜头被判低运动、**没有展开**）、`CropMotionWindow` 裁 tokens 窗口、Pass2 `distilled_2step` 仅 2 步、`Working 107f → Final 73f`。4080S 烟测总耗时 74.80s、零 node_errors。
- **自适应档位阈值（2026-12-26 日志原样）**：`Adaptive detector (2x>=0.72, 3x>=0.82, 4x>=0.87)` 对 5 个块各给一个分数，按阈值取扩张倍数。分数低（<0.72）的块保持 1×、不展开——**效果与「被判出的运动量」成正比**，温和动作不要指望戏剧性变化（见 §7 实测）。
- **缺权重精确补法（2026-12-26 核实字节数）**：
  - `models/h3_temporal_models/minimax_h3_temporal_upscaler_4x_desmear_v2_bf16.safetensors` = **691,023,816 B**，`https://huggingface.co/BobMcoy/MinimaxH3_Temporal_Upscaler4x/resolve/main/minimax_h3_temporal_upscaler_4x_desmear_v2_bf16.safetensors`（hf-mirror 同路径；同 repo 另有 v3 / v3b_rf_exp，复现烟测请勿换版本）。
  - `models/vae/fast_h3_vae_noncausal_24l.safetensors` = **6,471,256,328 B**，源为 `https://huggingface.co/Efficient-Large-Model/Open-H3-Regenerate-2K-IC/resolve/main/vae_fast/fast_h3_vae_v2_24l.safetensors`（下载后改名为 `fast_h3_vae_noncausal_24l.safetensors`；即 Sol-H3 fast noncausal 24 层 VAE）。
  - 下载后按字节数校验，再用 `/object_info` 核对 `MiniMaxH3TemporalUpscaler.checkpoint` 与 `VAELoader.vae_name` 已列出两项，才算补齐。
- **注意**：烟测是 T2V 生成链路验证，不等于对已有成片做 V2V 修复；修旧片要另做输入视频版 desmear 图。已验证的稳妥接法是「Pass1 正确基线出 latent 后不解码，直接送 `MiniMaxH3TemporalUpscaler → CropMotionWindow → Pass2 distilled_2step → MergeMotionWindow → TemporalVAEDecode`」，详见 `research/facemelt/wedding_v2_desmear_api.json`（21 节点、离线 schema 校验零错误）；官方另有 `MiniMaxH3FantasticVideoEditLatent(vae, images, mask, grow, keep_audio)` 可把已有 mp4 编回 H3 latent，但属于非官方直修魔改，先不用于首轮验收。

## 5. 出片目视判分卡（一票否决）

1. 抽帧：爆发段起、中、收各 1 帧 + 第 3/7/9 秒附近（历史高发位），至少 6 帧。
2. 逐帧看：出拳/抬腿的手臂与脚踝轮廓、头发边缘、转身时的躯干边界——**是否有半透明拖尾或双影**。
3. 看脸和手：快速动作中是否出现双脸、手指融化、悬空小色块。
4. 任一帧出现上述任一症状 → 判失败，不得交付；先按第 2 节核对是否配置跑偏，确认是固有拖影后走第 4 节路 C。

## 6. 历史证据路径

- 诊断与可行性核验：`2026-12-21-07-03-23/H3_动作糊修正_desmear_可行性核验.md`
- 串联与两路边界：`2026-12-21-07-03-23/tela_4090_部署与出片手册.md` §8、§10
- 4080S 烟测成功记录：`2026-12-21-07-03-23/.workbuddy/memory/2026-12-22.md` 10:18 条
- 配置跑偏导致拖影 → G 版复现无拖影：`2026-12-23-08-21-13/research/compat_report.md` §10

## 7. 实测记录：婚礼 7 人 1MP 正确基线 V2 Desmear（2026-12-26，25505）

**链路**：不走 V2V 重编码，直接用 73 帧婚礼正确基线（handtie_int8 + qwen3vl_32b int8_convrot + wedding_chase_scene RefPack）的 Pass1 latent，不解码直连 `MiniMaxH3TemporalUpscaler` → `CropMotionWindow` → `MiniMaxH3UpscaleSchedule(distilled_2step, inject 0.42)` → `MergeMotionWindow` → `TemporalVAEDecode(fast_h3_vae_noncausal_24l)`，共 21 节点；图见 `research/facemelt/wedding_v2_desmear_api.json`。

**运行结果**：`prompt_id=62b1de23…`，**295s 完成、status success、零 node_errors**；输出 `wedding_chase_v2_desmear_00001_.mp4`，`1344×768 / 73 帧 / 24fps / 3.042s / 1.95MB`。

**日志原文（实际生效值）**：

```
Adaptive detector (2x>=0.72, 3x>=0.82, 4x>=0.87, scores=[0.689, 0.743, 0.659, 0.491, 0.262]):
  per-block dilations=[1, 2, 1, 1, 1]. Working: 90f (~27,366 AV tokens) -> Final: 73f.
CropMotionWindow: Cropped Pass 2: tokens [0:22]/27 (90f -> 73f, audio [0:122]/150), runs=[[1, 3]]
UpscaleSchedule: distilled_2step -> 2 steps, tail=[0.8, 0.42, 0.0]
```

**解读**：5 个块里只有第 2 块（0.743）过了 2× 阈值，其余 4 块低于 0.72 → 1× 不展开；即这条镜头被判为**中低运动量**，只做局部 2× 时间展开。对比 4080S 烟测（快动作，`[1,1,1,3,1]`）可看出同一套权重对不同运动的反应差异很大。

**目视 A/B（1:1 crop，`research/facemelt/desmear_vs_baseline_zoom.jpg` 拳/袖口 2× 放大）**：
- 与 1MP 基线比：拳头指节、袖口边缘**略清楚一点**（分辨率未变，仅时间维重建），但**没有质的改变**；
- 原因合理：该镜头运动分数 0.49–0.74，多数块未展开；且此段「糊」很大成分是小脸/手部原生细节不足 + 中等幅度手臂，而非 4× 压缩级快动作。

**结论（写进经验）**：
1. V2 Desmear 在 25505 上**端到端可用**（补权重 → 21 节点图 → 成功出片），可作成熟修复链路。
2. 效果与自适应判出的运动量强相关：**慢/中速镜头基本等于只做了轻微重采样**；若基线症状只是「关节边缘软、没有明显双影拉丝」，应先考虑小脸/细节方案（`h3-face-melt-resolution.md`），而不是期待 desmear 大变样。真快动作（出拳/砸地/腾空）才值得上 desmear，并核对 `dilations` 是否真的 >1。
3. 判分卡别只看「跑通」：必须看 `dilations` + 1:1 crop 对照，两者都写进验收。

## 8. 实测记录：格斗 v9（tela 直出 768×1376）V2 Desmear —— 输入视频版 V2V 链路（2026-12-26）

**为什么另做 V2V 图**：格斗片是 tela CLI 出的 mp4，没有 ComfyUI 侧的 Pass-1 latent；且 25505 上 tela 环境没有 `TELA_EXECUTABLE`（插件已自下 0.5.26 包），重跑 tela 会偏离 0.5.22 基线。所以走「现有 mp4 → H3 三轨 latent → desmear → 解码」的 V2V 路，**不重新生成**。

### 8.1 图结构（22 节点，`research/fightdesmear/build_fight_v2v_desmear.py` 生成并校验）

```
LV LoadVideo(file=已在 /appdata/input 的 mp4)
 → GC GetVideoComponents(video)            # images=0, audio=1
 → SM SolidMask(value=1.0, w, h)           # 全白=整段都可重绘；单帧 mask 即全片生效
 → EL MiniMaxH3FantasticVideoEditLatent(vae=minimax_h3_video_vae_fp16, images=GC.images, mask=SM,
                                       grow=16, keep_audio=True, audio_vae=audio_vae_fp32, audio=GC.audio,
                                       megapixels=0.0)     # 0 = 保持素材原尺寸
 → I2V MiniMaxH3ImageToVideo(clip=qwen3vl_32b int8_convrot, vae=video_vae_fp16, prompt=原提示词,
                            width=EL.width, height=EL.height, length=EL.length)   # 只借它产 CONDITIONING
 → TU MiniMaxH3TemporalUpscaler(samples=EL.latent, conditioning=I2V.cond, checkpoint=desmear_v2,
                               motion_mode="auto_adaptive_4x (1x/2x/3x/4x)", spatial_scale=1.0)
 → CM CropMotionWindow(TU.samples, TU.cond, handle_blocks=1)
 → US UpscaleSchedule(FP.model, scheduler=distilled_2step, inject=0.42, skip_if_unmasked=True, samples=CM)
 → BG BasicGuider(FP, CM.cond) + NS RandomNoise + DM DMADReNoiseSampler + KS2 SamplerCustomAdvanced
 → MM MergeMotionWindow(full=TU.samples, sampled_crop=KS2, stitch_plan=CM.stitch_plan)
 → TD TemporalVAEDecode(samples=MM, vae=fast_h3_vae_noncausal_24l, hold_map=TU.hold_map)
 → CV CreateVideo(images=TD, audio=GC.audio, fps=24) → SV SaveVideo
```
- `FP = MiniMaxH3FastPatch(UNETLoader(handtie int8_minmaxxed))`——Pass-2 模型用 G 版同基底；`attention_mode` **必须 `auto_spark`**（不要 `dense_comfy_kitchen`，那是烟测为排干扰用的，长片会 OOM）。
- 不需要 Pass1 采样、不需要 LoRA；音频走 `GC.audio` 原轨。
- 提交仍为 `{"prompt": api}`；`LoadVideo.file` 必须是 `/appdata/input` 的真实文件（从 `output/video` 拷过去）。

### 8.2 两次实测：10s 全片 OOM → 73 帧窗口成功

**A. 整支 v9（243 帧 / 10.125s / 768×1376）**：
```
scores=[0.91,0.856,0.85,0.859,0.896,0.837,0.704,0.698,0.88,0.835,0.758,0.752,0.731,0.65,0.411]
per-block dilations=[4,2,2,4,4,4,1,1,4,2,2,2,1,1,1]  →  Working: 583f (~178,476 AV tokens) → Final: 243f
CropMotionWindow: tokens [0:167]/172 (583f -> 566f), runs=[[0,20],[22,32]]
KS2 SamplerCustomAdvanced → torch.OutOfMemoryError（comfy_kitchen int8_linear）
```
- **该片是典型快动作**：15 块里平均扩张 2.4×，9 块到 4×——与婚礼（全 1×/2×）天壤之别，**证明格斗片正是 V2 Desmear 的设计工况**。
- 换 `attention_mode=auto_spark` 仍 OOM；换 `auto_adaptive_4x_bursts` 理论上限 avg 1.85×（≈450f / 138K tok）也超出 32GB vGPU 余量（模型 int8 常驻 ~21.5GB）。
- **32GB vGPU 的预算线（实测估）**：Pass-2 tokens ≈ 306 × working_frames；**working ≤ ~60K tokens（约 175 帧）可跑，172K 必 OOM**。

**B. 切 73 帧窗口（0.875–3.917s，无损切 + 原音轨）→ 成功**：
```
Adaptive detector ... scores=[0.848, 0.84, 0.847, 0.872, 0.783]:
  per-block dilations=[1, 1, 4, 4, 1]. Working: 175f (~53,956 AV tokens) -> Final: 73f.
CropMotionWindow: tokens [5:52]/52 (175f -> 158f, audio [28:291]/292), runs=[[2, 10]]
UpscaleSchedule: distilled_2step -> 2 steps, tail=[0.8, 0.42, 0.0]
```
**成功**（约 2.5 min），输出 `fight_v9_win73_v2_desmear_00001_.mp4`：768×1376 / 73 帧 / 24fps / 3.042s / 2.15MB / 带 AAC 音轨，与原片同尺寸同长。

### 8.3 目视结论（`research/fightdesmear/zoom_cmp.jpg`，左基线右 desmear，t=1.8s / 2.2s 1.5×）

- **t=2.2s（4× 展开区内，旋踢转身）**：基线手臂/头发/裙摆/踢腿有多重半透明鬼影（能数出 3–4 条手臂重影）；desmear 后手臂与头发变成单一轮廓、裙摆单层、腿读得出形——**鬼影/双影明显减少，这是肉眼可见的真改善**。
- **t=1.8s**：改善温和些，身体仍有一层自然运动模糊，但重影叠影减少。
- **仍有软边**：被 4× 重建的帧不是变「锐利」，而是把「多影/拉丝」收成「单影+柔边」——**desmear 治 ghost/smear，不治细节分辨率**（细节仍归 `h3-face-melt-resolution.md`）。
- 帧数/时长/音轨/身份无变化，动作因果未改。

### 8.4 操作规则（下次直接用）

1. 10s 竖屏 768×1376 的格斗片**不要整支送 pass-2**：先按 4× 展开后的 working 帧估 tokens，**> ~60K 就切窗**。
2. 切窗用合法格长 `17k+5`（73f=3.04s、90f=3.75s、124f=5.17s 等），窗口落在动作峰值段（可用逐帧差分找峰值：本片峰值在 1.0–2.0s 与 3.0–3.9s）；`ffmpeg -ss <t> -i src.mp4 -frames:v 73 -c:v libx264 -crf 0 -c:a aac` 无损切。
3. 只要测修复本身、不重生成：走 §8.1 的 V2V 图（`MiniMaxH3FantasticVideoEditLatent` + `MiniMaxH3ImageToVideo` 借 conditioning），`attention_mode=auto_spark`。
4. 分段修完要拼回整片时注意：各窗口独立过 desmear 的接缝处 hold 帧数不同，建议按整块动作分段并在剪辑层用 ≤1 帧交叠硬切，或在帧格边界（17k 处）分窗。
5. 验收照旧：`dilations` 有 >1 + 1:1 放大对照鬼影数 + 音轨/时长/尺寸。
