# 2026-12-30 UniVA-Skill 逐项对照 `h3-fight-pipeline`

## 背景与来源

用户问「univa-skill 你知道吗」并要求「拉下来细看，逐项对照 h3-fight-pipeline」。
对象：`UniVA-Verse/Univa-Skill`（https://github.com/UniVA-Verse/Univa-Skill ，MIT，TS + Python 后端，2026-08 建、2026-12-24 最后推送，16 star），稀疏克隆到工作区 `research/univa-skill/`（只取 `skills/`、`pipeline_defs/`、`scripts/`、根文档，未拉演示媒体）。
对照基线：本机 `~/.workbuddy/skills/h3-fight-pipeline/`（SKILL.md + 6 篇 references + 5 个 gate/API 脚本 + `assets/fight-v11/` 复现包），并关联独立 Skill `h3-long-video`。

## UniVA 的实际结构（细看后）

三层 Skill 架构，共 100+ 个 md：
- `skills/core/`（14 个）：MCP 工具输入/输出/前置检查/返回策略/失败形态契约，覆盖 `wavespeed-video-gen`、`ark-video-reference-upload`、`video-editing`、`ffmpeg-merge`、`remotion-compose`、`localization`、`prompt-validator` 等。
- `skills/creative/`（18 个）+ `skills/themes/`（21 个）：多数是**模板化短文档**（一句 Guidance + 固定 Required Outputs / Review Questions / Common Pitfalls 复用段），如 `duration-planning.md` 仅一句「按叙事节拍和 provider 约束分配，不均分」。
- `skills/meta/`（22 个）：`media-review-gate.md`、`quality-gate.md`、`checkpoint-protocol.md`、`artifact-provenance.md`、`checkpoint`/`reviewer`/`output-judge` 等治理与留痕。
- `skills/pipelines/**` + `pipeline_defs/*.yaml`：多「导演」角色按 YAML 阶段推进（story-video 7 阶段：idea→script→scene_plan→assets→edit→compose，带 `checkpoint_required`、`human_approval_default`、`review_focus`、`success_criteria`、`budget_default_usd`、`max_revisions_per_stage`）。
- `skills/agent-integrations/`：Codex / Claude Code / 外部 Agent 接入指引；`scripts/preflight_media_runtime.py` 做 ffmpeg/ffprobe/依赖/配置自检（`LOCAL_PASS` / `READY_UNTIL_PROVIDER` / `CHECK_FAILED`）。

## 逐项对照表

| 维度 | UniVA-Skill | `h3-fight-pipeline` | 判读 |
|---|---|---|---|
| 定位 | 通用 AI 电影编排框架，多 provider 抽象 + 本地 Web 剪辑器 | H3/Tela 格斗实跑复核层，只管输入包约束与验收 | 上层编排 vs 领域深度，不是替代关系 |
| 时间/排拍 | `duration-planning` 一句「按叙事节拍 + provider 约束，不均分」；YAML 校验总时长 ±10% | `time-budget.md` 24fps 单动作实测耗时表 + `Σ动作 + 0.45s×命中数` + `0.65≤预算/窗长≤0.85` + `17k+5` 帧格 + `time_budget_gate.py` 硬拒 | 我们量化且可机械执行，明显领先 |
| 动作与力学 | 全库无 physics/mechanics/motion blur 相关规则 | 四要素动作向量 + `impact-006` 受力↔倒地力学铁律 + L1–L3 反馈 + `hit_reality_gate.py` / `impact_gate.py` | UniVA 空白 |
| 提示词门禁 | `prompt-validator` 校验「不空泛/不冲突/符合已批准计划」，不含格斗槽位 | 强制 `ASSET LOCK` / `180-DEGREE AXIS LOCK` / `FULL REAL-TIME SPEED` / `IMPACT RULES` / `LEG-DOMINANT` / `SHARPNESS` / `overall_soundscape` + `desmear_gate.py` | 我们是硬槽位 + 脚本注入，UniVA 是通用语义校验 |
| 身份/资产 | `character-consistency` 要求 identity/wardrobe anchors + drift checks（原则层） | RefPack/RefMod 锁身份、图1/图2 角色映射、多人串位归因、`hires_face_api.py` 只改分辨率前缀 | 我们落到具体模型机制与实证 |
| 出片质检 | `quality-gate` 只校验「必需产物/字段/路径/依赖/审阅状态」；无像素判读 | `assets/scorecard.md` 抽帧目视判分卡，拖影/双影与受力错配一票否决；文本读不出像素就标「需人工目视」 | UniVA 是流程 QA，不是画面 QA；不可替代 |
| 缺陷处方 | 无拖影、Face Melt、小脸、长片续接任何处方 | `h3-desmear.md`（V2 Desmear / 73 帧窗口）、`h3-face-melt-resolution.md`（F0–F7 1→2MP + Lanczos）、2MP 偏移 SIFT 量化、`h3-long-video`（141/39/warmup:2:5、57 项补丁、`--extend` 方向） | 我们核心护城河 |
| 参数纪律 | 「按核心 Tool Contract 抄 MCP 请求」，但默认 provider 参数来自 ARK/WaveSpeed | 【HARD】先查官网使用说明与官方推荐区间再落值（Tela CLI help、Pika-Labs 模型卡 `handtie-pika-turbo.md`），偏离须说明并获认可 | 我们已沉淀为纪律 |
| 审批门禁 | **强**：`media-review-gate.md` MANDATORY，生成/变更前必须出 `shot_plan.json` + validation/review，停在 `awaiting_human`；审批绑定具体 plan 版本，修订即失效；禁止静默改写已批准 prompt/参数 | 四道发送前 gate 全过即可提交（技术性硬门禁），无「人工批准具体 API 摘要」步骤 | UniVA 明显更强，值得借鉴 |
| 留痕/复现 | **强**：`artifact-provenance.md` 记录 plan hash、输出文件 hash、append-only 执行回执、实际成本、单次续接 token；`delivery_report.json` 链接计划/审批/结果 | `vbmars/h3` + `exp.py` 跨会话接力、`assets/fight-v11/RESTORE.md` + v11 全套输入包；单次实验证据靠 notes 手写 | 两边互补：我们重跨会话记忆与复现，它重单次执行审计 |
| 环境自检 | `scripts/preflight_media_runtime.py`（ffmpeg/ffprobe/依赖/config，输出 LOCAL_PASS/READY_UNTIL_PROVIDER） | `RESTORE.md` §6 与 `TODO.md` T-15 人工核查 `TELA_EXECUTABLE` + `.runtime/` | 它的自检形态可脚本化补我们 T-15 老坑 |
| 编排/流水线 | 7 份 YAML 阶段定义 + multi-director + budget/revision 上限 + 本地 Web Studio 多轨剪辑、SRT/VTT、WebCodecs MP4 导出 | 单一线性 STEP 0–7 + 独立长片 Skill；后期字幕/剪辑另走 `research/youtube/engine.py` | UniVA 编排与剪辑工具链更完整 |

