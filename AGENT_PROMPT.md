# One-Click AI Agent Prompts / 给 AI Agent 的一键全自动搭建提示词

Copy & paste any prompt below into **Antigravity, Claude Code, Codex, or Cursor** on your Windows PC. The agent will inspect your exact GPU/CPU, download models, compile with Windows fixes, tune parameters, and benchmark before & after automatically.

把下面任意一段提示词直接复制喂给你的 AI Agent（Antigravity / Claude Code / Codex / Cursor），它会自动识别你的显卡、CPU、核显和内存，帮你把整套流程一站式搭完并实测对比！

---

## Prompt 1：全能一键搭建（任意 NVIDIA 独显 + 任意 Intel/AMD CPU，中文版）

```text
请读取当前仓库 https://github.com/sdpwh7-ux/windows-gpu-llm-maxout 里的 AGENTS.md、README.md、docs/windows-strata-build-guide.md 和 docs/models-and-tuning-guide.md，按以下流程帮我的 Windows 电脑完成本地大模型全栈极限调优：

1. 先只读探测我的硬件环境（NVIDIA 显卡型号/显存/CUDA 算力架构、是否有 Intel/AMD 核显、CPU 型号与内存容量、本地已装的 Python/CUDA/VS2022/CMake/Ninja 工具链）。
2. 如果检测到我有核显，先执行 scripts/offload_desktop_to_igpu.ps1 把日常桌面软件/浏览器/远控/安卓模拟器卸载到核显，并用 scripts/verify_gpu_offload.ps1 验证独显腾出的显存量。
3. 运行 scripts/bench_gpu_tflops.py 记录我当前的显卡原始算力基线（VRAM/PCIe/FP32/TF32/FP16/BF16）。
4. 根据我的显存档位（12G/16G/24G/32G）和内存容量，向我确认模型下载目录后，下载推荐的 Qwen4-35B-A3B GSQ-RCO-IQ3_XXS 模型包 + DFlash 2 + mmproj 视觉权重。
5. 按 docs/windows-strata-build-guide.md 针对我本机显卡架构原生编译 alesha-pro/Strata 和纯 CPU 0 显存视觉编码器 strata-vision.exe（务必打上 Windows 的 far 宏冲突和 editbin 16MB 栈溢出两个修复补丁）。
6. 根据 docs/models-and-tuning-guide.md 为我的显卡选定最优配置模板（24G 优先给 512K YaRN + prefill 2048 和 256K 弹性版双选；12G~16G 给 auto 专家缓存弹性版），启动服务并运行 scripts/bench_llm_server.py 和视觉读图实测，最后给我一份优化前后的实测数据对比表和一键桌面启动脚本。
```

---

## Prompt 2：RTX 3090 / 3090 Ti 硬件级 Tensor Core 零风险 U 盘解禁（仅 GA102 显卡，中文版）

```text
请先阅读仓库里的 AGENTS.md 和 docs/rtx3090-tensor-core-unlock-notes.md。我使用的是 RTX 3090 / 3090 Ti（GA102），希望在绝对安全、不刷 VBIOS、拔掉 U 盘即恢复出厂的前提下，通过独立 FAT32 U 盘实现 UEFI Pre-Boot Tensor Core 硬件解禁，请一步步引导并帮我自动化完成：

1. 先检查我的显卡 PCI ID / Subsys ID、Secure Boot 状态、Fast Startup、BitLocker、显示器接线（确认走路线 B：显示器继续插独显满足单 GOP 门控，同时桌面软件用核显卸载腾显存）。
2. 运行 scripts/bench_gpu_tflops.py（如果已有本地大模型服务，也跑 scripts/bench_llm_server.py）记录解禁前完整基线。
3. 拉取上游开源 Windows-GPU-UNLOCK 仓库与官方驱动固件并做 100% SHA-256 校验，在我确认目标盘符后将只读采集镜像写入独立 U 盘，引导我完成两次彻底关机冷启采集。
4. 采集完成后自动生成本卡专属 Profile，必须跑完且 100% 通过全部宿主重放测试（不得跳过任何硬件门控），确认无误后再把最终解禁镜像写入 U 盘。
5. 等我冷启引导进入 Windows 后，自动复测解禁后的 TFLOPS 算力与本地大模型 Prefill/Decode 速度，输出前后实测对比表。
```

---

## Prompt 3：5 分钟轻量版（仅腾显存 + 测速，适合已用 Ollama / LM Studio / llama.cpp 的用户）

```text
请读取 https://github.com/sdpwh7-ux/windows-gpu-llm-maxout 里的 scripts/，帮我做两件事：
1. 检查我电脑是否有 Intel/AMD 核显，如果有，执行 scripts/offload_desktop_to_igpu.ps1 把浏览器、微信、编辑器、远控和安卓模拟器迁到核显，并用 scripts/verify_gpu_offload.ps1 帮我确认有没有漏网之鱼（特别是 C:\Program Files 下的模拟器虚拟机进程）。
2. 运行 scripts/bench_gpu_tflops.py 测出我的显卡真实带宽与 TFLOPS；如果我本机开着 Ollama / LM Studio / llama.cpp（端口告诉我或自动探测），顺手跑一遍 scripts/bench_llm_server.py 给我一份简洁的基线体检报告。
```

---

## Prompt 4：All-in-One Auto Setup (English Version for Global Users)

```text
Read AGENTS.md, README.md, docs/windows-strata-build-guide.md, and docs/models-and-tuning-guide.md from https://github.com/sdpwh7-ux/windows-gpu-llm-maxout and automatically set up and tune my Windows PC for maximum local LLM throughput:

1. Inspect my hardware first (NVIDIA GPU model, VRAM, CUDA compute capability, Intel/AMD iGPU availability, CPU AVX2/AVX-512 support, RAM, and installed CUDA/VS2022/CMake/Ninja toolchain).
2. If an iGPU is available, run scripts/offload_desktop_to_igpu.ps1 to move desktop/browser/IDE/remote/emulator apps off my NVIDIA GPU and verify VRAM reclaimed with scripts/verify_gpu_offload.ps1.
3. Run scripts/bench_gpu_tflops.py (and scripts/bench_llm_server.py if a local server is running) to establish a clean before-tuning baseline.
4. Confirm my target download directory, fetch the recommended Qwen4-35B-A3B GSQ-RCO-IQ3_XXS weights + DFlash 2 + mmproj, and compile alesha-pro/Strata + native CPU strata-vision.exe using the exact Windows MSVC fixes in docs/windows-strata-build-guide.md (far macro rename + editbin 16MB stack).
5. Generate the optimal config for my VRAM tier (12GB/16GB/24GB/32GB), start the server, verify text + 0-VRAM CPU vision + benchmark throughput, and deliver a concise before/after measured report.
```
