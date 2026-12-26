# 「云智慧」品牌徽记（所有视频默认佩戴）

来源：2026-12-25 微积分系列定稿 → `publish-kit/云标志_Wz定稿_透明.png`（用户定稿：W/z 混排云形、云弧细黄边 #FFE066 + 四叶黄星芒、W 与 z 蓝紫渐变、保留负形）。

## 文件
- `yunzhihui_logo.png`：透明底 810×492 RGBA —— **唯一正式用图**（叠加画面、角标、封面、片头片尾）。
- `yunzhihui_logo_dark.png`：深底 1024×1024（备查/深色封面底图）。
- `stamp.py`：Pillow 直接贴角标的小工具（`from stamp import logo_stamp, stamp`）。

## 默认佩戴规范（1920×1080）
- 位置：画面左上角，随底图通栏色条下方；`x=80, y=27`（单行顶栏）。
- 尺寸：徽记高 34px（宽≈56）；最小不低于 26–28px 高，封面/片尾可放大到 64–120px 高，保持 810:492 比例。
- 组合：`[徽记] 云智慧 · 主题文字（中英可并列）`；「云智慧」用白色粗体（msyhbd 25）突出，主题文字用灰（MUTED），英文副题 19px 灰蓝。
- 透明度：0.9–0.96；每帧常驻，不淡出；不得遮挡标题、右上章节号、底部字幕与注释。
- 全片一致：片头/正文/逐图高亮分镜/片尾/封面都带；就一层贴在底图引擎的 `base_canvas` 里，自然继承到所有分镜。
- 不与其它台标混贴；不使用早期 A/B/C 草稿与未定稿星芒版本。

## 调用
```python
import sys; sys.path.insert(0, r"C:/Users/Administrator/.workbuddy/assets/brand")
from stamp import stamp
stamp(im, x=80, y=27, h=34, name="云智慧", title=" · MiniMax H3 实战", font_path="C:/Windows/Fonts/msyhbd.ttc")
```
