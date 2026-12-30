# 格斗 v11 复现包（fight-v11）— RESTORE

> 目的：把「能跑 10.125s 竖屏 H3 格斗视频（v11）」的全套输入包、构建脚本、已部署插件与本机/服务器需要的外部依赖写清楚，
> 让**新会话 / 新机器**按本文就能还原，而不是只知道方法。
> 来源：2026-12-23～26 在本机 `research/` 与 GPU 服务器的实跑产物；2026-12-28 16:20 从服务器现部署目录回收核对。

## 1. 包里有什么（本目录）

| 文件 | 说明 |
|---|---|
| `prompt_v11.txt` | v11 十秒五拍提示词（低踢被挡 / 高侧踢胸 / 双掌推反击 / 低扫脚跟后倒 / 余波收势），英文，约 9.6KB |
| `build_v11.py` | 构建脚本：读提示词 → 跑 4 道 gate → 改 base 工作流（节点 1006 的 57 控件、时长、断首帧；1008 输出前缀；1009 NOTE）→ 写 API JSON 与 `deploy_source_v11_bundle.sh` |
| `wf_to_api.py` | 画布工作流 → API JSON 转换器（build 的依赖，也单独附上） |
| `2026/20261223_h3_tela_G_director_10s_source_v6.json` | **base 工作流**（G director 派生 v6，57 控件的画布 JSON） |
| `2026/20261223_h3_tela_G_director_10s_source_v11.json` | v11 派生后的最终画布 JSON（输出存档，39KB） |
| `deploy_source_v11_bundle.sh` | 现成的部署+提交包（把工作流/提示词/wf_to_api.py 以 base64 落到服务器并 POST 8188，71KB） |
| `plugin_comfyui-h3-Tela/` | **服务器实跑的定制插件副本**（2026-12-28 从 `custom_nodes/comfyui-h3-Tela` 回收，含 57 项补丁与 `.bak_*` 历史备份；md5：backend `55566f19` / nodes `7c3d36fd` / runtime `480e6cd9` / abi `16e447b0`） |

> 注意：本机 `research/comfyui-h3-Tela/` 是旧草稿（backend 59224 字节，等于服务器 `backend.py.bak_20261223_g`），**以本包内副本为准**。

## 2. 不在包里、必须在服务器上就位的东西

### 2.1 运行时与插件（已在服务器，新机器需重建）

- ComfyUI 0.49（端口 8188），启动参数实见：`python3 main.py --listen 0.0.0.0 --disable-pinned-memory`
- Tela 0.5.22：`/opt/tela0522/bin/tela`（`sfumato tela 0.5.22 (abi v5)`）；0.6.1 平行环境 `/opt/tela061`（格斗尚未切过去）
- `TELA_EXECUTABLE=/opt/tela0522/bin/tela` 必须注入到 ComfyUI 进程环境；**重启后曾丢失**，丢失时插件会往 `custom_nodes/comfyui-h3-Tela/.runtime` 自动下载 0.5.26，行为会不一致（SOP 里的老坑）
- 插件目录：把本包 `plugin_comfyui-h3-Tela/` 整体复制为 `custom_nodes/comfyui-h3-Tela/`（**不要 `git pull`**，会覆盖 57 项补丁），删掉任何 `.runtime/` 再带 env 重启

### 2.2 权重清单（服务器 `/root/ComfyUI/models/` 下；大文件不入仓库）

| 类别 | 文件 | 备注 |
|---|---|---|
| 扩散底座 | `diffusion_models/handtie_v2Sing_hybrid_anatomy_turbo_int8_minmaxxed.safetensors`（22.5GB） | 必须软链 `minimax_h3_handtie_v2Sing_hybrid_anatomy_turbo_int8_minmaxxed.safetensors → 它`（`nodes.py:466` 只认文件名含 `h3`/`minimax` 的权重） |
| 文本编码 | `text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors` | 实为指向 `minimax-h3/` 的软链 |
| 视频 VAE | `vae/minimax_h3_video_vae_fp16.safetensors`、`vae/minimax_h3_video_vae_int8_convrot.safetensors` | 软链到 `minimax-h3/` |
| 音频 VAE | `vae/minimax_h3_audio_vae_fp32.safetensors` | 软链到 `minimax-h3/` |
| 格斗 LoRA ×3 | `loras/minimax-h3/H3_Combat_V2.safetensors`、`H3_Fight_Flow_V2.safetensors`、`Motion_Repair_V2.safetensors` | 权重 0.65 / 0.5 / 0.25（见 `references/pipeline-sop.md` §2 G 版基线） |
| RefMod ×2 | `refmods/woman_qipao_1mp.safetensors`、`refmods/man_suit_1mp.safetensors` | 对应参考图 `tela_refs/woman_qipao.jpg`、`tela_refs/man_suit.jpg` |

### 2.3 历史产物（服务器，核对用）

- 成片：`/appdata/output/video/h3_tela_source_v11_10s_00001_.mp4`（同目录还有 `v9`/`v10` 与 `fight_v9_win73_v2_desmear_00001_.mp4`）
- 本机留档：`research/source_v11/source_v11_10s.mp4`、`research/youtube/assets/v11_fight_10s.mp4`、`research/fightdesmear/`

## 3. 还原步骤

### 3.1 在已就绪的 GPU 服务器上直接重跑（最短路径）

