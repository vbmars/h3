---
name: h3-fight-pipeline
display_name: H3 格斗视频实战管线
display_name_en: H3 Fight Video Production Pipeline
version: 1.0.0
agent_created: true
description: |
  把 AI 格斗视频（尤其 MiniMax H3 / tela + ComfyUI Ref2VA 管线）从「过家家、慢动作、受力错配、提示词与成片不对应、快速运动拖影」修到可交付的实战方法。
  以动作时间预算排拍、四要素动作向量、L1-L3 打击反馈、受力点↔倒地力学一致性、反拖影槽位与四道发送前机械 gate 为核心，并附出片抽帧判分卡与批处理工程 SOP。
  触发场景：格斗视频、武打片、打戏提示词、打击感、过家家、慢动作、动作与提示词不对应、踢到腰腹却翻滚、H3 拖影双影、tela 长视频、长镜头、窗口化、--extend、latent 续接、ComfyUI H3 工作流。
  只做提示词与输入包约束和验收，不承诺成片效果，不替代 action-choreography / minimax-h3-action-prompt / video-error-guardrails 的基础写作与机制。
---

# H3 格斗视频实战管线

## 1. 定位与分工

本 skill 沉淀自 2026-12-23～26 在 `dsAI-Q/comfyui-h3-Tela` + `/opt/tela0522/bin/tela`（0.5.22）+ ComfyUI 0.49 上连续 20 余版实跑的成败经验，是**面向落地的复核层**，不是从零写提示词的基础教程。

| 已有 skill | 负责 | 本 skill 补上什么 |
|---|---|---|
| `action-choreography` | 通用动作戏分段、因果链、环境反馈、资产锁定 | 把「每段 ≤ 一组主动作」升级为**按单动作物理耗时反推时间窗与总时长**的硬预算 |
| `minimax-h3-action-prompt` | H3 15 秒中文武戏五段式格式 | 补 Ref2VA 双人身份锁定、腿法主导、真实受力反应与逐拍动作向量 |
| `video-error-guardrails` | L0–L4 防复发机制、账本、回归 | 补 6 类格斗专属硬检查脚本与出片逐帧判分卡 |

## 2. 主要解决的问题（全部来自真实翻车）

1. **过家家**：攻击写成打偏擦边（`passes just outside his shoulder`），命中没有反应（只写角度微调、退半步、归位站架）。根因是因果链缺环，不是力度形容词不够。
2. **动作向量缺环**：只写「打了一拳」「踢了一腿」，没交代谁用什么部位打向哪里、对手往哪躲/用什么挡、反击用什么部位朝哪里、击中后怎么变形失衡位移。
3. **时间预算崩坏（最隐蔽）**：不按单个动作的物理耗时排时间窗。例：`[1.2–2.6s]` 的 1.4 秒窗里塞了直掌推胸(0.30s) + 高右扫踢(0.55s) + 腾空背身回旋踢(0.85s) + 三次受击反应(1.35s) ≈ **3.05s，超窗 2.18 倍**；模型只能压缩、提前、漏做，或自补一个前滚翻来消化堆积的高踢。反过来把一个 0.3 秒动作摊进 2 秒窗，就得到慢动作。
4. **受力点与倒地力学错配**：腰腹/胸肋/中段踢受力却写成头下脚上后翻或前滚翻。腰腹受力只能躯干折叠、膝盖发软、退一整步、双脚不离地；后翻只能由低扫踢掉支撑脚脚跟/踝引发。
5. **提示词与成片不对应**：时间戳对 H3 只是软约束；拍数过多 + 文本超长 → 时间漂移、动作重排、自补动作。先逐帧定位漂移点，再减拍/压文本，不要靠堆禁令。
6. **H3 快速运动拖影 / 双影**：出拳、抬腿、转身边缘半透明拖尾、双脸、悬空色块。先排除基线配置跑偏，再用 SHARPNESS 槽位 + 出片抽帧一票否决；已成型的双影需 V2 Desmear 串联修复。
7. **小脸融化 / 画面发糊（Face Melt）**：静止段也糊、五官与手指扭曲、皮肤油腻。与拖影不同病因：正解是**原生高分辨率重渲染（1→2 MP、关 Turbo/LoRA）+ 逐帧 Lanczos 下采样回目标分辨率**，只对问题镜头局部重渲；事后 upscale 与加 SHARPNESS 都治不了。**边界（2026-12-26 复核）**：这是「多人小脸/细节修复」的可靠方案，但不治时间维拖影、不治多人长片身份串位；必须接回音频并用 1:1 脸部 crop 验收。详见 `references/h3-face-melt-resolution.md` §8–§9（§9 为端到端步骤）。
8. **工程错位**：`widgets_values_named` 残留导致画布与 API 不同、首帧未断链、重启后 `TELA_EXECUTABLE` 丢失而误下载 0.5.26、长 SSH 轮询断连产生误导性失败通知。

