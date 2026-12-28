# H3 长片：窗口化 vs `--extend` 增量续接（本机 0.5.22 实测补丁与踩坑）

> 面向接手者：2026-12-23 在 `dsAI-Q/comfyui-h3-Tela` + `/opt/tela0522/bin/tela`（0.5.22 abi v5）+ ComfyUI 0.49 上把 57 项控件补丁、30 秒窗口化成片与 `--extend` 方向全部跑通。主 Skill 见 `../SKILL.md`；本文件补「怎么在画布里落地」和「两条长片路线怎么选」。

## 0. 三条路线怎么选（先定路线再动手）

| 路线 | 机制 | 本机状态 | 适用 |
|---|---|---|---|
| **A · 整镜一次窗口化（首选）** | 一次 `tela render` 内 `--window-frames 141 --window-overlap 39 --window-blend warmup:2:5 --window-rope local`，内部滑窗+重叠融合 | **已实测**：B 镜 1195f/49.8s/12 窗口（1360.8s，25.29GiB）；本机 30s 736f/30.67s（1441.6s，23.78GiB） | 连续长镜头、不能外部拼接的场景 |
| **B · `--extend` 增量续接** | 0.5.21/0.5.22 的 mask-bridge 锁定续写，`--extend <file>[:<frames>][:at=<idx>][:no-audio][:soft]` | 已在插件中打通控件与命令行（见 §2），**未做长片全片交付** | 已有成片要往后/往前接一段；`:soft` 可配 latent-upscaler，但与窗口分窗互斥 |
| **C · 0.6.1 latent 续接** | `Load Latent From Output` + `Prepare Continuation` + `Join H3 Segments` + `Prefix Noise ≈0.05` | **未动环境**，经验仓库 TODO `T-01/T-02` 待验证 | 解决双窗「重启动作编排」；必须平行环境，严禁原地升级 |

**硬规则**：不要把 10 秒一段独立生成再外部拼接（硬切接缝帧差为段内 10–13 倍，xfade 只抹亮度不接语义），也不要跨真实硬切做窗口融合（会生成坏手部结构）。这些在 `../SKILL.md` §5、§7 有量化实证。

## 1. 窗口化的硬参数与公式

- 帧格：`17k+5`（如 22/124/243/362/430/481/736/1195），24fps；目标长度向上取到帧格，成片再裁回。
- 窗口数：`1 + ceil((frames - 141) / (141 - 39))`，即 stride = 102；736 帧 → 7 窗口，1195 帧 → 12 窗口。
- 标准参数：`--window-frames 141 --window-overlap 39 --window-blend warmup:2:5 --window-rope local`，`euler` 10 步、CFG 1.0、seed 固定。
- **约束**：窗口化不支持 CFG > 1.0（`backend.validate_window` 本地挡掉）；`overlap < window_frames`；`warmup`/`average` 融合必须配 0-history sampler（`euler`），`er_sde` 只能用 `pin`。
- 提示词：一个总提示词用 `||` 分成 N 部分对应 N 个窗口，每部分沿用 ~0.5s 一拍结构；尾部可重复最后一部分承接动作。长镜头不要所有窗口写成同一个固定镜头。
- 首帧锚点：`--first-frame` 像素锁 frame 0（PSNR 42.9 dB），必须来自独立生成的干净帧，**不要链式用上一段生成结果做下一段锚点**。tela 0.5.22 允许 `--first-frame` 与图片 `--ref` 同用（旧插件校验会误拦，已由 `patch_window_v2.py` 放行）。
- 显存参考：1152×640（0.703MP）+ 141/39 窗口 → 25.29/32 GiB；768×1376（1.057MP）+ 同参数 → 23.78/32 GiB。

## 2. 本机 57 项控件补丁（不要 `git pull` 插件目录）

原始采样器 50 项；`patch_extend.py` 追加 6 项续写控件 + `patch_window_v2.py` 追加 2 项窗口覆盖控件 = 57 项（VIDEO 连线口不占 widget）。按顺序执行：

