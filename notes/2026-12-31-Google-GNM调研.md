# 2026-12-31 Google GNM 调研（官方一手资料核对）

## 问题
用户要求「研究 google gnm」。中文二手报道口径不一（把 GNM 说成「会说话的数字人 App」「一张照片出全身角色」等），且按【HARD 纪律】任何参数与用法须先查官方推荐值再落值，因此全程以官网 / GitHub 官方 README / arXiv / Hugging Face 模型卡为准核对。

## 结论（面向没参与过的人）

**GNM = Generative aNthropometric Model and Ecosystem**，读音 /ˈdʒiː.noʊm/，Google 开源的 3D 参数化人体模型 + 单目感知重建栈，Apache 2.0 可商用、本地运行无遥测、仅用获同意与合成数据训练。它不是视频生成模型，而是数字人生产链中「可编辑 3D 几何 + 表情驱动」这一环。仓库 `google/GNM`（2026-03-23 建），2026-12-30 API：11,518 stars / 1,061 forks / 88 open issues。

### 三个组件与官方数字
1. **GNM Head（正式）**：单拓扑 17,821 顶点，含颅面/颈皮肤、眼球、上下牙列牙龈、舌头；身份 253（170 head + 80 teeth + 3 eyeball）、表情 383（100 左眼 + 100 右眼镜像 + 150 下半脸 + 32 舌 + 1 瞳孔），官方典型范围 **−3~+3 σ**；4 关节 LBS（neck/head/left_eye/right_eye）；UV 官方**推荐 UDIM 1001–1007**（旧 `quad_uvs` 重叠，禁止单张贴图直接套）；NumPy/JAX/PyTorch/TF 四后端；`IdentitySampler` / `ExpressionSampler` 语义采样。技术报告 arXiv:2607.23687（v1 2026-07-26，v3 2026-09-11）。
2. **GNM Body（2026-12-21 预览）**：37,105 顶点 / 930 DoFs = 352 身份（61 骨骼轴向尺度 + 100 body + 100 face + 80 teeth + 8 hand + 3 eyes）+ 383 表情（与 Head 完全共享）+ 195 姿态（64 控制关节 + 3 平移）；88 关节 swing-twist LBS。**身份与 Head 不互通**（Head 253 vs Body 352，face_* 为解耦残差）；**无训练姿态修正层**，极端弯曲仍可能体积损失/自交；仅无纹理几何，无毛发/服装/反照率。
3. **GNM Head Prediction（2026-12-17 发布，感知栈首件）**：四阶段 GLR（729 密集面部+口腔内点 + 不确定度）→ GMR（ViT-L 252×252 前馈出 253/383/4×3/3）→ JAX Fitter（密集点重投影 + 先验 + 解剖约束 + 碰撞惩罚 + 时间平滑 + 视频共享身份，支持 PnP 暖启动与内参估计）→ OpenXR Mapper（68 个 `XR_ANDROID_face_tracking` blendshape + 头姿/视线）。

### 官方推荐配方（不要自造值）
- GLR：`vit_large`（448×448，TFLite ~1.6 GB）用于多数场景；`edge_xxs`（~33 MB）用于低算力。GMR `vit_large`（252×252，~1.87–1.9 GB）**官方建议只作 Fitter 初始化，不作最终结果**。OpenXR Mapper ~2.7 MB。
- 人脸检测：多数 portrait 用 `IterativeDetector`；小脸/不清晰用 `SlidingWindowDetector`（慢）；有外部检测器可直接传 ROI。GMR 必须紧裁人脸 ROI；有内参才用 `inference_with_camera_to_image` 签名。
- Fitter 场景预设：`SINGLE_PERSON_IMAGE` / `SINGLE_PERSON_IMAGES` / `INDEPENDENT_IMAGES` / `SINGLE_PERSON_VIDEO`。
- 安装：Python 3.12+（测 3.12/3.13），`pip install -e ".[all]"` 或 `".[predict,mitsuba]"`；**Windows 硬坑**：PyPI drjit/mitsuba wheel 不含 `LLVM-C.dll`，须 `mamba install -n gnm -c conda-forge libllvm-c19`（不是 libllvm19），必要时设 `DRJIT_LIBLLVM_PATH`；视频需 ffmpeg on PATH。权重首次自动下载至 `~/.cache/gnm/{models,prediction}/`。
- 官方三命令 quickstart：`run_landmarks_on_image.py` / `run_gmr_on_image.py` / `fit_gnm_to_video.py`。
- 精度（GMR v4 模型卡）：7,282 序列 / 149 人 / 52,283 帧多视角影棚，帧级 **6.00 mm root-aligned 3D MPVE**、3.06 mm 中性姿态 MPVE；2D MPPE 性别 6.72 vs 6.81 px，肤色 MST 1–10 中位 6.07–7.24 px。MIA 低记忆风险。
- 明确禁用：未裁人群检测、生物识别/监控、医疗诊断；雕塑/卡通等域外输入官方仅称「合理泛化」，无保证。

