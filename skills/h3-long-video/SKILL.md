---
name: h3-long-video
description: 2026-12-16 更新：MiniMax H3 原生长度为 4–15 秒（最长 362 帧，17k+5 栅格），但 tela 0.5.22 可在一次 render 内做 context windowing 生成长镜头。实测 B 镜 1195 帧 / 49.8 秒 / 12 窗口，窗口边界帧差为段内 0.59–1.12 倍，无接缝跳切。当前规则：每个连续镜头一次生完（window-frames 141 / overlap 39 / warmup:2:5 / euler 10 步 / 干净首帧锚点），禁止 10 秒分段后外部拼接，禁止跨真实硬切窗口化。含显存/耗时、社区 issue #162 的 55 秒测试、QC 和旧 ComfyUI relay 路线为何作废。触发场景：长视频、长镜头、一次生完、窗口化、window-frames、warmup、拼 60 秒、接缝跳、人物漂移、extend、long take、B 镜、长片换人。
---

# H3 长视频：整镜一次窗口化（tela 0.5.22，2026-12-16）

## 0. 核心结论

1. **H3 原生一次生成上限仍是 4–15 秒（362 帧，17k+5）**，不是“模型原生无限长”。
2. **tela 0.5.22 可以在一次 `tela render` 内用 context windowing 把总帧数拉长**（官方文档 60s+；本片实测 B 镜 1195 帧 / 49.8s / 12 窗口，连续性通过）。这是当前长视频的首选做法：内部滑窗 + 重叠融合，外部看起来就是一次生成。
3. **每个连续镜头一次生完**；只有源片本来就有的硬切才在最终剪辑里剪开。不要 10 秒一段独立生成、再拼接。
4. 外部拼接过不了语义关：硬切接缝帧差约为段内 10–13 倍；xfade 只能抹平亮度跳变，动作、手、头仍会接不上。跨硬切做窗口融合还会直接生成坏结构（手部）。
5. 首帧锚点决定后续：`--first-frame` 像素锁住 frame 0（实测 PSNR 42.9 dB），必须是干净帧；选错会把错误结构锁死。

## 1. 一次长镜头的标准参数（B 镜实测）

| 项 | 值 |
|---|---|
| tela | `/opt/tela0522/bin/tela`（0.5.22，支持 fp16 VAE 解码；0.5.19 不行） |
| checkpoint | `handtie_v2Sing_hybrid_anatomy_turbo_int8_minmaxxed.safetensors` |
| 量化 | `dit=int8`、`text=int8`、`vae-video-dec=fp16` |
| Spark | `--spark on --spark-topk 0.2 --spark-warmup 0.2` |
| 总帧数 | B 镜 1195 帧（目标镜头 1183 帧向上取到 17k+5 栅格，成片再裁） |
| 窗口 | `--window-frames 141 --window-overlap 39 --window-blend warmup:2:5` |
| 窗口数 | `1 + ceil((frames - 141)/(141 - 39))`；1195 帧 → 12 窗口 |
| 采样器 | `euler`（有 `warmup`/`average` 必须用 0-history sampler；`er_sde` 只能用 `pin`） |
| 步数 | 10 档 knots：`1,.9882,.973,.9524,.9231,.878,.8,.6316,.4737,.1579,0`；shift 12.2/3 |
| 分辨率/帧率 | 1152×640（0.703 MP）、24fps |
| 图片参考 | 3 张：女 `woman_side_hi.png`；男 `man_cheng.jpg`；男多视图 `man_sheet.jpg`（各 0.92mp） |
| 参考视频 | 不挂（`REFV=` 空）；动作靠提示词 |
| LoRA | `Male_Anatomy-v2.02-ep4.safetensors:1.5` + `h3LicklipsV1_v1.safetensors:1.0`（fold） |
| 首帧锚点 | 干净帧，如 `/appdata/input/longfilm/refs/seg05_v8_f000.png` |
| seed | `980640382184675`（不要随机；42/77 会出眼镜/错构图） |
| 音频 | 生成时 `--audio generate`；成片按需求去音轨 |