## 3. 具体方法（按顺序执行，不可跳步）

### STEP 0 · 锁 L0 基线（先排除配置跑偏）

锁定已出好片的全套参数：checkpoint / quant / sampler / steps / seed / refmod / LoRA / 帧数网格 `17k+5` / `TELA_EXECUTABLE` / ref 图映射 + **原生分辨率（MP）**。一次只改一个变量。拖影和画质差**先核对基线**，不要先怪提示词或加步数；确认是 Face Melt 后按 `references/h3-face-melt-resolution.md` 做「局部原生高分辨率重渲 + Lanczos 下采样」。详见 `references/pipeline-sop.md`。**提交前先跑只读 preflight**：`python scripts/preflight_h3_runtime.py --host <GPU_HOST> --port <GPU_PORT>`（单次 SSH 合并检查 `TELA_EXECUTABLE`、`.runtime/`、插件 md5、版本、权重、队列、显存，T-15 脚本化；BLOCK 即不得提交）。

### STEP 1 · 先排时间预算，再写拍（核心）

按 `references/time-budget.md` 的动作耗时表估算每一拍：

```
拍预算 = Σ(该拍每个动作的物理耗时) + 0.45s × 命中数
判据：0.65 ≤ 预算/窗长 ≤ 0.85 为健康；> 1.05 必须延长时长或减动作；
      单动作 <0.6s 却独占 ≥1.8s 窗 → 慢动作，必须压缩窗或补因果事件。
```

总时长由预算之和决定，**不是先定 10 秒再均分每拍 2 秒**。H3 合法帧格 `17k+5`（24fps）：124 帧=5.167s，192 帧=8.0s，243 帧=10.125s，超出此网格要窗口化。

### STEP 2 · 逐拍写四要素动作向量

每一拍必须交代完整，缺项不发：

| 要素 | 要求 |
|---|---|
| 攻击向量 | 同一句内「攻击部位 + 指向动词 + 目标身体部位」；禁 `body strike` / `strike` 等泛化词 |
| 躲/挡向量 | 写了躲必须同句写往哪躲（screen-left/right、inside/outside、crosswise）；写了挡必须同句写用什么挡（forearm/shin/knee/palm） |
| 命中反应 | 形变 + 重心破坏 + 至少一整步位移 + 地面反馈（鞋痕/板缝扬尘/震颤），下一拍从失衡态继续 |
| 反击向量 | 反击方用什么部位朝哪里反击，并让对手产生可见反应 |

### STEP 3 · 强制槽位机械注入

提示词必须自带以下槽位，由脚本注入或复制，不靠自由发挥：