## 结论与可迁移清单

**结论：互补，不是替换。** UniVA 是「流程治理 + 通用编排 + 本地剪辑」的上层框架，我们的 `h3-fight-pipeline` 是它缺失的「H3 物理层 + 缺陷处方 + 官方参数纪律」。把我们的管线接进 UniVA 需要写自定义 MCP 工具契约替换默认 ARK/WaveSpeed provider；反过来把 UniVA 的流程治理搬进我们的体系是低成本高收益。

### 可直接借鉴（流程层，待用户决定是否实施，本轮只调研不动手）
1. `awaiting_human` 审批门禁 + 审批绑定 plan 版本/内容 hash（提交 GPU 前展示 API JSON 关键参数摘要，等明确批准；修订即失效），与我们的「锁 L0 基线、一次只改一个变量」天然契合。
2. `delivery_report.json` / append-only 执行回执：记录 plan hash、输出文件 hash、实际耗时、参数 diff，补齐我们单次实验审计（与 `exp.py` 跨会话交接互补）。
3. `preflight_media_runtime.py` 形态 → 脚本化 `TELA_EXECUTABLE` / `.runtime/` / 帧格 / 权重检查，正好防 T-15 那类重启后回落老坑。
4. `pipeline_defs/*.yaml` 的阶段字段（`checkpoint_required` / `human_approval_default` / `review_focus` / `success_criteria` / `max_revisions_per_stage`）可作为 SOP 阶段化的数据格式；`max_revisions_per_stage` 有助控制无休止试错。
5. 「执行不得静默改写已批准 prompt/参数」写进工程纪律，与 STEP 0 合并。

### 明确不搬
- 默认云 provider（ARK/WaveSpeed）及其 MCP 契约：跑不到本地 Tela/ComfyUI。
- 模板化 Creative Skills 的一句话 Guidance：对格斗质量无增量，反而稀释硬规范。
- `quality-gate.md` 的「所有输出英文」与「只查产物字段不查像素」：与中文场景、目视判分卡冲突。

### 若未来把 H3 接入 UniVA，不可丢失的领域资产
时间预算表与四道 gate、四要素向量与 impact-006、拖影/Face Melt/2MP 偏移/长片窗口化处方、官方推荐参数纪律、`assets/fight-v11/` 复现包、`exp.py` + TODO 接力协议。

## 状态
本轮仅完成源码拉取（工作区 `research/univa-skill/`，稀疏克隆 100+ skill 文档）与逐项对照，未修改 `h3-fight-pipeline`、未接入任何 MCP、未动服务器。
