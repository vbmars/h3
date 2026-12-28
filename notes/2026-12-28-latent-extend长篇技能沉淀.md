# 2026-12-28 · latent extend / 长篇做长片的技能沉淀（新对话必读）

> 结论先行：**MiniMax H3 做长篇的首选是「整镜一次窗口化」，不是 10 秒分段后外部拼接，也不是 `--extend` 增量续接。** 这套路线在 tela 0.5.22 上已实测到 1195 帧 / 49.8s / 12 窗口与本机 736 帧 / 30.67s / 7 窗口，接缝帧差为段内的 0.59–1.12×。此前这套技能只有一份旧文档躺在 `~/.dsh/skills/h3-long-video/`，既没进用户级 Skill 目录也没上传本仓库，导致新对话按 0.6.1 的 latent 续接文档讨论长片、对已实测路线一无所知。本次已双端补齐。

## 1. 为什么新对话「掌握为 0」

- 2026-12-16 写的 `h3-long-video` 技能（1195 帧 B 镜实测）一直在 `C:/Users/Administrator/.dsh/skills/h3-long-video/SKILL.md`，不在 `~/.workbuddy/skills/`；本仓库 `skills/h3-fight-pipeline/` 的 `pipeline-sop.md` 只留了 2 行参数摘要，没有窗口化原理、QC 判据、失败模式和 `--extend` 补丁细节。
- 2026-12-23 又在本机画布上补了 57 项控件补丁和 30 秒成片，这些只留在工作区 `research/patch_extend.py`、`patch_window_v2.py`、`fix_extend_default.py`、`build_30s_windowed.py` 与当日日志里，未进 Skill/仓库。
- 结果：新对话从 Tela 0.6.1 的 `Load Latent From Output` / `Prepare Continuation` / `Join H3 Segments` / `Prefix Noise` 出发谈长片，把「待验证的续接路线」当成唯一路线，不知道 0.5.22 上已有一条验证过的整镜窗口化路线。

## 2. 三条路线与适用边界

| 路线 | 机制 | 状态 | 适用 |
|---|---|---|---|
| **A · 整镜一次窗口化（首选）** | 一次 `tela render` 内 `--window-frames 141 --window-overlap 39 --window-blend warmup:2:5 --window-rope local`，内部滑窗+重叠融合 | 已实测：1195f/49.8s/12 窗（1360.8s、25.29GiB）；736f/30.67s/7 窗（1441.6s、23.78GiB） | 连续长镜头、必须语义连续 |
| **B · `--extend` 增量续接** | 0.5.21+ mask-bridge 锁定续写，`--extend <file>[:<frames>][:at=<idx>][:no-audio][:soft]` | 控件与命令行已打通，未做长片全片交付 | 已有成片往后/往前接一段 |
| **C · 0.6.1 latent 续接** | `Prepare Continuation` + `Join H3 Segments` + `Prefix Noise ≈0.05` | TODO `T-01/T-02` 未动环境 | 解决双窗「重启动作编排」；必须平行环境 |

**两条禁令**：① 不把 10 秒一段独立生成再外部拼接（硬切接缝帧差 20.6/25.8/22.7，段内中位约 2，即 10–13×；11 帧 xfade 数值回到 1× 但动作仍不连贯）；② 不跨真实硬切做窗口融合（seg13+14 出现手腕/手指坏结构）。按真实硬切分镜头，镜头内一次生完，帧数取 `17k+5` 向上取整后裁回。

## 3. 必须记住的参数与公式

- 帧格 `17k+5` @24fps（22/124/243/362/430/481/736/1195）；窗口数 `1 + ceil((frames-141)/102)`。
- 标准参数：`141 / 39 / warmup:2:5 / local`、`euler` 10 步、CFG 1.0、固定 seed；窗口化不支持 CFG>1.0，`warmup`/`average` 必须 0-history sampler（`er_sde` 只能 `pin`）。
- 提示词用 `||` 分 N 部分对应 N 窗口，每部分沿用 ~0.5s 一拍；尾部可重复最后一部分承接动作；参考视频默认广播到所有窗口，限定作用域用 `:w0`。
- `--first-frame` 像素锁 frame 0（PSNR 42.9 dB），必须是独立生成的干净帧，禁止链式回喂上一段结果；0.5.22 允许 `--first-frame` 与图片 `--ref` 同用。

## 4. 本机 57 项补丁与 `--extend` 方向坑

- 原采样器 50 项 + `patch_extend.py` 6 项续写 + `patch_window_v2.py` 2 项窗口覆盖 = 57 项（VIDEO 口不占 widget）。**禁止 `git pull` 插件目录**（会覆盖补丁）；重启后 `TELA_EXECUTABLE` 丢失会自下 0.5.26，须删 `.runtime` 并注入 `TELA_EXECUTABLE=/opt/tela0522/bin/tela` 重启。
- **方向最容易搞反**：`:head` = 锚点放目标开头、从其后继续生成 = **往后续写**；`:tail` = 锚点放目标末尾、往前补写。`fix_extend_default.py` 已把下拉纠正为「头部锁定（往后续写）:head / 尾部锁定（往前补写）:tail」。
- 锁定帧跨度 `39+51k`（39/90/141/192/243）；三处互斥：`--extend` 与 `--canvas` 互斥、`:soft` 与窗口分窗互斥、`:no-audio` 与 `forced` 原声互斥。
- 画布/API 一致性：必须删 `widgets_values_named`（前端优先读它、API 只读 `widgets_values`），用 `wf_to_api.py` 按 `/object_info` 顺序导出；`deploy_30s_bundle.sh` 用「单次提交 + 短连接查 history」避免长 SSH 轮询被断。

## 5. QC 判据

每 60 帧抽帧做 6×4 总览；抽每个窗口边界前后帧算灰度差，正常应为段内中位数的 **0.59–1.12×**，硬拼接缝通常 **10× 以上**；旧 `qc_gate.py`（124 帧固定阈值）不适用长片，主观项必须亲眼看。

## 6. 新对话的入口与接手动作

- 用户级 Skill：`~/.workbuddy/skills/h3-long-video/`（`SKILL.md` 主文档 + `references/extend-vs-windowing.md` 本机 57 项补丁与 `--extend` 细节）。
- 本仓库同步副本：`skills/h3-long-video/`；`skills/h3-fight-pipeline/SKILL.md` 的资源索引已加指针。
- 凡是涉及「H3 长片 / 长镜头 / 窗口化 / `--extend` / latent 续接」，先读上述两份文档再动手；T-02 的 0.6.1 续接实验必须另开平行环境、保留 `/opt/tela0522` 回退，在出结论前长镜头一律走 A 路线。