包装脚本：服务器 `/appdata/input/longfilm/render_rhstyle.sh`；关键环境变量 `TELA_BIN, VAE_DEC, SAMPLER, WINDOW_FRAMES, WINDOW_OVERLAP, WINDOW_BLEND, FRAMES, SIZE, SEED, LORA, LORA2, REF1/2/3, REFV, FIRST_FRAME, REF_CACHE, REF_TOKENS, PROMPT_FILE, OUT_DIR, OUT_NAME, AUDIO`。

B 镜命令要点（12 窗口）：

```bash
TELA_BIN=/opt/tela0522/bin/tela VAE_DEC=fp16 SAMPLER=euler \
WINDOW_FRAMES=141 WINDOW_OVERLAP=39 WINDOW_BLEND=warmup:2:5 \
FRAMES=1195 SIZE=1152x640 SEED=980640382184675 \
LORA=Male_Anatomy-v2.02-ep4.safetensors:1.5 LORA2=h3LicklipsV1_v1.safetensors:1.0 \
REF1=/appdata/input/woman_side_hi.png REF2=/appdata/input/man_cheng.jpg \
REF3=/appdata/input/longfilm/refs/man_sheet.jpg REFV= \
REF_CACHE=dna REF_TOKENS=full FIRST_FRAME=/appdata/input/longfilm/refs/seg05_v8_f000.png \
PROMPT_EXTRACT=0 PROMPT_FILE=/appdata/input/longfilm/rh_prompt_shotB_windowed.txt \
AUDIO=generate SEG=05 OUT_DIR=/root/tela-output/longfilm_v8_shots OUT_NAME=shotB_windowed.mp4 \
bash /appdata/input/longfilm/render_rhstyle.sh
```

## 2. 窗口提示词

- 一个总提示词里用 `||` 分成 N 部分，对应 N 个窗口；每部分沿用已验证的 5.17 秒 / 0.5 秒一拍结构。
- B 镜实测 12 部分：`seg05..seg12`（8 个）+ `seg12 ×4`。重复最后一部分承接尾部动作是允许的；每个窗口的提示词时间不必与源片时间轴逐帧对齐，动作连续、无换镜即可。
- 长镜头不要把所有窗口写成一个固定重复镜头。每个窗口部分保留机位、手位、动作、解剖一致性描述。
- 需要参考视频时，注意窗口化会把它广播到所有窗口；只作用于部分窗口用 `:w0` 作用域。参考视频过多会压动作与舌头，长镜头默认不挂。

## 3. 首帧锚点

- `--first-frame` 是 FL2VA 像素关键帧，只钉 frame 0；它不是语义参考。实测输出 frame0 相对锚点 PSNR 42.9 dB，`--keyframe-until 0.0` 全程钉住。
- 锚点要来自同一镜头风格、构图/解剖正确的**独立生成**干净帧（如 B 镜用 v8 seg05 帧 0）。不要链式用上一段生成结果做下一段锚点。
- 旧的“H3 没有既锁首帧又给参考图的节点”只对旧 ComfyUI 工作流成立；tela 0.5.22 的 `--first-frame` 可以和图片 `--ref` 同时使用，B 镜已验证。

## 4. 镜头组织与剪法

- 按真实硬切分镜头，不按 5 秒分。本片源 24fps、2089 帧：
  - A 镜：0–478（479 帧，19.96s）
  - B 镜：479–1661（1183 帧，49.29s）
  - C 镜：1662–2088（427 帧，17.79s）
- 两个硬切在源帧 479（已用帧差确认）和约 1662（旧 seg14 本地 1.6s 切点换算；剪前再核）。
- tela 生成帧数取 17k+5 向上取整（481 / 1195 / 430），成片裁回（479 / 1183 / 427）。按真实硬切直接拼，合计 2089 帧；镜头内部不拼，不叠化。
- B 镜已验证；A/C 两镜按同一做法尚未跑。不要声称 87 秒整片已验证。

## 5. 实测数据（B 镜）