- `ASSET LOCK` + `180-DEGREE AXIS LOCK`（图1=谁、图2=谁、轴线、机位、运镜）
- `FULL REAL-TIME SPEED`（无慢动作/定格/威亚，第 0 帧即战，格斗站架+拳击步，不跳舞步）
- `IMPACT RULES`（Lv1–Lv3 分级，每击接触点+形变+失衡+整步位移+地面反馈，`impact_gate.py` 机械注入）
- `LEG-DOMINANT CHOREOGRAPHY`（腿法主导 + `STRICT MECHANICS` 力学因果铁律）
- `COUNTER-ATTACK BY THE MAN`（对手不是靶子）
- `SHARPNESS`（反拖影，`desmear_gate.py` 强制）
- `overall_soundscape:` 独立音效层 + `non_diegetic_music: None.`

### STEP 4 · 四道发送前 gate（全过才允许提交）

```bash
SK=~/.workbuddy/skills/h3-fight-pipeline/scripts
python $SK/time_budget_gate.py <prompt> --table   # 时间预算，超窗/慢动作硬拒
python $SK/hit_reality_gate.py check <prompt> --table  # 四要素 + 力学一致性 impact-006
python $SK/impact_gate.py check <prompt>          # 强制槽位 + 腿法占比 + 源片覆盖
python $SK/desmear_gate.py <prompt>               # 反拖影禁令 + SHARPNESS 槽位
```

每次新增失败案例，把失败提示词加入回归集，确认 gate 会拒它才收工。

### STEP 5 · 出片后逐帧目视判分（唯一 oracle）

按 `assets/scorecard.md` 抽帧：首帧站架、每记击打接触瞬间、倒地力学链、快速运动边缘、收尾喘息。拖影/双影与受力错配**一票否决**。文本读不出像素，一律标「需人工目视确认」。

### STEP 6 · 工程执行纪律

服务器操作合并为**单次 SSH 批处理**；提交与等待分离（单次短连接提交 + 短连接轮询 history/文件），禁止长连接等待；工作流导出前清 `widgets_values_named`、断首帧、用画布工作流直出 API。详见 `references/pipeline-sop.md`。

### STEP 7 · 小脸/细节修复（Face Melt 处方，按需，不改提示词只改渲染）

出片抽帧确认是 **Face Melt**（静止段也糊、五官/手指融）而非拖影后，走同一套 L0 基线的**分辨率单变量**流程（详见 `references/h3-face-melt-resolution.md` §9）：

1. **F0 判定**：静止帧也融 → 本条；只有快动作边缘拉丝 → 走 `h3-desmear.md`，本条无效。
2. **F1 定档**：只重渲问题镜头；2 MP 需 32 倍数（横屏 `1888×1088`，竖屏 `1088×1952`），主线保持 1 MP（`1344×768` / `768×1376`）。
3. **F2 派生**：`python scripts/hires_face_api.py <baseline_api.json> --width 1888 --height 1088 --prefix ... --object-info /tmp/oi.json --out ...`——脚本只改 width/height/prefix 并打印 diff，其余（模型/10 步/seed/prompt/RefPack/LoRA）必须零改动。
4. **F3 提交**：单次 SSH 批处理；POST 体必须 `{"prompt": api}`；先 `/free` 清显存缓存、看 `/queue`；73 帧 2MP 约 6–8 分钟。
5. **F4 缩回**：`python scripts/downscale_lanczos_api.py --input-video ... --width 1344 --height 768 --fps 24 --prefix ... --out ...`——纯 CPU 逐帧 Lanczos 落回主线；`StartLoop.mode="List"`、`EndLoop.accumulate=true`、`CreateVideo.audio` 接 `GetVideoComponents.audio`（漏接=静音）。
6. **F5 验收**：1MP 基线 / 2MP 直出 / 2MP+缩回三版同帧 **1:1 crop** 对照小脸与手指；**拖影项仍不过 → 转 V2 Desmear**，2 MP 不治拖影；缺人/串脸 → 转首帧 I2V 或拆 ≤3–4 人镜头。

## 4. 资源索引

