# 配方 05 · ComfyUI 0.49 Autogrow 展平键（参考图静默丢失修复）

## 症状
Ref2VA 两轮结果几乎逐帧相同，每步 **10.5 s**，参考图看似连上了实际被丢弃。

## 原因与修复
ComfyUI 0.49 Autogrow API 的动态输入必须用**展平键**：
```json
{
  "ref_images.ref_image_0": ["6", 0],
  "ref_images.ref_image_1": ["7", 0],
  "conditioning": ["8", 0]
}
```
嵌套写法 `"ref_images": {"ref_image_0": ...}` 会被**静默忽略、不报错**。

## 判据
- 10.5 s/步 = 参考图被丢弃；
- **14.4 s/步** = 参考图真正生效（五官、发型、红领贴合）。
- 连线槽位：`conditioning` 接 `["8", 0]`，不是 `["8", 1]`。

## 配套工作流
`dsai_h3_tela_ref2va.json`（同目录）为 ComfyUI H3 Tela Ref2VA 示例；官方首跑配方 `768×448 / 124 帧 / Turbo / Use Base schedule=off / 不叠加速 LoRA`。
