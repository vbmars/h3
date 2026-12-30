# 配方 04 · 机位层治本（多人分散 + 锁广角的唯一解）

## 结论
24–39px 极小脸在任何事后方法里都只能让边缘更实，恢复不出大脸级五官——这是**源像素上限**。要真正清晰，只能在生成阶段给足真实像素：中近景锚图，脸高 **100px+**（实测近景 200px+ 眼型、唇形、发髻与参考贴合）。

## 三档景别 token（同参考、同提示词，只换景别标记）
```
[CAMERA CLOSE-UP …]     # 脸高 200px+，五官可验收
[CAMERA MEDIUM SHOT …]  # 脸高约 100px+，身份可判
[CAMERA WIDE SHOT …]    # 站位稳定，脸约 12px，五官不可判
```

## 实测（HandTie 底模 Ref2VA）
- 底模：`handtie_v2Sing_hybrid_anatomy_turbo_int8_minmaxxed.safetensors`
- 调度：`BasicScheduler(simple, steps=8, denoise=1.0)` + `euler` + `BasicGuider`
- 耗时：CLOSE 160.8 s / MEDIUM 155.8 s / WIDE 140.4 s；峰值 31.96 / 32 GiB
- 7/7 身份清晰，无串脸、无崩脸；**本次未做远景小脸处理**
- 代价：广角站位与面部特写要取舍，拍两次各拿一次（65 s/张锚图）

## 调度互斥（必须先查）
- EverWorld Omni 1.0 剪枝版：6 步 `lcm` + `Use Base schedule=off`，**不叠加速 LoRA**；
- HandTie 未剪枝：8 步 `BasicScheduler(simple, 8, 1.0) + euler + BasicGuider`，**不能用 Omni 6 步 lcm 表**；
- 切模前先 `POST /free` 腾显存，否则 28 GiB + 21.5 GiB 直接 OOM。

## 验收
`../hook_compare.png`（12px 远景 ↔ 200px+ 近景）、`../evidence/` 中 `handtie_shots_big.png` 相关对照。
