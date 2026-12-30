# 上机前机械 gate（发送渲染命令前逐条核对）

> 硬纪律：任何参数先查官方推荐区间与示例配方，再上机落值；不得凭经验自造数值。
> 若要偏离官方区间，必须先写明原因并得到认可。

- [ ] 已先数脸高像素（YuNet / 人工 1:1）：≥110px 不用修；24–100px 集中走 facefix；24–39px 极小脸不幻想事后重建五官
- [ ] `--facefix` 的 `denoise` 落在官方 `0.55–0.75`（示例 0.65）+ `--refmod` + `--spark on` + `:feather=12`
- [ ] `--latent-upscaler ...:6+2:size=1920x1088` 配 `--steps 8`、`--spark on --spark-warmup 0`、`--prompt` 必填
- [ ] 未同时传互斥项：`--window-frames` / `--facefix` / `--upscaler` / `--denoise<1`
- [ ] 剪枝版 6 步 `lcm`（Use Base schedule=off）与未剪枝版 8 步 `euler` 未混用；切模前已 `POST /free`
- [ ] ComfyUI 0.49 Autogrow 动态输入为展平键 `ref_images.ref_image_0` / `ref_images.ref_image_1`，`conditioning` 接 `["8", 0]`
- [ ] 显存余量核对：2K 两阶段约 23.76 GiB；全幅 facefix 曾达 31.7 GiB 且 23 min 未落盘；4K 需 30.62 GiB（32GB 卡逼近上限，不推荐）
- [ ] 验收四件套齐备：同帧 1:1 目视 + 帧间差/首末差 + YuNet 脸高分布 + ROI 拉普拉斯/PSNR；结论写明边界，不外推
