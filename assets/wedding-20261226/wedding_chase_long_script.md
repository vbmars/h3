# 婚礼多人欢乐追逐 · 加长版分镜脚本

> 参考 `~/.codex/skills/guiji-wedding-mv`（`SKILL.md` / `references/script-and-prompts.md`）的 5–6 段分镜写法，替换为 7 人宴会厅追逐；动作密度按 `HANDOFF_MULTI_DESMEAR.md` §5 的 H3 约束编排。
> 主版本：**124 帧 / 24 fps / 5.167 秒**（`17n+5`，n=7），一次生成、片内不切镜。

## 一句话故事

> 婚礼宴席散场前，新郎牵着新娘在宴会厅里躲开亲友的打闹，一条红围巾被你来我往地争抢，最后七个人笑着围成一团停住。

## 为什么加长

原版 `wedding_chase_baseline_api.json` 是 73 帧 / 3.042 秒、3 段里塞 7 人扑近、扭身、撞肩、拉围巾、钻过、拍臂、定格；24 fps 下每人不到 10 帧，判分卡在 0.5–2.8s 出现半透明手臂拉丝。加长到 124 帧后，**每段 0.8–0.9 秒、每人每段最多一个动作、不出现 7 人同时扑向画面中心**，把同一场追逐摊开，保持 `locked-off` 固定机位与腰上中景。

## 分镜表（124 帧 / 5.167s，单镜固定机位）

| 时间 | 故事和演员动作（每段每人 ≤ 1 个主动作） | 景别和机位 | 结束状态 / 衔接 |
| --- | --- | --- | --- |
| 0.00–0.90s | 宴席厅金光里，七人同框。新娘 `<Character 1>` 与新郎 `<Character 2>` 牵手站在中央偏左，新郎侧身领新娘向前迈半步，新娘笑着把肩上的红围巾理顺；其余五人围成松散半圈拍手起哄。 | 腰上中景，35mm，locked-off 固定机位 | 两人牵手关系、围巾挂在左肩建立清楚 |
| 0.90–1.80s | `<Character 3>` 从左侧迈一步，伸手去够红围巾的尾端；`<Character 4>` 在 `<Character 3>` 身后踮脚笑、抬手轻拍自己胸口。新娘向右半转身把围巾收进怀里，新郎拉她的手往右挪半步。 | 同上，不切镜 | 围巾仍在新娘手里，左右站位不换边 |
| 1.80–2.70s | `<Character 5>` 从右侧前倾一步，伸手去拉新郎的袖口；`<Character 6>` 原地笑着抬起双手做「别抢」的手势；`<Character 7>` 从两人之间低身钻过半步，轻点一下新郎的手背。新娘双脚站定，双手把围巾举到肩侧。 | 同上，不切镜 | 右侧三人各自完成一个动作，不与左侧交叉 |
| 2.70–3.60s | 新娘反手牵住新郎往左带半步，围巾尾端从左肩自然摆到右肩；`<Character 3>` 与 `<Character 5>` 各后退半步让出通道，`<Character 4>` 与 `<Character 6>` 拍手，`<Character 7>` 退到画面右缘转身面向新人笑。 | 同上，不切镜 | 中央短暂让空，七人仍全部在腰上中景内 |
| 3.60–4.50s | 七人聚成松散半圆。新郎把新娘轻轻带回半步，新娘另一只手把围巾一端递向 `<Character 3>`，`<Character 3>` 伸手接住；`<Character 5>` 和 `<Character 6>` 同时把手放低，不再前扑。 | 同上，不切镜 | 围巾完成一次传递，动作幅度收小 |
| 4.50–5.17s | 所有人停住大动作，只剩笑声和肩膀轻抖；新郎新娘对视，`<Character 4>` 与 `<Character 7>` 举手鼓掌，红围巾自然垂落。 | 同上，不切镜 |  laughing huddle 定格收尾，留出笑声尾音 |

### 关键动作可验收时间

- **0.90–1.80s**：`<Character 3>` 伸手够围巾尾端，单拍完成，手臂边缘不得有半透明拖尾。
- **1.80–2.70s**：`<Character 7>` 低身钻过 + 点手背，是本片最快的一拍；抽 2.1s / 2.4s / 2.7s 三帧重点验手臂、头发、躯干边界。
- **3.60–4.50s**：围巾一端从新娘交到 `<Character 3>` 手中，验手部与布料不融化、不双影。
- **4.50–5.17s**：七人同框定格，验七张脸身份与服装一致性（与 `refpack/01..07` 对照）。

## 提示词与生成参数

- 英文 H3 提示词：`wedding_chase_long_prompt.txt`（与上方分镜逐段对齐，含正向 `SHARPNESS` 槽位与 `AUDIO` 行）。
- API 工作流：`wedding_chase_long_api.json`（沿用正确 L0 基线，只改 `length` 与 `prompt`）。
- 固定项：UNET `handtie_v2Sing_hybrid_anatomy_turbo_int8_minmaxxed.safetensors`；CLIP `qwen3vl_32b_minimax_h3_int8_convrot.safetensors`；视频 VAE `minimax_h3_video_vae_fp16.safetensors`；音频 VAE `minimax_h3_audio_vae_fp32.safetensors`；RefPack `wedding_chase_scene.references.safetensors`（7 人 + 场景）；1344×768；10 步 euler；cfg 1.0；seed 42；`negative_prompt` 空。
- 禁止项：`cinematic`、`natural motion blur`、`high detail`、`soft focus`、`dreamy`、`slow motion` 不出现在正文和负向词里；禁手持甩镜、环绕、快速推拉。

## 更长版（192 帧 / 8.0s，已产出并提交）

`17×11+5 = 192` 帧是下一档。加长时**不加快动作，而是加「呼吸拍」**，在上面 6 段之后接 3 段：

| 时间 | 故事和演员动作 | 景别和机位 | 结束状态 / 衔接 |
| --- | --- | --- | --- |
| 4.50–5.17s | 新娘与 `<Character 3>` 各持围巾一端轻轻来回拉一次，`<Character 3>` 松手，围巾回到新娘手里（衔接 3.60–4.50s 的递围巾） | 同上，不切镜 | 围巾回到新娘手中，动作收小 |
| 5.17–6.50s | 呼吸拍：新郎替新娘把红围巾在颈后拢好、轻轻整理，新娘站着对他笑；其余五人安静微笑看着，无人上前抢 | 同上，不切镜 | 情绪放缓，给时间维留出干净帧 |
| 6.50–8.00s | `<Character 4>` 举起手机做合影姿势，七人自然朝镜头靠拢，新郎新娘牵手笑出声，红围巾自然垂落 | 同上，不切镜 | 七人 laughing huddle 定格收尾 |

- 提示词：`wedding_chase_long192_prompt.txt`（2826 字符，8 段，禁词 0 命中）
- API 工作流：`wedding_chase_long192_api.json`（`length=192`，其余与 124 帧版同一 L0 基线）
- 若仍有时间维拉丝，按 `HANDOFF_MULTI_DESMEAR.md` §4 走 4080S 机（port <GPU_PORT_4080S>）的 V2 Desmear 串联，而不是靠继续加长或提分辨率。
