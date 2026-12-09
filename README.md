<div align="center">

# ⚡ Windows GPU & Local LLM Max-Out Playbook

**Squeeze every last drop of VRAM, Tensor Core TFLOPS, and Token/s out of a single NVIDIA GPU on Windows 10/11.**
**一套让任意 NVIDIA 独显（12GB / 16GB / 24GB / 32GB）+ 任意 Intel / AMD 核显 Windows 主机原地起飞的本地大模型与显卡极限调优开源工具箱（Agent-First，直接喂给 AI 即可全自动搭建）。**

[![License: MIT](https://img.shields.io/badge/License-MIT-22c55e.svg?style=for-the-badge)](LICENSE)
[![OS: Windows 10/11](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D6?style=for-the-badge&logo=windows&logoColor=white)](#)
[![CUDA: RTX 30/40/50](https://img.shields.io/badge/NVIDIA-RTX%2030%20%2F%2040%20%2F%2050-76B900?style=for-the-badge&logo=nvidia&logoColor=white)](#)
[![Agent Ready](https://img.shields.io/badge/Agent--Ready-Antigravity%20%7C%20Claude%20Code%20%7C%20Codex%20%7C%20Cursor-a855f7?style=for-the-badge)](AGENT_PROMPT.md)
[![Model Pack](https://img.shields.io/badge/Model-Qwen4--35B--A3B%20GSQ--RCO%20Uncensored-ff4a1c?style=for-the-badge&logo=huggingface&logoColor=white)](https://huggingface.co/alesha-pro/Qwen4-35B-A3B-GSQ-RCO-Uncensored-GGUF)

[🤖 一键喂给 AI Agent 自动搭建](#-agent-first-one-click-setup--直接喂给-ai-agent-全自动搭建) · [🧬 核心模型与无审查魔改](#-model-spotlight--核心模型与无审查魔改包) · [📊 实测图表](#-highlights--单卡-rtx-3090-ti-24gb-满血实测) · [🚀 3 分钟手动套用](#-quick-start--3-分钟快速套用) · [📘 模型与全参数调优](docs/models-and-tuning-guide.md) · [🔧 Windows 编译避坑](docs/windows-strata-build-guide.md) · [🔓 GA102 解禁笔记](docs/rtx3090-tensor-core-unlock-notes.md)

</div>

---

## 🧬 Model Spotlight / 核心模型与无审查魔改包

本方案主力实测模型为目前单卡 24GB 综合精度与速度双第一的 **Qwen4-35B-A3B 无审查高精魔改版**：

| 资源 | 链接 | 核心亮点 |
|---|---|---|
| **🔥 主力无审查魔改模型包** | **[alesha-pro/Qwen4-35B-A3B-GSQ-RCO-Uncensored-GGUF](https://huggingface.co/alesha-pro/Qwen4-35B-A3B-GSQ-RCO-Uncensored-GGUF)** | **14.03 GB** `GSQ-RCO-IQ3_XXS` 量化，实测困惑度 **`PPL 8.369` 反杀 23 GB `UD-Q4_K_XL`**；内置 `qwen4-35b-a3b-cvec-nht.gguf`（1~39 层正交投影无损去审查向量，不降智）+ DFlash 2 + `mmproj-F16` 视觉 |
| **📦 备选无审查包（Unsloth 底）** | **[alesha-pro/Qwen4-35B-A3B-Uncensored-GGUF](https://huggingface.co/alesha-pro/Qwen4-35B-A3B-Uncensored-GGUF)** | `19.00 GB` `UD-IQ4_XS` / `UD-Q4_K_XL` 方案，适合追求更高原位宽的用户 |
| **⚡ 推理引擎（sm_86 魔改分支）** | **[alesha-pro/Strata](https://github.com/alesha-pro/Strata)**（基于 [Niko1221/Strata](https://github.com/Niko1221/Strata)） | 原生 `sm_86` 22 项加速开关、全 10,240 专家常驻、DFlash 2 8-token 并行验证、512K YaRN 与 0 显存 CPU 视觉 |

---

## 🤖 Agent-First One-Click Setup / 直接喂给 AI Agent 全自动搭建！

不想自己一步步折腾？**把这个仓库地址 + 下面任意一段提示词直接丢给 Antigravity / Claude Code / Codex / Cursor**——Agent 会自动读取本仓库的 [`AGENTS.md`](AGENTS.md)，探测你的显卡显存与 CPU/核显，自动核显腾显存、下载对应模型、打上 Windows 编译补丁编译引擎、按显存档位调到最优并给你出实测对比报告！

<details open>
<summary><b>⚡ 点击一键复制：全自动搭建提示词（任意 NVIDIA 独显 + Intel/AMD 核显通用）</b></summary>

```text
请读取 https://github.com/sdpwh7-ux/windows-gpu-llm-maxout 里的 AGENTS.md、README.md、docs/windows-strata-build-guide.md 和 docs/models-and-tuning-guide.md，按 SOP 帮我的 Windows 电脑完成本地大模型全栈极限调优：
1. 只读探测我的硬件（NVIDIA 显卡型号/显存/算力架构、Intel/AMD 核显、CPU/内存与 CUDA/VS2022 工具链）。
2. 若有核显，执行 scripts/offload_desktop_to_igpu.ps1 把日常软件/浏览器/远控/安卓模拟器迁去核显，并用 scripts/verify_gpu_offload.ps1 验证腾出的显存。
3. 运行 scripts/bench_gpu_tflops.py 记录显卡原始算力基线。
4. 向我确认模型目录后下载 Qwen4-35B-A3B GSQ-RCO-IQ3_XXS + DFlash 2 + mmproj，按 docs/windows-strata-build-guide.md 原生编译 alesha-pro/Strata 与 0 显存 CPU 视觉 strata-vision.exe（打上 far 宏 + editbin 16MB 栈两个 Windows 补丁）。
5. 按我的显存档位（12G/16G/24G/32G）生成最优配置，启动并运行 scripts/bench_llm_server.py + 视觉读图实测，输出前后实测对比表。
```

</details>

> 👉 更多提示词（含 **RTX 3090 / 3090 Ti 零风险 U 盘硬件解禁引导**、**5 分钟轻量腾显存版**、**English Prompt**）见 **[`AGENT_PROMPT.md`](AGENT_PROMPT.md)**。

---

## 📊 Highlights / 单卡 RTX 3090 Ti 24GB 满血实测

![Tensor Core Unlock TFLOPS](assets/01-tflops-unlock.png)
![Qwen4-35B-A3B Inference Speedup](assets/02-llm-speedup.png)
![Single 24GB Full-Stack Architecture](assets/03-architecture-24gb.png)

---

## 🧠 Full-Stack Architecture / 为什么这套方案能榨干单卡？

```mermaid
flowchart LR
    A["Desktop / Chrome / Remote / Emulators"] -->|"GpuPreference=1 (iGPU Offload)"| B["Intel / AMD iGPU<br/>Reclaims 3–8 GB VRAM"]
    C["USB UEFI Pre-Boot<br/>(Optional GA102 Unlock, Zero VBIOS Flash)"] -->|"BF16 79 → 131.1 TFLOPS<br/>TF32 +72.8%"| D["Single NVIDIA GPU<br/>22.09 GiB Clean VRAM"]
    D --> E["alesha-pro/Strata Native CUDA<br/>10,240/10,240 Experts Resident<br/>512K YaRN int8 KV + DFlash 2"]
    F["Multimodal Images"] -->|"0 MiB VRAM"| G["Native AVX2 / AVX-512 CPU<br/>strata-vision.exe (0.82s)"]
    G --> E
    E --> H["OpenAI & Anthropic API<br/>349.6 tok/s Decode · 5,804 tok/s Prefill (Measured)"]
```

---

## 🌍 Universal Compatibility Matrix / 通用适配矩阵（不限型号！）

| Optimization Pillar | Applicable Hardware | Immediate Benefit | File / Guide |
|---|---|---|---|
| **1. One-Click iGPU VRAM Isolation** | **Any** NVIDIA GPU + **Any** Intel (UHD/Iris/Arc) or AMD Radeon iGPU | Reclaim **3–8 GB** VRAM from Chrome, WeChat, Discord, VS Code, remote desktop & Android emulators (MuMu / LDPlayer / BlueStacks) — **even with monitor plugged into NVIDIA GPU** | [`scripts/offload_desktop_to_igpu.ps1`](scripts/offload_desktop_to_igpu.ps1)<br>[`scripts/verify_gpu_offload.ps1`](scripts/verify_gpu_offload.ps1) |
| **2. Raw GPU TFLOPS & Bandwidth Bench** | **Any** NVIDIA CUDA GPU (RTX 30/40/50) | Measure VRAM D2D, PCIe H2D/D2H, FP32, TF32, FP16 & BF16 TFLOPS + live power/temp in 10s | [`scripts/bench_gpu_tflops.py`](scripts/bench_gpu_tflops.py) |
| **3. Universal Local LLM A/B Bench** | **Any** OpenAI-compatible server (Strata, llama.cpp, vLLM, Ollama, LM Studio) | Standardized Code Decode, Math Reasoning, 5.5K & 21K Long-Context Prefill bench + GPU telemetry | [`scripts/bench_llm_server.py`](scripts/bench_llm_server.py) |
| **4. Windows Native Strata + 0-VRAM Vision** | **Any** RTX 30/40/50 (12GB–32GB) + AVX2/AVX-512 CPU | MSVC + CUDA + Ninja build steps + **2 Windows bug fixes** (`far` macro + `editbin 16MB stack`) + 12G/16G/24G configs | [`docs/windows-strata-build-guide.md`](docs/windows-strata-build-guide.md)<br>[`docs/models-and-tuning-guide.md`](docs/models-and-tuning-guide.md) |
| **5. Reversible Pre-Boot Tensor Core Unlock** | **RTX 3090 / 3090 Ti (GA102)** | Unlock **+65% FP16/BF16 & +73% TF32** via dedicated FAT32 USB UEFI pre-boot (**zero VBIOS flash**, unplug USB to revert) | [`docs/rtx3090-tensor-core-unlock-notes.md`](docs/rtx3090-tensor-core-unlock-notes.md) |

---

## 🚀 Quick Start / 3 分钟快速套用

### 1. One-Click Reclaim 3–8 GB of NVIDIA VRAM (Universal)
> Enable `iGPU Multi-Monitor` in BIOS first. Works on any Intel/AMD CPU with integrated graphics.

```powershell
# Pin browsers, chat/office apps, IDEs, remote desktop & Android emulators to iGPU
powershell -ExecutionPolicy Bypass -File .\scripts\offload_desktop_to_igpu.ps1

# Verify exact Dedicated VRAM & 3D split per process (iGPU vs NVIDIA dGPU)
powershell -ExecutionPolicy Bypass -File .\scripts\verify_gpu_offload.ps1

# Fully revert anytime
powershell -ExecutionPolicy Bypass -File .\scripts\offload_desktop_to_igpu.ps1 -Undo
```

**Real measured VRAM reclaimed & zero-click headless boost on Windows 11:**
- Remote Desktop (`GameViewer`): **`7.1 GB` → `0 MB`** on NVIDIA GPU
- Android Emulator hypervisor (`MuMuVMMHeadless.exe`): **`518.8 MiB` → `28.9 MiB`** (`-94%`, rendering moved to iGPU; set emulator renderer to DirectX!)
- **Pro Trick (Zero-Click Headless Compute Mode)**: Keep your **DisplayPort** monitor on your NVIDIA GPU and plug a **$3 HDMI dummy plug** into your motherboard's Intel/AMD iGPU port. Simply pressing your DP monitor's power button disconnects NVIDIA display output (`display_active: Disabled`), automatically hands desktop & remote control to your iGPU, drops NVIDIA idle GPU usage **`39% → 1%`**, frees another **`+653 MiB`** VRAM, and boosts 512K inference straight to **`349.6 tok/s` Decode & `5,803.8 tok/s` Prefill**! Turn the DP monitor back on to seamlessly resume normal desktop use.

### 2. Benchmark Your GPU & Local LLM (Before / After)

```powershell
# Raw VRAM D2D, PCIe H2D/D2H, FP32 / TF32 / FP16 / BF16 TFLOPS
python .\scripts\bench_gpu_tflops.py results_before.json

# OpenAI-compatible Local LLM benchmark (Code / Math / 5.5K / 21K Prefill)
python .\scripts\bench_llm_server.py http://127.0.0.1:8080 baseline --include-21k
```

### 3. Pick Your VRAM Config Template (`configs/`)
- **24GB Max-Out 512K YaRN (`prefill 2048`, all 10,240 experts)**: [`configs/strata-24gb-512k-yarn-optimal.json`](configs/strata-24gb-512k-yarn-optimal.json)
- **24GB Daily Elastic 256K (`~3.9 GiB` free VRAM + `POST /v1/vram`)**: [`configs/strata-24gb-256k-elastic.json`](configs/strata-24gb-256k-elastic.json)
- **12GB–16GB Starter (RTX 3060 / 4060 Ti / 4070 Ti / 4080 / 5070 Ti)**: [`configs/strata-12gb-16gb-starter.json`](configs/strata-12gb-16gb-starter.json)

---

## 📈 Reference Benchmarks (RTX 3090 Ti 24GB + Ryzen 7 9800X3D + 48GB DDR5-6000)

| Stage | Context | Decode (`tok/s`) | Long Prefill (`tok/s`) | Status |
|---|---|---:|---:|---|
| `llama.cpp Q4_K_M` baseline | 32K–64K | `95 – 152` | — | Measured |
| Upstream `Strata + Q4_K_M + MTP` | 256K–512K | `224 – 248` | `4,316` (16K) | Measured |
| `alesha-pro/Strata (sm_86) + GSQ + DFlash 2` (Pre-Unlock) | 256K `int8` | `284.5 – 312.4` | `3,023` (5.5K, `pf=512`) | Measured |
| **Unlocked (131 TFLOPS) + Low GPU Load (12%)** | 256K `int8` | **`338.3`** | `3,605` (5.5K, `pf=512`) | Measured |
| **Unlocked + `512K YaRN + prefill 2048` (Monitor ON, 39% bg load)** | **512K YaRN** | `267.5` | `4,850` (21K in 4.36s) | Measured (`48.5°C`) |
| **Unlocked + `512K YaRN + prefill 2048` (Monitor OFF → iGPU Dummy Plug, 1% idle)** | **512K YaRN** | **`338.4` (Code) / `349.6` (Math)** | **`5,803.8`** (5.5K in 0.95s) | **100% Measured** (`54.7°C`) |
| **Unlocked + `512K YaRN` Real 201K Context Agent Session** | **512K YaRN** | **`141.2`** (at 201K!) | **`3,713.4`** (201,671 tok in 54.3s) | **100% Measured** |
| **CPU AVX-512 Vision (`strata-vision`)** | Multimodal | **0.82 s end-to-end** | **0 MiB VRAM** | Measured |

---

## 🤝 Credits & Community

- [alesha-pro/Strata](https://github.com/alesha-pro/Strata) & [Niko1221/Strata](https://github.com/Niko1221/Strata) — High-throughput MoE inference engine, DFlash 2, and zero-VRAM `strata-vision`
- [alesha-pro/Qwen4-35B-A3B-GSQ-RCO-Uncensored-GGUF](https://huggingface.co/alesha-pro/Qwen4-35B-A3B-GSQ-RCO-Uncensored-GGUF) — Compact high-precision GSQ-RCO quantization pack
- Upstream open-source GA102 pre-boot unlock research (`Windows-GPU-UNLOCK` / `Zagitta/gpu-unlock`)

⭐ **If this playbook freed up your VRAM or boosted your local LLM speed, drop a Star and open an Issue/PR with your GPU's before & after benchmark!**