- 1195 帧 / 49.8s / 12 窗口 / 1152×640 / 24fps，H.264 + AAC（成片去音轨）。
- 总耗时 1360.8s（DiT 1234.1s、encode 35.9s、decode 82.9s），峰值显存 25.29 GiB / 32GB。
- 11 个窗口边界相邻帧差为段内中位数的 0.59–1.12 倍。
- 全段最大相邻帧差 4.4 @998（中位 2.0、p99 2.83），放大看是手进入的连续动作，不是跳切。
- 每 60 帧总览、窗口边界前后帧、旧问题位置 548–596 帧目检通过。
- 社区 issue #162（4080 SUPER 32GB）参考：55s、8 窗口、1056×608、1314 帧，4 步 lcm，窗口 209/39，`warmup:4:5`，峰值 23.1GB；尾段有身份漂移/重复人物。AnyFlow 4 步 euler 保身份但动作变平；`warmup:4:5` 在 4 步下没有融合步，`warmup:2:5` 改进接缝和尾部漂移。更长镜头仍需逐段验证。
- 官方/社区长视频其他点：issue #113 参考视频被广播到所有窗口导致重复，`--window-frames` 外的 `:w0` 作用域可限制；`--extend`（0.5.21，PR #327）是增量续接的 mask-bridge 锁定，非当前整镜一次生完路线；#368/#369 修了 extend 的 rescale 问题。

## 6. QC 清单

1. ffprobe：帧数、时长、分辨率、24fps、音轨（成片应为无音轨）。
2. 每 60 帧抽一张，6×4 总览，人工看脸/身份/机位/手位/解剖/舌头/服装/糊斑。
3. 抽每个窗口边界前后帧拼图；逐帧灰度差对比段内中位数：边界应接近段内（B 镜 0.59–1.12 倍）；硬拼接缝通常是 10 倍以上。
4. 专门看历史问题位置和全段最大帧差位置。
5. 主观项必须亲眼看；旧 `qc_gate.py`（mm_front ArcFace、124 帧固定阈值）不适用于当前长片，不要拿旧分数当通过。

## 7. 失败模式（已实证）

- 独立 10 秒块拼接：05–12 的四个 2-seg 窗口块硬切接缝帧差 20.6 / 25.8 / 22.7，段内中位约 2，10 倍以上；硬切明显跳。
- 11 帧 xfade：数值上接缝帧差回到 1 倍左右，但约 19.3s 处动作仍不连贯（用户目检）。xfade 不是语义连续的修复。
- 窗口跨真实硬切（seg13+14）：C 镜在下面两张出现手部结构问题（手腕/手指异常），整块弃用。硬切镜头不能放进同一窗口重叠区。
- 脏首帧锚点：会把错误解剖锁进整段。
- 高分/二采：当前 tela 0.5.22 没有 `--latent-upscaler`（SelfLift 二采），只有 `--upscaler`（RelayVSR/SeedVR2）；官方 main 文档的 latent split 不能与 `--window-frames > 0` 同用。当前可行的是成片后用 SeedVR2 7B Sharp 超分（模型在 ComfyUI 目录），本项目尚未实测。原生提高分辨率（>0.7MP）会增加显存/耗时，当前 141 帧窗口已到 25.29/32 GiB。

## 8. 历史与作废内容

2026-12-16 清理：旧版本“按段独立生成，然后用上一段成片的尾帧/latent 当 AddGuide 继续接”的路线对换人长镜头已作废。它会把外部拼接的语义跳变带进成片；旧 ComfyUI-H3-Latent-Relay 的接线、8 步基线等不再作为本项目的长视频首选。保留的唯一原则是：**不把生成结果链式回喂，长镜头一次渲染，硬切按源片。**

（2026-12-02 的 ComfyUI Relay 实验数据不再维护。）

## 9. 本机画布落地与 `--extend` 路线（2026-12-23 补充）

57 项控件补丁（`patch_extend.py` / `patch_window_v2.py` / `fix_extend_default.py`）、`--extend` 方向 `:head`/`:tail` 纠正与三处互斥、`widgets_values_named` 坑、30 秒成片基线与 T-01/T-02（0.6.1 latent 续接）关系，见 `references/extend-vs-windowing.md`。接手长片任务请先读该文件再动手。