- `references/time-budget.md` — 动作耗时标定表、排拍法、v8/v9 真实算账案例
- `references/mechanics-and-vectors.md` — 四要素动作向量、力学一致性铁律、打击反馈分级、常见翻车对照
- `references/h3-desmear.md` — H3 快速运动拖影/双影专项：成因、分层强制、出片修复三条路、V2 Desmear 串联、抽帧判分卡；§7 婚礼实测（低运动→仅 2×）、§8 格斗实测（V2V 输入视频图 `MiniMaxH3FantasticVideoEditLatent` + `ImageToVideo` 借 cond，10s 全片 583f 在 32GB 必 OOM → 切 73f 窗口 175f 成功；dilations `[4,2,2,4,4,4,1,1,4,2,2,2,1,1,1]` → ghost 明显减少但柔边仍在）
- `references/h3-face-melt-resolution.md` — H3 小脸融化/画面发糊专项：原生 1–2 MP 局部重渲 + 关 Turbo/LoRA + 逐帧 Lanczos 下采样工作流（与拖影区分）；§9 为端到端 F0–F7 执行 SOP
- `scripts/hires_face_api.py` / `scripts/downscale_lanczos_api.py` — 小脸修复 F2 派生 2MP API（只改分辨率+前缀、带校验与 diff） / F4 生成 Lanczos 缩回主线 API（已按 0.49 实测接口校正）
- `references/pipeline-sop.md` — ComfyUI H3/Tela 画布工程 SOP、批处理纪律、验收流程
- `references/handtie-pika-turbo.md` — **handtie + Pika H3 Flex Turbo 8 步用法归一**：官方推荐配方（7 文件选型 / strength 1.0 / CFG 1.0 / shift 6.0|12.0+3.0）、RunningHub p82 实跑配方与偏离标注、本机 handtie_v2Sing 基线边界与 T-17 A/B 计划
- **长视频 / 长镜头 / latent extend 请看独立 Skill `h3-long-video`**（`~/.workbuddy/skills/h3-long-video/SKILL.md` + `references/extend-vs-windowing.md`）：整镜一次窗口化 141/39/warmup:2:5、57 项补丁、`--extend` 方向与互斥、QC 边界帧差判据
- `scripts/preflight_h3_runtime.py` — T-15 脚本化只读 preflight：单次 SSH 查 `TELA_EXECUTABLE`/`.runtime/`/插件 md5/0.5.22 版本/权重/队列/显存，三态 PASS/WARN/BLOCK，可选 `--workflow` 校验画布一致性（不修复、不停服）
- `scripts/time_budget_gate.py` / `hit_reality_gate.py` / `impact_gate.py` / `desmear_gate.py` — 四道发送前机械 gate
- `assets/prompt-template.txt` — 英文槽位模板（含 SHARPNESS 与 STRICT MECHANICS）
- `assets/scorecard.md` — 出片目视判分卡（含拖影一票否决）
- **`assets/fight-v11/` — 格斗 v11 可复现包（新会话/新机器直接还原用）**：`RESTORE.md`（还原步骤、权重/LoRA/RefMod 清单、验收与坑）+ `prompt_v11.txt` + `build_v11.py` + `wf_to_api.py` + base/v11 工作流 JSON + `deploy_source_v11_bundle.sh` + 服务器实部署插件副本 `plugin_comfyui-h3-Tela/`。要「跑出 v11」先读 RESTORE.md。**2026-12-28 服务器核查：ComfyUI 重启后 `TELA_EXECUTABLE` 丢失且插件 `.runtime/` 存在（老坑，待 `TODO.md` T-15 修复），重跑格斗前先按 RESTORE §6 检查、勿擅自停服**

## 5. 边界与诚实原则

- 不承诺打击感、流畅度或成片效果；只能保证输入包结构正确与机械检查通过。
- 不能从提示词文本判断的错误（脸漂移、拖影、穿模、力度）直说判断不了，要求看片抽帧。
- 不伪造渲染结果；不展示凭据、token、密钥。
- 视频生成成本高于文本修改，交付前附「建议人工先审一遍再投」。