### 局限
训练人群地理集中（主要北美/欧洲成人），二元性别 + 4 个宽泛族裔分组，代表性不足；只出无纹理几何；单张正脸的后脑轮廓靠推断；Body 为无姿态修正预览版；Prediction 技术报告尚「coming soon」，缺与 ARKit/SAM 3D Body/MediaPipe/MakeHuman 的独立基准。

## 与本仓库 H3 工作流的关系
互补而非替代：GNM 不生成视频，也不解决远景小脸、latent 续接、拖影、串位等 H3 问题，不要替换现有三定法/四道闸 SOP。可切入：① 单图/视频 → 3D 头 + 68 OpenXR 表情驱动虚拟角色；② 作为生成式视觉模型的 3D 条件信号（技术报告摘要明确提及 tight spatial control）；③ 全身姿态/体型原型（需另配毛发服装材质灯光）。若要实测小样，先按官方 quickstart 的 `edge_xxs` + GMR `vit_large` + `video_preset()` 复现，参数照官方推荐落值。

## 效果 / 交付
交付完整中文报告 `C:/Users/Administrator/WorkBuddy/2026-12-31-06-59-11/Google-GNM研究报告.md`；未安装任何包、未下载权重、未动 GPU 或渲染环境。下一步：若用户要做 GNM 本地实测，先建 Python 3.12 虚拟环境并按官方 quickstart 跑合成样例，再评估与自有角色资产的表情通道对应。

## 补充（2026-12-31 07:12）：「视频表演复刻到 AI 角色」的准确边界
用户问「给一段人物表演视频能否复刻到 AI 角色 / 自己拍一段能否让 AI 角色跟着表情表演」。按官方 prediction README 的 OpenXR 段核对：

- **成立的部分**：单目视频 → `fit_gnm_to_video.py`（GLR + GMR + JAX Fitter，`SINGLE_PERSON_VIDEO` / `video_preset()` 共享身份 + 时间平滑）→ 383 维表情 PCA → `OpenXRConversion.pca_to_openxr()` 输出 68 个 `XR_ANDROID_face_tracking` blendshape（`[0,1]`，如 `dimpler_l`、`lip_corner_puller_l`、`eyes_closed_l`）+ 拟合头姿/视线 → 逐帧后处理（`SelectiveSmoothingPostprocessor` / `TonguePostprocessor` / `EyeWinkPostprocessor`）→ 绑定到 OpenXR 兼容 rig（`GNMVariant.OPENXR_HEAD`、Android XR、Unity、Unreal、Blender）的对应 blendshape 通道。~2.7MB TFLite，本地可商用。
- **不成立/需澄清的部分**：① 迁移的是**表情 + 头姿 + 视线**，不是长相/身份，角色外形由目标资产决定；② 目标角色必须已有对应 68 通道或做映射，否则驱动不了；③ **只覆盖头面部**，无身体姿态/手势/肢体表演——GNM Body 目前仅是参数化模型预览、无配套单目视频预测器；④ 不是端到端 video-to-video 换脸或成片生成，需另在引擎里渲染；⑤ 唇形来自画面像素，不是音频驱动口型同步，也不含语音克隆；⑥ GMR 单帧单脸，人群需外接检测器逐人给 ROI，弱光/遮挡/快速转头表现待实测；⑦ 生物识别/监控、医疗诊断明确禁用。
- 与 H3 关系：属「表演捕捉/参数驱动」层，不是 H3 修脸/定影/定势的替代；若要用于 H3 生成，需先用引擎把 OpenXR 权重渲染成角色参考视频再接入。

## 补充（2026-12-31 07:20）：找到官方测试视频与验收对照
用户要求「去找一个适合的视频来测」。查官网 `google.github.io/GNM/prediction/index.html` 发现官方直接公开管线输入视频，为最贴合输入规范且有官方逐帧对照的黄金素材：
- 首选 `gnm_official_expr_07_input.mp4`（官网 `assets/pipeline/expr_07_input.mp4`，10.000s/1280x720/24fps/H.264/3.69MB）：单人东亚女性正脸近景、均匀光、无遮挡，表情平静→张嘴→瞪眼嘟嘴→大张嘴→吐舌皱眉，覆盖眼部/下半脸/舌/瞳孔通道；官方同帧对照 `expr_07_landmarks_vit_large.mp4` 与 `expr_07_full_mesh_overlay.mp4` 已下载并目视确认网格叠加与原片对齐。
- 补充 `gnm_official_pose_01_yaw90_pitch60_input.mp4`（10s，大角度转头姿态稳定性压测，表情少）。
- 独立泛化备选 Coverr `coverr-a-woman-smiling-5560`（7.92s/1280x720/25fps/2.52MB，免署名可商用，无官方对照）。
- 本机环境实测：Python 3.13.14 + ffmpeg/ffprobe/git 具备；jax/torch/tensorflow/trimesh/mediapy/mitsuba/drjit/gnm 均未安装，故尚未实跑 GNM。交付 `C:/Users/Administrator/WorkBuddy/2026-12-31-06-59-11/gnm_test/测试素材与验收说明.md`（含官方命令、参数出处与验收判据）。下一步：建虚拟环境装 `.[predict-all]` + `libllvm-c19`，用 `--max_frames=48` 烟测。

