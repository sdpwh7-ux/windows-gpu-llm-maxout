# Windows GPU & Local LLM Max-Out Playbook (`windows-gpu-llm-maxout`)

> **Squeeze every last drop of VRAM, Tensor Core TFLOPS, and Token/s out of a single NVIDIA GPU on Windows 10/11.**
> **一套让任意 Windows 独显主机（12GB / 16GB / 24GB / 32GB NVIDIA + 任意 Intel/AMD 核显）原地起飞的本地大模型与显存极限调优工具箱。**

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![OS: Windows 10/11](https://img.shields.io/badge/OS-Windows%2010%2F11-blue.svg)](#)
[![GPU: Any NVIDIA CUDA](https://img.shields.io/badge/GPU-RTX%2030%2F40%2F50%20Series-76B900.svg)](#)

---

## 🤖 Agent-First One-Click Setup / 直接喂给 AI Agent 自动全套搭建！

Don't want to configure anything by hand? **Clone this repo or paste ONE prompt from [`AGENT_PROMPT.md`](AGENT_PROMPT.md) into Antigravity / Claude Code / Codex / Cursor** — your AI Agent automatically reads [`AGENTS.md`](AGENTS.md), inspects your exact GPU & CPU, offloads desktop/emulator apps to your iGPU, downloads the right model pack, compiles Strata with our Windows fixes, tunes parameters for your VRAM tier (12G/16G/24G/32G), and guides you through the optional GA102 unlock + before/after benchmarks!

👉 **[一键复制给 Agent 的中英文提示词 → `AGENT_PROMPT.md`](AGENT_PROMPT.md)**
👉 **[模型下载清单与 12G/16G/24G/32G 全参数调优速查表 → `docs/models-and-tuning-guide.md`](docs/models-and-tuning-guide.md)**

---

## Highlights / 核心成果（单卡 RTX 3090 Ti 24GB 实测）

![Tensor Core Unlock TFLOPS](assets/01-tflops-unlock.png)
![Qwen4-35B-A3B Inference Speedup](assets/02-llm-speedup.png)
![Single 24GB Full-Stack Architecture](assets/03-architecture-24gb.png)

---

## Works on ANY Windows PC / 通用适配矩阵（不限 3090 Ti / 不限 9800X3D！）

| Optimization Pillar | Applicable Hardware | What You Get Immediately | Script / Guide |
|---|---|---|---|
| **1. One-Click iGPU VRAM Isolation** | **Any** NVIDIA GPU + **Any** Intel (UHD/Iris/Arc) or AMD Radeon iGPU | Reclaim **3–8 GB** of free VRAM from Chrome, WeChat, Discord, VS Code, remote desktop, and Android emulators (MuMu / LDPlayer / BlueStacks) — **even with your monitor plugged into the NVIDIA GPU!** | [`scripts/offload_desktop_to_igpu.ps1`](scripts/offload_desktop_to_igpu.ps1)<br>[`scripts/verify_gpu_offload.ps1`](scripts/verify_gpu_offload.ps1) |
| **2. Raw GPU TFLOPS & Bandwidth Bench** | **Any** NVIDIA CUDA GPU (RTX 30/40/50) | Measure real VRAM D2D, PCIe H2D/D2H, FP32, TF32, FP16, BF16 TFLOPS + live power/temp in 10s | [`scripts/bench_gpu_tflops.py`](scripts/bench_gpu_tflops.py) |
| **3. Universal Local LLM A/B Bench** | **Any** OpenAI-compatible server (Strata, llama.cpp, vLLM, Ollama, LM Studio) | Standardized Coding Decode, Math Reasoning, 5.5K & 21K Long-Context Prefill benchmark + live GPU telemetry | [`scripts/bench_llm_server.py`](scripts/bench_llm_server.py) |
| **4. Windows Native Strata + 0-VRAM CPU Vision** | **Any** RTX 30/40/50 (12GB–32GB) + AVX2/AVX-512 CPU | Exact MSVC + CUDA + Ninja build steps + **2 Windows bug fixes** (`far` macro + `editbin 16MB stack`) + ready-to-use 12G/16G/24G configs | [`docs/windows-strata-build-guide.md`](docs/windows-strata-build-guide.md)<br>[`configs/`](configs/) |
| **5. Reversible Pre-Boot Tensor Core Unlock** | **RTX 3090 / 3090 Ti (GA102)** | Unlock +65% FP16/BF16 & +73% TF32 Tensor Core throughput via USB UEFI pre-boot (**zero VBIOS flash**, unplug USB to revert) | [`docs/rtx3090-tensor-core-unlock-notes.md`](docs/rtx3090-tensor-core-unlock-notes.md) |

---

## Quick Start / 3 分钟快速套用

### Step 1: Reclaim 3–8 GB of NVIDIA VRAM with One Command (Universal)
> 适用所有带核显的 Intel / AMD Windows 电脑（先在 BIOS 打开 `iGPU Multi-Monitor`）。

```powershell
# 1. Pin browsers, chat/office apps, remote desktop, IDEs, and Android emulators to iGPU
powershell -ExecutionPolicy Bypass -File .\scripts\offload_desktop_to_igpu.ps1

# (Optional) Add any custom executable
powershell -ExecutionPolicy Bypass -File .\scripts\offload_desktop_to_igpu.ps1 -ExtraPaths "D:\MyApp\app.exe"

# (Optional) Revert everything cleanly at any time
powershell -ExecutionPolicy Bypass -File .\scripts\offload_desktop_to_igpu.ps1 -Undo
```

Restart your desktop apps (or reboot once), then verify every single process migrated off your NVIDIA GPU:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\verify_gpu_offload.ps1
```

**Real-world wins measured on Windows 11:**
- Remote Desktop (`GameViewer`): **`7.1 GB` → `0 MB`** on NVIDIA GPU
- Android Emulator VM renderer (`MuMuVMMHeadless.exe`): **`518.8 MiB` → `28.9 MiB`** (`-94%` VRAM; rendering shifted to AMD iGPU; tip: use DirectX mode in emulator settings!)
- RTX 3090 Ti clean idle VRAM: **`22.09 GiB` FREE** out of `24 GiB` (while keeping the monitor plugged into the RTX 3090 Ti!).

---

### Step 2: Benchmark Your GPU's Real TFLOPS & Bandwidth (Universal)

```powershell
python .\scripts\bench_gpu_tflops.py results_before.json
```

Measures VRAM D2D (`GB/s`), PCIe H2D/D2H (`GB/s`), `FP32`, `TF32`, `FP16 (FP32 acc)`, `FP16 (FP16 acc)`, and `BF16 (FP32 acc)` with live `nvidia-smi` power/clock/temperature logging.

---

### Step 3: Benchmark Any Local LLM Server (Universal)

Works out-of-the-box with **Strata, llama.cpp, vLLM, SGLang, Ollama, LM Studio**:

```powershell
python .\scripts\bench_llm_server.py http://127.0.0.1:8080 baseline --include-21k
```

---

### Step 4: Deploy Optimized Strata + DFlash 2 + 0-VRAM CPU Vision on Windows

1. Follow [`docs/windows-strata-build-guide.md`](docs/windows-strata-build-guide.md) to build `strata.exe` and native AVX2/AVX-512 `strata-vision.exe` on Windows (includes the exact `<windef.h>` `far` macro fix and `editbin /STACK:16777216` fix for 64-token CUDA Graph capture).
2. Pick the config template matching your GPU VRAM in [`configs/`](configs/):
   - **24GB Max-Out (512K YaRN + All 10,240 Experts + `prefill 2048`)**: [`configs/strata-24gb-512k-yarn-optimal.json`](configs/strata-24gb-512k-yarn-optimal.json)
   - **24GB Daily Elastic (256K + `~3.9 GiB` free VRAM + instant `POST /v1/vram` shrink/restore)**: [`configs/strata-24gb-256k-elastic.json`](configs/strata-24gb-256k-elastic.json)
   - **12GB–16GB Starter (RTX 3060 / 4060 Ti / 4070 Ti / 4080 / 5070 Ti)**: [`configs/strata-12gb-16gb-starter.json`](configs/strata-12gb-16gb-starter.json)

---

## Reference Benchmarks (Single RTX 3090 Ti 24GB + Ryzen 7 9800X3D + 48GB DDR5-6000)

### 1. Hardware Tensor Core Unlock (PyTorch CUDA, Measured)
| Precision | Stock | Unlocked (UEFI Pre-Boot) | Gain |
|---|---:|---:|---:|
| **TF32 (Tensor Core)** | `38.68 TFLOPS` | **`66.84 TFLOPS`** | **+72.8%** |
| **FP16 (FP32 acc)** | `78.04 TFLOPS` | **`128.53 TFLOPS`** | **+64.7%** |
| **BF16 (FP32 acc)** | `79.09 TFLOPS` | **`131.10 TFLOPS`** | **+65.8%** |

### 2. Local `Qwen4-35B-A3B` Progression (Single 24GB Card)
| Stage | Context | Decode (`tok/s`) | Long Prefill (`tok/s`) | Notes |
|---|---|---:|---:|---|
| `llama.cpp Q4_K_M` baseline | 32K–64K | `95 – 152` | — | Measured |
| Upstream `Strata + Q4_K_M + MTP` | 256K–512K | `224 – 248` | `4,316` (16K) | Measured |
| `alesha-pro/Strata (sm_86) + GSQ + DFlash 2` (Pre-Unlock) | 256K `int8` | `284.5 – 312.4` | `3,023` (5.5K, `pf=512`) | Measured, 10,240/10,240 experts |
| **Unlocked + `GSQ + DFlash 2` (Low GPU Load 12%)** | 256K `int8` | **`338.3`** | `3,605` (5.5K, `pf=512`) | Measured |
| **Unlocked + `512K YaRN + prefill 2048` (Under 39% bg load)** | **512K YaRN** | `267.5` | **`4,850`** (21K in 4.36s) | Measured, peak temp `48.5°C` |
| **Unlocked + `512K YaRN + prefill 2048` (Idle Projected\*)** | **512K YaRN** | **`~320 – 345`** | **`~5,200 – 5,600`** | \*Projected without background 3D contention |
| **CPU AVX-512 Vision (`strata-vision`)** | Multimodal | **0.82 s end-to-end** | **0 MiB VRAM** | Measured on 9800X3D |

---

## Credits & Upstream Projects

- [alesha-pro/Strata](https://github.com/alesha-pro/Strata) & [Niko1221/Strata](https://github.com/Niko1221/Strata) — High-throughput MoE inference engine, DFlash 2, and zero-VRAM `strata-vision`
- [alesha-pro/Qwen4-35B-A3B-GSQ-RCO-Uncensored-GGUF](https://huggingface.co/alesha-pro/Qwen4-35B-A3B-GSQ-RCO-Uncensored-GGUF) — Compact high-precision GSQ-RCO quantization pack
- Upstream open-source GA102 pre-boot unlock research (`Windows-GPU-UNLOCK` / `Zagitta/gpu-unlock`)

---

## License

MIT License — fork, star, adapt to your own GPU/CPU rig, and share your before/after benchmark numbers!