```bash
# 0) 单次 SSH 连通检查 + 服务器状态（合并成一段，别拆多条）
#    主机/端口用 <GPU_HOST>:<GPU_PORT>（真实连接信息不入库，向项目主人索取）
#    推荐直接跑 preflight（单次 SSH、只读、T-15 脚本化）：
#    python ~/.workbuddy/skills/h3-fight-pipeline/scripts/preflight_h3_runtime.py --host <GPU_HOST> --port <GPU_PORT>
#    BLOCK 即先按 T-15 修法处理，不要提交；人工检查项：/opt/tela0522、TELA_EXECUTABLE、.runtime/、8188 /queue
# 1) 本地复现工作目录
mkdir -p ~/fight-v11 && cd ~/fight-v11
cp -r <本目录>/2026 <本目录>/build_v11.py <本目录>/wf_to_api.py <本目录>/prompt_v11.txt .
cp ~/.workbuddy/skills/h3-fight-pipeline/scripts/{hit_reality_gate,impact_gate,desmear_gate,time_budget_gate}.py .
# 2) 构建（会跑 4 道 gate，全过才写文件）
python build_v11.py     # 产出 2026/…source_v11.json 与 deploy_source_v11_bundle.sh
# 3) 单次 SSH 提交（不要长连接等结果）
ssh -p <GPU_PORT> root@<GPU_HOST> 'bash -s' < deploy_source_v11_bundle.sh   # 打印 PROMPT_ID
# 4) 短连接轮询：/queue 与 /root/ComfyUI/output/video/h3_tela_source_v11_10s_*.mp4
#    243 帧 / 768×1376 实测 430–438s
```

> 也可以不重跑 build，直接单次 SSH 执行本目录的 `deploy_source_v11_bundle.sh`（已内嵌 v11 工作流、提示词、`wf_to_api.py` 并 POST 到 127.0.0.1:8188）。
> 若服务器没有 `/root/wf_to_api.py` 等文件，bundle 会自己 `base64 -d` 落盘，无需预置。

### 3.2 新机器从零还原

1. 按 §2.1 装 ComfyUI 0.49 + `/opt/tela0522`（0.5.22），复制 `plugin_comfyui-h3-Tela/` 到 `custom_nodes/`，带 `TELA_EXECUTABLE` 启动 8188。
2. 按 §2.2 放齐权重/LoRA/RefMod（路径可不同，但工作流里引用的文件名要一致；改路径就改 base JSON 对应控件）。
3. 按 §3.1 的第 1–4 步跑。
4. 验收见 §4。

## 4. 验收（出片后必做）

1. 抽帧（每 0.2–0.3s 拼联系表）逐项目视，用 `assets/scorecard.md`：首帧格斗站架 → 每记击打接触瞬间 → 受力后仰/失衡/整步位移 → 低扫脚跟→向后坐倒（无空翻）→ 收尾喘息。
2. 已知历史：v10/v11 的 243 帧全片里，**前 4 拍（0–约 4.5s）一次过**；v10 在 5s 后被模型自补「踢-推-再倒」第二轮，v11 砍掉第 5 拍改纯收势。**当前成片取 0–4.5s**；双窗会重启动作编排、单窗 243 帧力学变软（见 `notes/2026-12-26-H3三定法.md` 与 TODO 已定结论）。
3. 拖影一票否决；若成型双影走 V2 Desmear（`references/h3-desmear.md`），不靠改提示词硬堆。

## 5. 坑与纪律

- **参数先查官方推荐，再上机**（用户 2026-12-28 硬纪律），脚本偏离官方区间须先说明并获认可。
- **远程/终端命令一次发一段**：多步探测合并成单次 SSH 批处理；提交与等待分离；长连接轮询会被 ~5 分钟断开。
- **画布 JSON 与 API 不一致**：新工作流删除 `widgets_values_named`（`build_v11.py` 里已强制断言 `len(wv)==57` 且清零）。
- **首帧断链**：v11 是纯 T2V，`node 1006` 的「首帧」link 必须为 None。
- **0.5.22 的 57 项补丁不可被 `git pull` 覆盖**；备份 `*.bak_20261223_*` 随包保留。
- **长镜头**不要用双窗或 10s 拼接：改走 `h3-long-video` 的整镜一次窗口化 `141/39/warmup:2:5/local`，或 0.6.1 `--extend` 续接（见 `skills/h3-long-video/`）。

## 6. 2026-12-28 16:20 服务器现状核查（随时间会变，仅供参考）

- GPU：`NVIDIA vGPU-32GB`，显存占用 328 MiB（空闲）
- `/opt/tela0522` = 0.5.22、`/opt/tela061` = 0.6.1 均在
- ComfyUI 进程 PID 6964，`python3 main.py --listen 0.0.0.0 --disable-pinned-memory`（已运行约 1h41m）
- ⚠️ 该进程环境变量里**没有 `TELA_EXECUTABLE`**，且 `custom_nodes/comfyui-h3-Tela/.runtime/` 目录存在 → 重启后 env 丢失，插件可能已回落到 `.runtime` 里自下载的版本；重跑格斗前先按 `references/pipeline-sop.md` §1 检查，必要时「停服 → 删 `.runtime` → 注入 `TELA_EXECUTABLE=/opt/tela0522/bin/tela` 重启」
- 插件实部署 md5 与 §1 表格一致；`/root/ComfyUI/models/{refmods,loras/minimax-h3}/`、`/appdata/output/video/` 历史格斗产物均在
- 2026-12-30 上述 L0/T-15 核查已脚本化：`scripts/preflight_h3_runtime.py`（只读、单次 SSH、PASS/WARN/BLOCK），提交前先跑它拿实时状态；本节的 PID/端口仅为历史快照