## 补充（2026-12-31 08:20）：G 盘环境安装与本机实测结论（CPU 指令集硬阻塞）
用户要求「装到 G 盘并跑一轮实测」。环境已装到 `G:/gnm_work/`（uv Python 3.12.13 + venv + GNM 克隆；官方 `pip install -e ".[predict-all]"`），权重 3.5GB 已全部下载到 `G:/gnm_work/cache/`（GLR vit_large 1.6GB / GMR vit_large 1.87GB / gnm_head.npz），全部通过 hf-mirror 镜像（本机代理访问 huggingface.co 报 502，仅把本地克隆里的下载域名替换为 hf-mirror.com，SHA256 校验仍生效）。官方 Windows 前置 `LLVM-C.dll` 从 conda-forge `libllvm-c19` 提取，另补 `zstd.dll`、`zlib.dll`（来自 venv 内 h5py）后 `ctypes.WinDLL` 加载成功。

**本机实测未跑通，根因是 CPU 指令集**：`Intel Xeon E5-2670 v2 @ 2.50GHz`（Ivy Bridge，2013）仅支持 AVX，**无 AVX2 / FMA**。三处硬阻塞：
1. `jaxlib 0.12.2` 要求 AVX2 → 降到 `jax/jaxlib 0.5.3`（最后一个兼容版本）后 `import jax` 与 GNM 拟合模块全部 OK。
2. `drjit 1.6/mitsuba 3.10` 与旧版 `1.0.5/3.6.4` 均报 `jit_llvm_init(): your CPU does not support the fma instruction set, shutting down the LLVM backend` → 官方 `fit_gnm_to_video.py` 第 4 步 Mitsuba 渲染不可用；改写 `G:/gnm_work/run_fit_no_render.py` 保留官方第 1–3 步（video_preset + vit_large + 全部官方 processor）仅去掉渲染。
3. `ai_edge_litert 2.5.0` 在 GPU 加速探测与 `tensor_buffer.write` 推理阶段反复 `Windows fatal exception: code 0xc000001d`（非法指令），卡在 48 帧跟踪阶段 → 已终止后台任务。**结论：这台机器跑不通 GNM 官方推理栈，需换 AVX2+FMA 的机器（如 GPU 服务器），把 `G:/gnm_work/cache` 权重拷过去即可复用。**
另记：OpenXR Mapper 依赖 `tensorflow`，`tensorflow 2.22.1 + keras 3.16 + numpy 2.6` 在本机报 `_tf_api_names` 导入错，卸载 TF 后 OpenXR 模块又缺 TF；属待解决项，不影响主线拟合。

## 更正（2026-12-31 08:55）：G 盘环境已整体清理，权重不跨机拷贝
用户明确要求删除本机 `G:/gnm_work/` 全部安装内容（"从本机往 GPU 拷还不如让 GPU 服务器直接下"）。已删除 venv、uv-python、uv-cache、GNM 源码克隆、3.5GB 权重 cache 与 LLVM 依赖，G 盘无任何 GNM 残留；工作区 `gnm_test/` 官方测试视频与 `Google-GNM研究报告.md` 保留。
**因此上一条中"把 `G:/gnm_work/cache` 拷过去即可复用"作废**：后续在 GPU 服务器（或 AMD 机器）部署时，直接在该机按官方 quickstart 安装并下载权重即可；如本机代理 502，使用 `hf-mirror.com` 镜像并保留官方 SHA256 校验。选型结论不变：目标机 CPU 必须支持 AVX2 + FMA（Zen 1 / Haswell 之后），否则 LiteRT 会 `0xc000001d` 非法指令、Dr.Jit/Mitsuba 无法启动 LLVM 后端。AMD Zen 系 CPU 满足该指令集条件；AMD GPU 在 ROCm 下 JAX/LiteRT 无官方加速，预计走 CPU 多核，需上机确认。
