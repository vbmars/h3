# -*- coding: utf-8 -*-
"""2026-12-29 · EverWorld Omni 1.0 Turbo 剪枝 vs HandTie 8 步蒸馏：同链路 Ref2VA 双模型比对（中英双语）。"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import engine as E

E.A = HERE / "assets"
E.OUT = HERE / "tech_video"
E.OUT.mkdir(parents=True, exist_ok=True)
E.LOGO_PNG = E.A / "logo_yunzhihui.png"
E._LOGO_CACHE.clear()
E.BRAND_CN = "EverWorld Omni vs HandTie  ·  双模型 Ref2VA 实测"
E.BRAND_EN = "  ·  Two H3 Checkpoints, One Pipeline"

F, A = E.F, E.A
CYAN, ORANGE, GREEN, RED, WHITE, MUTED, VIOLET = E.CYAN, E.ORANGE, E.GREEN, E.RED, E.WHITE, E.MUTED, E.VIOLET


def spot(**kw):
    kw["kind"] = "spot"
    kw["narr"] = "".join(s["say"] for s in kw["stages"])
    kw["narr_en"] = " ".join(s["say_en"] for s in kw["stages"])
    return kw


def _specs_card(im, d):
    E.draw_table(d, ["维度 Spec", "EverWorld Omni 1.0", "HandTie 8-step"], [
        [("权重", "Checkpoint"), ("19.68 GiB · AdaLN 剪枝 INT8", "Turbo pruned INT8 ConvRot", CYAN),
         ("21.5 GiB · 未剪枝 INT8 ConvRot", "952 tensors, adaln_proj + t_table", ORANGE)],
        [("蒸馏", "Distill"), ("Omni 6 步 Turbo", "adaln_t_table 替换 13B 投影", CYAN),
         ("PikaDMAD 8 步烘焙", "cleantie_PikaDMAD_audiosafe_8step", ORANGE)],
        [("调度", "Schedule"), ("ManualSigmas + lcm", "Use Base schedule = off", CYAN),
         ("BasicScheduler simple 8 + euler", "BasicGuider, CFG 1.0", ORANGE)],
        [("共同底盘", "Shared"), ("Qwen3VL-32B int8_convrot + 双 VAE", "768×448 / 124 帧 / seed 42", GREEN),
         ("同一套编码器与双 VAE", "无 LoRA、无额外加速节点", GREEN)],
    ], colw=[300, 620, 620], sz=25, sz_en=18, hdr=54, pad=14, hmin=104)
    E.draw_footer_note(d, "关键点：剪枝版与未剪枝版架构不同，调度表不能互换；其余链路逐字保持一致",
                       "Key point: pruned and unpruned weights have different architectures — schedules are not interchangeable.",
                       CYAN)


def _results_card(im, d):
    E.draw_table(d, ["指标 Metric", "Omni Turbo 剪枝", "HandTie 8 步蒸馏"], [
        [("单档耗时", "Runtime"), ("120.6 s（14.4 s/步）", "6 steps", CYAN),
         ("140.4–160.8 s（近/中/远）", "8 steps + dynamic block loading", ORANGE)],
        [("显存峰值", "VRAM"), ("28.17 GiB", "19.64 GiB 常驻 + 参考 token", CYAN),
         ("31.96 / 32 GiB", "21464 MB Staged, 逼近上限", ORANGE)],
        [("身份保真", "Identity"), ("红衣黑发亚洲女性迁移成功", "五官/发型/红领贴合参考", GREEN),
         ("三档无串脸无崩脸", "中近景五官更贴合参考脸", GREEN)],
        [("造型贴合", "Wardrobe"), ("红衣造型，与新娘参考有偏差", "Overall look drift", RED),
         ("白纱 + 红围巾 + 黑发髻", "更贴合参考图造型", GREEN)],
        [("远景小脸", "Small faces"), ("未做专门增强", "No small-face pass", MUTED),
         ("未做专门增强", "No latent upscaler / facefix", MUTED)],
    ], colw=[300, 620, 620], sz=25, sz_en=18, hdr=54, pad=14, hmin=104)
    E.draw_footer_note(d, "单变量只换底模与对应调度；两款都成功，但取舍不同",
                       "Only checkpoint and its matching schedule changed; both work, with different trade-offs.",
                       CYAN)


SHOTS = [
    # 00 HOOK
    spot(ch=("00", "Hook", "开场"), title="两种 H3 底模，同一条 Ref2VA 链路，谁更贴合参考脸？",
         title_en="Two H3 checkpoints, one Ref2VA pipeline: which one actually keeps the reference face?",
         accent=CYAN, min_dur=6,
         tiles=[
             dict(img=str(A / "ref_face.jpg"), lab="① 参考脸", lab_en="Reference <Picture 1>", col=CYAN,
                  cap="单人脸特写，白纱 + 红围巾 + 黑发髻", cap_en="Single portrait: veil, red scarf, black updo"),
             dict(img=str(A / "omni_face03_compare.png"), lab="② EverWorld Omni", lab_en="19.68 GiB pruned Turbo", col=ORANGE,
                  cap="红衣黑发女性，身份迁移成功", cap_en="Red outfit, identity transfer succeeded"),
             dict(img=str(A / "handtie_shots_big.png"), lab="③ HandTie", lab_en="21.5 GiB 8-step distilled", col=GREEN,
                  cap="白纱红围巾新娘，近中远三档稳定", cap_en="Veil + red scarf, stable across close/medium/wide"),
         ],
         sum_cn="今天做一次可复现的双模型比对：同图、同提示词、同分辨率",
         sum_en="A reproducible head-to-head: same references, same prompt, same resolution",
         stages=[
             dict(focus=None,
                  say="今天做一个双模型比对：EverWorld Omni 一零剪枝版，和我们已经用了一整天的 HandTie。",
                  say_en="Today is a head-to-head between EverWorld Omni 1.0 pruned and HandTie, our checkpoint from yesterday."),
             dict(focus=0,
                  say="输入完全一样：一张单人脸特写当图片一，一张婚礼大厅当图片二。",
                  say_en="Identical inputs: a single portrait as Picture 1, and a wedding hall as Picture 2."),
             dict(focus=1,
                  say="Omni 生成的是红衣黑发女性，身份迁移成立，但造型和参考有偏差。",
                  say_en="Omni produced a black-haired woman in red — identity transferred, but the wardrobe drifted."),
             dict(focus=2,
                  say="HandTie 出的则是白纱加红围巾的新娘，还顺手跑了近、中、远三档景别。",
                  say_en="HandTie produced the bride in a veil and red scarf, and we also ran close, medium and wide shots."),
             dict(focus=None,
                  say="差别到底来自架构、调度，还是参数？我们把底盘钉死后逐项拆开看。",
                  say_en="Is the difference from architecture, scheduling, or parameters? We pinned everything else down and took it apart."),
         ]),

    # 01 SPECS
    dict(kind="card", ch=("01", "Specs", "选手"), title="两位选手：一个剪枝 6 步，一个未剪枝 8 步",
         title_en="Two contenders: a 6-step pruned model and an 8-step unpruned distill", accent=CYAN, min_dur=6,
         build=_specs_card,
         note="先读模型元数据与官方 ComfyUI 指南，再决定调度；不能把剪枝版 sigma 表直接套到未剪枝权重上",
         note_en="Read checkpoint metadata and the official ComfyUI guide first; pruned sigma tables do not transfer to unpruned weights.",
         narr="先看两位选手。Omni 一零官方剪枝版只有十九点六八 G，把十三 B 参数的 AdaLN 投影换成 FP32 的曲线表，配六步 lcm 手动 sigma，要求关闭 Use Base schedule。HandTie 是二十一点五 G 未剪枝 INT8，元数据写明是 PikaDMAD 八步蒸馏烘焙，同时保留 adaln_proj 和曲线表，所以必须回到官方 ComfyUI 基线：simple 调度、八步 euler、CFG 一点零。两者共用同一套 Qwen3VL 三十二 B 编码器和双 VAE，都不挂任何加速 LoRA。",
         narr_en="Meet the two checkpoints. Official Omni 1.0 pruned is 19.68 GB, replacing the 13B AdaLN projection with an FP32 curve table and running 6-step lcm with Use Base schedule off. HandTie is a 21.5 GB unpruned INT8 checkpoint baked from an 8-step PikaDMAD distillation, keeping both adaln_proj and the curve table — so it must use the official ComfyUI baseline: simple 8-step euler, CFG 1.0. Both share the same Qwen3VL-32B encoder and dual VAEs, with no acceleration LoRA."),

    # 02 SINGLE VARIABLE
    dict(kind="card", ch=("02", "Protocol", "底盘"), title="单变量协议：只换底模与对应调度，其余逐字不动",
         title_en="Single-variable protocol: only the checkpoint and its matching schedule change", accent=GREEN, min_dur=6,
         build=lambda im, d: E.draw_bullets(d, [
             ("参考", "<Picture 1> 单人脸特写；<Picture 2> 婚礼大厅锚图",
              "Picture 1: single face portrait; Picture 2: hall anchor", CYAN),
             ("档位", "ref_image_size=max（官方身份保真档，参考 token 贯穿每步）",
              "ref_image_size=max for identity fidelity, tokens ride every step", GREEN),
             ("固定", "768×448 / 124 帧 / 24 fps / seed 42 / 六段式提示词 / 无 LoRA",
              "768×448, 124 frames, 24 fps, seed 42, six-section prompt, no LoRA", ORANGE),
             ("景别", "HandTie 三档只改首句景别 token，身份与场景锚句逐字固定",
              "HandTie's three shots change only the framing token; identity and scene anchors stay verbatim", VIOLET),
         ], y=224, sz=33, sz_en=21, gap=68),
         note="切底模前先 POST /free 卸掉常驻模型，避免 28 GiB 常驻叠加 21.5 GiB 新权重直接 OOM",
         note_en="Call POST /free before switching checkpoints, or 28 GB resident plus 21.5 GB new weights will OOM.",
         narr="为了保证可比，我们把底盘钉死：图片一必须是单人脸特写，不能拿多图拼贴；图片二是大厅锚图；ref_image_size 选官方身份保真档 max；七百六十八乘四百四十八、一百二十四帧、种子四十二、六段式提示词、无 LoRA。HandTie 的近中远三档，只改详细描写第一句的景别标记，身份和场景锚句一个字都不动。切底模之前还要先调 ComfyUI 的 free 接口卸掉常驻模型，否则二十八 G 叠加二十一点五 G 会直接爆显存。",
         narr_en="To keep it comparable, we pinned the baseline. Picture 1 must be a single portrait, never a collage; Picture 2 is the hall anchor; ref_image_size uses the official identity-fidelity setting 'max'. 768 by 448, 124 frames, seed 42, six-section prompt, no LoRA. For HandTie's three shots, only the framing token in the first sentence changes; identity and scene anchors stay verbatim. Before switching checkpoints, call ComfyUI's /free endpoint to unload the resident model, or 28 GB plus 21.5 GB will OOM."),

    # 03 AUTOGROW TRAP
    dict(kind="card", ch=("03", "Gotcha", "坑"), title="三轮才定位的坑：Autogrow 动态输入必须写展平键",
         title_en="Three rounds to find it: Autogrow dynamic inputs need flattened keys", accent=RED, min_dur=6,
         build=lambda im, d: E.draw_bullets(d, [
             ("错误写法", "ref_images: {ref_image_0: ..., ref_image_1: ...}（嵌套 dict）",
              "Nested ref_images dict — silently ignored by dynamic_paths", RED),
             ("正确写法", "ref_images.ref_image_0 / ref_images.ref_image_1（展平键）",
              "Flattened keys: ref_images.ref_image_0 and ref_images.ref_image_1", GREEN),
             ("症状", "不报错、不出图异常；换参考图却逐帧一致，10.5 s/步",
              "No error, yet changing references gives identical frames at 10.5 s/step", ORANGE),
             ("判据", "参考真正生效时每步从 10.5 s 升到 14.4 s，身份才出现",
              "When references actually load, step time rises to 14.4 s and identity appears", CYAN),
         ], y=224, sz=32, sz_en=21, gap=68),
         note="这条规则对不同底模通用：ComfyUI 0.49 的 Autogrow 展平规范，与用哪个权重无关",
         note_en="This rule is checkpoint-independent: ComfyUI 0.49 Autogrow requires flattened keys for every H3 reference node.",
         narr="中间踩了一个很隐秘的坑，值得单独讲。ComfyUI 零点四九的 Autogrow 动态输入，在 API 里必须写展平键，ref_images 点 ref_image_0，而不是嵌套一个字典。我前两轮传了嵌套结构，服务端不报错，参考图却被静默判空，换了两张完全不同的图，输出几乎逐帧一样。快速判据特别实用：参考图没吃进去时每步十点五秒，真正生效后升到十四点四秒，身份才跟着出现。这个规范与底模无关，两种模型都要遵守。",
         narr_en="Here is a subtle trap worth its own slide. ComfyUI 0.49 Autogrow dynamic inputs require flattened API keys like ref_images.ref_image_0, not a nested dictionary. My first two runs used the nested form: no error was raised, the references were silently dropped, and two completely different portraits produced nearly identical frames. A quick diagnostic: 10.5 seconds per step means references were ignored; 14.4 seconds per step means they loaded and identity appears. This rule is checkpoint-independent."),

    # 04 OMNI LIVE
    dict(kind="video", ch=("04", "Omni", "实测"), title="EverWorld Omni：官方剪枝 Turbo 6 步实拍",
         title_en="EverWorld Omni: official pruned Turbo in 6 steps", accent=ORANGE, min_dur=6,
         media=str(A / "omni_face03.mp4"),
         note="120.6 s / 28.17 GiB · 身份迁移成功，但生成红衣造型，与白纱红围巾参考有偏差",
         note_en="120.6 s / 28.17 GiB: identity transferred, but the red outfit drifted from the veil-and-scarf reference",
         narr="先看 Omni 的成片。按官方工作流六步跑完，一百二十点六秒、峰值二十八点一七 G，二十四帧每秒、原生立体声。红衣黑发的亚洲女性走进大厅，五官、发型、红领都和图片一对得上，场景来自图片二，这是一次真正成立的零样本身份参考。但它把白纱红围巾的新娘造型解读成了红衣，说明剪枝 Turbo 在单参考造型保持上还有偏差。",
         narr_en="Here is Omni's output. Six official steps, 120.6 seconds, 28.17 GB peak, 24 fps with native stereo. A black-haired Asian woman in red walks into the hall; her face, hairstyle and red collar match Picture 1, while the setting comes from Picture 2. Zero-shot identity reference genuinely worked. But it reinterpreted the veil-and-red-scarf bride as a red outfit, so the pruned Turbo still drifts on wardrobe with a single reference."),

    # 05 HANDTIE SHOTS
    spot(ch=("05", "HandTie", "三档"), title="HandTie：近景 / 中景 / 远景，只改景别 token",
         title_en="HandTie: close, medium and wide — only the framing token changes",
         accent=GREEN, min_dur=6,
         tiles=[
             dict(img=str(A / "ref_face.jpg"), lab="参考脸", lab_en="Reference", col=CYAN,
                  cap="白纱 + 红围巾 + 黑发髻", cap_en="Veil, red scarf, black updo"),
             dict(img=str(A / "handtie_close_f60.png"), lab="近景 160.8 s", lab_en="Close-up", col=GREEN,
                  cap="正面五官高度贴合参考", cap_en="Facial features closely match"),
             dict(img=str(A / "handtie_medium_f60.png"), lab="中景 155.8 s", lab_en="Medium", col=ORANGE,
                  cap="腰上半身清晰，大厅人物入画", cap_en="Waist-up, hall and other guests appear"),
             dict(img=str(A / "handtie_wide_f0.png"), lab="远景 140.4 s", lab_en="Wide", col=VIOLET,
                  cap="全景人物很小，锚定稳定", cap_en="Small subject, anchors hold"),
         ],
         sum_cn="三档全程无串脸、无换人、无崩脸，白纱与红围巾锚定稳定",
         sum_en="No swaps, no identity breaks, no collapse; veil and red scarf stay locked",
         stages=[
             dict(focus=None,
                  say="再看 HandTie。八步 euler 加上动态块加载，三档全部成功，近景一百六十点八秒、中景一百五十五点八秒、远景一百四十点四秒。",
                  say_en="Now HandTie. With 8-step euler and dynamic block loading, all three shots succeeded: 160.8 s close, 155.8 s medium, 140.4 s wide."),
             dict(focus=1,
                  say="近景第六十帧，眼型、鼻梁、唇形、发髻和珠花都与参考对得上。",
                  say_en="At frame 60 of the close-up, eye shape, nose, lips, updo and hair ornaments all match the reference."),
             dict(focus=2,
                  say="中景半身，脸仍然清晰，大厅里的其他人物也自然出现，说明场景锚来自图片二。",
                  say_en="In the medium shot the face stays clear and other guests appear naturally, confirming the hall anchor from Picture 2."),
             dict(focus=3,
                  say="远景里人物占比很小，五官无法细判，但白纱、红围巾、黑发髻的锚定没有丢。",
                  say_en="In the wide shot the subject is small and fine features cannot be judged, but the veil, red scarf and updo anchors hold."),
             dict(focus=None,
                  say="三档全程没有串脸、换人或者崩脸，景别单变量确实生效。",
                  say_en="Across all three there were no swaps, identity breaks or collapse — the framing token worked as a single variable."),
         ]),

    # 06 HEAD TO HEAD
    dict(kind="image", ch=("06", "1:1", "同帧"), title="同帧 1:1：参考脸 vs Omni vs HandTie 近/中景",
         title_en="1:1 frame comparison: reference vs Omni vs HandTie close and medium", accent=CYAN, min_dur=6,
         media=str(A / "head2head_1to1.png"),
         note="HandTie 在造型与五官贴合上更胜；Omni 胜在 6 步更快、显存更低、官方多参考能力更完整",
         note_en="HandTie wins on wardrobe and facial fidelity; Omni wins on 6-step speed, lower VRAM and official multi-reference features",
         narr="把四张图并排放大：参考脸、Omni 的第六十帧、HandTie 近景第六十帧、HandTie 中景第六十帧。HandTie 的白纱红围巾与参考高度一致，中近景五官也更实；Omni 的五官迁移成立，但服装被解读成红衣。反过来说，Omni 只用了六步，快了约三十到四十秒，显存也低了近三 G，而且它是官方单文件支持 Compose2VA 首尾帧加多参考的方案，生态更完整。",
         narr_en="Four frames side by side: the reference, Omni at frame 60, HandTie close at frame 60, and HandTie medium at frame 60. HandTie matches the veil and red scarf closely and looks sharper on mid and close faces. Omni's facial transfer is valid, but the outfit drifted to red. Conversely, Omni uses only 6 steps, is 30 to 40 seconds faster, uses nearly 3 GB less VRAM, and officially supports Compose2VA with first/last frames and multi-reference."),

    # 07 RESULTS TABLE
    dict(kind="card", ch=("07", "Data", "数据"), title="硬数据对照：速度、显存、保真、边界",
         title_en="Hard numbers: speed, VRAM, fidelity and limits", accent=ORANGE, min_dur=6,
         build=_results_card,
         note="两款都能用；差别集中在造型贴合、速度与显存余量，而不是「能不能做身份参考」",
         note_en="Both work. The difference is wardrobe fidelity, speed and VRAM headroom — not whether identity reference works at all.",
         narr="把硬数据摆在一起。Omni 一百二十点六秒、二十八点一七 G；HandTie 三档一百四十到一百六十一秒，峰值三十一点九六 G，已经贴着三十二 G 上限。身份保真两边都过，HandTie 在造型和中近景五官上略胜。但必须诚实说明：远景小脸这一项，两边这次都是零处理，不能把「不崩」说成「小脸变清晰」。",
         narr_en="Here are the hard numbers. Omni: 120.6 seconds and 28.17 GB. HandTie: 140 to 161 seconds across the three shots, peaking at 31.96 GB — right against the 32 GB ceiling. Both pass identity fidelity, with HandTie slightly ahead on wardrobe and mid/close facial detail. But be honest: neither model received any small-face treatment in the wide shot. 'Did not break' is not the same as 'small faces became sharp'."),

    # 08 SMALL FACE BOUNDARY
    dict(kind="card", ch=("08", "Limits", "边界"), title="远景小脸：这次没做增强，正确解法在机位与潜空间放大",
         title_en="Small faces: no enhancement this time — the real fix is framing and latent upscaling", accent=RED, min_dur=6,
         build=lambda im, d: E.draw_bullets(d, [
             ("本次", "768×448 直出，无 latent upscaler、无 facefix、无 RefMod、无 2K/4K",
              "Direct 768×448 output: no latent upscaler, no facefix, no RefMod, no 2K/4K", RED),
             ("像素上限", "远景脸只有几十像素，模型不可能凭空恢复大脸级五官",
              "A few dozen pixels cannot recover large-face detail — information is simply absent", ORANGE),
             ("已验方案", "Tela 0.6.1 原生 :6+2:size=1920x1088，ROI 拉普拉斯 119.04 → 252.04",
              "Tela 0.6.1 native :6+2:size=1920x1088 raised ROI Laplacian 119.04 → 252.04", GREEN),
             ("上限结论", "2K 最优，4K 能出但不更锐；且需先停服腾显存",
              "2K wins; 4K renders but is softer, and requires freeing VRAM first", CYAN),
         ], y=224, sz=32, sz_en=21, gap=68),
         note="HandTie 本次峰值已达 31.96 / 32 GiB，直接叠放大必 OOM；补做需先停常驻 ComfyUI 腾显存",
         note_en="HandTie peaked at 31.96 / 32 GB, so adding an upscaler would OOM; a follow-up needs a ComfyUI restart to free VRAM.",
         narr="关于远景小脸，必须把边界说清楚。这次三档都是七百六十八乘四百四十八直出，没有接 latent 放大、没有 facefix、没有 RefMod、也没出二 K 或四 K。远景脸本身只有几十个像素，模型没法凭空造出大脸级五官。我们昨天已经验证过的有效解法，是 Tela 零点六一的原生 latent 两阶段放大，六加二步到一千九百二十乘一千零八十八，末段小脸 ROI 拉普拉斯从一百一十九点零四升到二百五十二点零四，二 K 优于四 K。但这台卡的 HandTie 峰值已经三十一点九六 G，补做前必须先停服腾显存。",
         narr_en="Let's be precise about small faces. All three shots were direct 768 by 448 outputs: no latent upscaler, no facefix, no RefMod, no 2K or 4K. A distant face has only a few dozen pixels, so no model can invent large-face detail. The validated fix from yesterday is Tela 0.6.1's native two-stage latent upscaler, 6+2 steps to 1920 by 1088, which raised the small-face ROI Laplacian from 119.04 to 252.04 — with 2K beating 4K. But HandTie already peaked at 31.96 GB here, so a follow-up requires stopping ComfyUI to free VRAM first."),

    # 09 DECISION
    dict(kind="card", ch=("09", "Choose", "选型"), title="怎么选：按任务挑底座，而不是问「谁更强」",
         title_en="How to choose: pick by task, not by 'which model is stronger'", accent=VIOLET, min_dur=6,
         build=lambda im, d: E.draw_bullets(d, [
             ("选 Omni", "要官方 Compose2VA 首尾帧 + 多参考、6 步快速迭代、显存留余量",
              "Official Compose2VA first/last frames + multi-reference, fast 6-step iteration, VRAM headroom", CYAN),
             ("选 HandTie", "单参考人物造型贴合优先、中近景五官保真、已有 Tela 生态",
              "Single-reference wardrobe fidelity, sharper mid/close faces, existing Tela workflow", GREEN),
             ("共同前提", "输入先看图：单人脸特写，别拿多图拼贴当 <Picture 1>",
              "Inspect inputs first: use a single portrait, never a collage as Picture 1", ORANGE),
             ("共同前提", "参数先查官方推荐；展平 Autogrow 键；验收用同帧 1:1 目视",
              "Check official recommended values first; flatten Autogrow keys; verify with 1:1 visual review", RED),
         ], y=224, sz=32, sz_en=21, gap=68),
         note="没有绝对赢家：这是「官方零样本多参考能力」与「单参考造型贴合」之间的取舍",
         note_en="No absolute winner: it is a trade-off between official zero-shot multi-reference power and single-reference wardrobe fidelity.",
         narr="所以怎么选？如果你要官方的 Compose2VA 首尾帧加多参考、要六步快速迭代、或者显存需要留余量，选 Omni 剪枝版。如果你更看重单参考下人物造型和中近景五官贴合，而且已经在 Tela 生态里，选 HandTie。两条共同前提不能忘：上手前先看实际素材，别把拼贴图当单人脸参考；参数先查官方推荐值再上机，Autogrow 键要展平，验收一律同帧一比一目视。",
         narr_en="So which one? Pick Omni pruned if you need official Compose2VA first/last frames and multi-reference, fast 6-step iteration, or VRAM headroom. Pick HandTie if single-reference wardrobe fidelity and mid/close facial detail matter most, or if you already live in the Tela ecosystem. Two shared rules: inspect your actual inputs first and never feed a collage as Picture 1; look up official recommended values before running, flatten Autogrow keys, and always verify with 1:1 visual comparison."),

    # 10 OUTRO
    dict(kind="card", ch=("10", "Outro", "收尾"), title="全部配方、证据与踩坑记录已开源",
         title_en="Full recipes, evidence and gotchas are open source", accent=CYAN, min_dur=6,
         build=lambda im, d: E.draw_bullets(d, [
             ("实测笔记", "vbmars/h3 · notes/2026-12-29-EverWorldOmni-Ref2VA人脸参考与ComfyUI-Autogrow坑.md",
              "Omni Ref2VA, official parameters and the Autogrow flattened-key pitfall", CYAN),
             ("实测笔记", "vbmars/h3 · notes/2026-12-29-HandTie底模Ref2VA远景中景近景对照.md",
              "HandTie 8-step schedule, /free VRAM handoff and close/medium/wide comparison", GREEN),
             ("硬纪律", "一次发一段命令 · 先翻官网使用说明再落值 · 视频常驻云智慧角标",
              "One batched command per target · official docs before parameters · Yunzhihui watermark", ORANGE),
         ], y=224, sz=30, sz_en=20, gap=72),
         note="下一站：Compose2VA 首尾帧 + 多参考横评，或回 Tela 0.6.1 补远景小脸 latent 放大",
         note_en="Next: Compose2VA first/last-frame multi-reference, or Tela 0.6.1 latent upscaling for tiny distant faces.",
         narr="两组实测的完整配方、工作流参数、展平键写法和判分图，都已经整理进 GitHub 的 vbmars/h3 仓库。下一段可以测 Compose2VA 的首尾帧加多参考，或者切到 Tela 零点六一，把今天没做的远景小脸潜空间放大补上。感谢观看，我们下期见。",
         narr_en="Full recipes, workflow parameters, flattened-key syntax and 1:1 evidence from both runs are in vbmars/h3 on GitHub. Next up: Compose2VA first/last-frame multi-reference, or switching to Tela 0.6.1 to add the latent upscaling pass we skipped today. Thanks for watching — see you in the next one."),
]
