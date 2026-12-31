# 2026-12-31 Ref2VA 后两段打戏提示词 × 打戏 Skill 综合比对

> 对象：`连续缠斗_提示词.txt`（Ref2VA 302，12s/4镜）、`收尾终结_提示词.txt`（Ref2VA 303，16s/5镜），前情 301（12s/4镜）作衔接参照。
> 依据：`action-choreography`、`h3-fight-pipeline`、`minimax-h3-action-prompt`。交付报告：`C:/Users/Administrator/WorkBuddy/2026-12-31-06-59-11/后两段提示词与打戏Skill综合比对.md`。

## 问题与结论
用户要求从 B站/夸克长图提取三段 Ref2VA 打戏提示词后，把后两段与打戏 skill 综合比对。

**引擎边界先分清**：这两段是 Ref2VA 分段式（`[00 首帧约束]` + `subject_definitions` + `summary` + `retention_analysis` + `detailed_description` + `overall_soundscape` + `non_diegetic_music`），不是 H3 15s 五段式。`action-choreography` 与 `h3-fight-pipeline` 的通用物理铁律全适用，但 H3 专属槽位（17k+5 帧格、RefMod、SHARPNESS、四道 gate 的时间戳正则）不可机械照搬；`time_budget_gate.py` 不解析 `[Shot N] (0s-3s)`，本次按 `time-budget.md` 标定表手工核算。

**合格项**：时间戳分段+因果衔接词、资产/参考图锁定、每段环境反馈、独立音效层+无配乐，均达到 skill 要求。

**硬伤（按危害排序）**：
1. 302 结尾 `Cut to black` + Subject 1 推近特写，与 303 首帧「砖洞+全景构图」要求冲突 → 取 302 尾帧当 303 首帧会锁死错误构图；需删切黑并让尾帧同构图。
2. 力学错配 V2 一票否决：302 S4 踢肋骨→`tumbling violently backward`（胸肋受力应折叠退步、双脚不离地）；303 S3 头槌撞鼻→额头瘀伤（受击部位错配）；303 S4 头下砸地反弹。
3. 四要素动作向量大面积缺环：`rains down hammer fists` / `rapid-fire barrage` / `narrowly escapes` / `reversing the position` 均为 `hit_reality_gate.py` 拦截的泛化写法。
4. 慢动作无时长与恢复边界：302 S4、303 S4 各声明一次 micro-slow-motion 但无时长，303 S4 正文散落 `in slow motion` / `snaps back to hyper-speed`。
5. 时间预算 9 拍仅 2 拍健康：302 S2 1.35×、S4 1.40×、303 S3 1.07× 超窗硬拒；303 S1 0.55× 密度不足；302 S3、303 S2/S5 余量不足。根因是先定 12s/16s 再均分每镜 3s。
6. 运镜唯一与 180° 轴线缺失：302 S1 `camera spins rapidly` + S3 over-the-shoulder shake + S4 low-angle；303 多机位切换且无轴线声明；高风险缠斗（空中缠腿双翻滚、figure-four 夹颈后翻摔）未拆 3–4 步轨迹。

报告附 302 S4 整段、303 S3 后半段、通用轴线+速度补句三处可直接替换的英文修订，以及出片抽帧验收重点（V1 拖影 / V2 力学 / V4 失衡延续 / V5 超窗漏拍 / 302-303 同帧比对）。