1. `research/patch_extend.py` — `backend.build_command` 加 `extend` 参数；`nodes.py` 追加「续写视频(VIDEO) / 续写视频路径 / 续写位置 / 续写锁定帧 / 续写软边界 / 续写不含音频」。
2. `research/patch_window_v2.py` — 放行 Ref2VA + 首帧锚点；追加「窗口帧数覆盖」「窗口混合参数」，覆盖 `window_plan` 结果。
3. `research/fix_extend_default.py` — 修正「续写位置」默认值与语义（见下）。

**`--extend` 方向坑（最容易搞反）**：tela 视频文件默认 `:head` = 把锚点放在目标**开头**、从其后继续生成，这才是「往后续写」；`:tail` = 把锚点放在目标末尾、往前补写。早期把 `:tail` 当「尾部接续」是错的，`fix_extend_default.py` 已把下拉改为「头部锁定（往后续写）:head / 尾部锁定（往前补写）:tail」。

**锁定帧跨度**：`39 + 51k` 帧（39 / 90 / 141 / 192 / 243），`续写锁定帧=0` 表示整段。

**三处互斥（补丁内已做本地报错）**：
- 「续写视频」与「H3 Latent」潜空间画布互斥（tela 不允许 `--extend` 与 `--canvas` 同用）；
- `:soft` 允许任意帧锚点并可配 `--latent-upscaler`，但与窗口分窗（分段数量 ≥ 2）不兼容；
- `:no-audio` 与「声音=沿用参考原声 forced」冲突，须改「生成声音」。

**运维**：重启后 `TELA_EXECUTABLE` 曾丢失，插件自动下载 0.5.26 导致行为不一致；恢复方式是停 ComfyUI → 删 `.runtime` → 注入 `TELA_EXECUTABLE=/opt/tela0522/bin/tela` 重启。**不要 `git pull` 插件目录**，会覆盖 57 项补丁。

## 3. 画布 / API 一致性（30 秒实战）

- 前端优先读 `widgets_values_named`，API 只读 `widgets_values` → 生成工作流必须删除 `widgets_values_named`，否则画布显示与执行参数错位（例：画布 euler 10 步+有声，API 却 lcm 4 步+静音）。
- 从画布工作流 + `/object_info` widget 顺序用 `research/wf_to_api.py` 精确导出 API，不手写 API JSON；跳过 `Note` 等 UI-only 节点。
- 30 秒成片基线：768×1376、736 帧=30.67s、euler 10 步、CFG 1.0、seed 42、生成声音、窗口 141/39/warmup:2:5/local、7 拍 `||` 分拍、G 版 frame0 首帧锚点、handtie + 3 fold LoRA + refmod×2 + `--shift 12/3` + fp16 编码/int8 解码。
- `deploy_30s_bundle.sh` 采用「单次提交 + 短连接查 history」；长 SSH 轮询约 5 分钟会被远端断开，不要依赖长连接等待循环。

## 4. 与 T-01/T-02（Tela 0.6.1）的关系

0.6.1 的 `Prepare Continuation` + `Prefix Noise ≈0.05` 是针对「续接后重复/重开动作编排」的新机制，可能解决我们双窗 141+141 第二窗重启打斗的问题；但它**仍在平行环境待验证**，不得覆盖 `/opt/tela0522`。在 T-02 出结论前，凡是「连续长镜头」一律按本 Skill 的 A 路线（整镜一次窗口化）执行，不要退回 10 秒分段外部拼接。

## 5. QC（必做）

1. `ffprobe` 核帧数/时长/分辨率/24fps/音轨。
2. 每 60 帧抽一张做 6×4 总览，看脸/身份/机位/手位/解剖/服装/糊斑。
3. 抽每个窗口边界前后帧拼图，逐帧灰度差对比段内中位数：正常边界应为 **0.59–1.12×**（B 镜 11 个边界实测），硬拼接缝通常 **10× 以上**。
4. 专门看历史问题位置与全段最大帧差位置；主观项必须亲眼抽帧，旧 `qc_gate.py`（124 帧固定阈值）不适用于长片。
