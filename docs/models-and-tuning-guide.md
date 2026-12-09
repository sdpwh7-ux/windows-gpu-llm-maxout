# Models, Packing & Parameter Tuning Guide / 模型清单与全参数调优速查表

This guide covers the exact model artifacts used in our benchmarks and how to tune every Strata / Local LLM parameter for **12GB, 16GB, 24GB, and 32GB** NVIDIA GPUs on Windows.

---

## 1. Recommended Model Pack (`Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS`)

- **Primary Uncensored Pack (Best Overall)**: [`alesha-pro/Qwen4-35B-A3B-GSQ-RCO-Uncensored-GGUF`](https://huggingface.co/alesha-pro/Qwen4-35B-A3B-GSQ-RCO-Uncensored-GGUF)
- **Alternative Uncensored Pack (Unsloth `UD-IQ4_XS` / `UD-Q4_K_XL`)**: [`alesha-pro/Qwen4-35B-A3B-Uncensored-GGUF`](https://huggingface.co/alesha-pro/Qwen4-35B-A3B-Uncensored-GGUF)
- **Inference Engine (`sm_86` optimized fork)**: [`alesha-pro/Strata`](https://github.com/alesha-pro/Strata)
- **Why `GSQ-RCO-Uncensored`?**
  - Compact `~14.03 GB` trunk (10,240 MoE experts across 40 layers = `11.28 GiB` in VRAM) with lower perplexity (`PPL 8.369`) than standard `23 GB` `UD-Q4_K_XL` quantizations.
  - Uncensoring uses runtime orthogonal projection (`qwen4-35b-a3b-cvec-nht.gguf`, `--cvec-mode project`, layers 1–39) — **removes refusals without degrading coding/math intelligence**.
  - Fits **100% of all 10,240 experts + full 256K–512K `int8` KV + DFlash 2 drafter** simultaneously inside a single **24GB** GPU!

### One-Command Download (`hf` CLI)
```bash
# Optional for Mainland China high-speed direct mirror:
# set HF_ENDPOINT=https://hf-mirror.com
hf download alesha-pro/Qwen4-35B-A3B-GSQ-RCO-Uncensored-GGUF \
  Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf \
  ngram/Qwen4-35B-A3B-ngram-IQ4_NL.gguf \
  mmproj-F16.gguf \
  qwen4-35b-a3b-cvec-nht.gguf \
  dflash2-q4_0-sel4.pack \
  expert-profile-40x256.bin \
  --include "configs/*" \
  --local-dir qwen4-gsq
```

### Required Files
| File | Approx Size | Purpose |
|---|---:|---|
| `Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf` | `14.5 GiB` | Base trunk weights (split into `trunk40.gguf` + Strata pack) |
| `dflash2-q4_0-sel4.pack` | `212 MiB` | DFlash 2 8-token speculative drafter (`~411 MiB` VRAM, 60%–65% acceptance) |
| `mmproj-F16.gguf` | `858 MiB` | Multimodal vision tower weights (runs on CPU via `strata-vision.exe` = **0 MiB VRAM**) |
| `expert-profile-40x256.bin` | `80 KiB` | Routing-frequency profile to pre-fill GPU expert cache in ~1.0s |
| `qwen4-35b-a3b-cvec-nht.gguf` *(optional)* | `314 KiB` | Control vector (enable via `--control-vector-scaled <path>:1.0 --cvec-mode project --control-vector-layer-range 1 39`) |
| `ngram/Qwen4-35B-A3B-ngram-IQ4_NL.gguf` *(or reuse any local Qwen4-35B GGUF)* | `11.5 GiB` | Per-layer token embedding (`per_layer_token_embd.weight`) table; read via NVMe `--ple-io direct` (zero extra RAM lock!) |

> **Mainland China Fast Download Tip**: Set `HF_ENDPOINT=https://hf-mirror.com` when downloading via `huggingface-cli` / Python / `curl` for direct high-speed pulls without proxy traffic.
> **Already have another `Qwen4-35B-A3B-*.gguf` locally?** You can skip downloading the 11.5 GB `ngram` shard and pass your existing GGUF to `--ple-gguf` — just make sure you ALSO pass `--native-dense-gguf <trunk40.gguf>` so Strata doesn't double-load dense tensors!

### Splitting & Packing (One-Time, ~15 Seconds)
Follow `alesha-pro/Strata`'s pack tooling (`terminal/tools/pack_qwen4.py` or `setup.py`) to produce:
1. `Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-trunk40.gguf`
2. `packs/qwen4-gsq-iq3xxs/` (`dense.bin`, `index.txt`, `native_experts.txt`, `tokenizer/`)

---

## 2. Parameter Tuning Cheat Sheet by GPU VRAM Tier

| Parameter | 12GB–16GB GPU (3060 / 4060 Ti / 4070 Ti / 4080) | 24GB Daily Elastic (3090 / 3090 Ti / 4090) | 24GB Max-Out 512K (3090 / 3090 Ti / 4090) | 32GB+ GPU (RTX 5090 / A6000) |
|---|---|---|---|---|
| `--expert-cache` | `auto` (fills available VRAM with hottest experts) | **`10240`** (100% resident, 0 PCIe thrash) | **`10240`** (100% resident, 0 PCIe thrash) | **`10240`** |
| `--max-context` | `131072` (128K) | `262144` (256K) | **`524288` (512K)** | **`524288` (512K)** |
| `--rope-scaling` | *(omit ≤ 256K)* | *(omit ≤ 256K)* | **`yarn --rope-scale 2`** *(mandatory > 256K!)* | **`yarn --rope-scale 2`** |
| `--kv` | `int8` (or `k8v4` on 12GB) | **`int8`** | **`int8`** *(faster & higher quality than `k8v4`!)* | **`int8`** (or `fp16`) |
| `--prefill` | `512` | `512` | **`2048`** *(triggers 39/40 fused kernels!)* | **`2048`** or `4096` |
| `--ple-io` | `direct` (NVMe, saves 11.5 GB RAM) | `direct` (or `ram` if 64GB+ RAM) | `direct` (or `ram` if 64GB+ RAM) | `ram` (if 64GB+ RAM) |
| `--vram-reserve-mib` | `1024` | `1024` | `512` | `1024` |
| `vram_elastic` | `true` | `true` (`POST /v1/vram` instant shrink/restore) | `false` *(avoids fragmentation at 512K)* | `true` |
| `vision.gpu` | `false` (**0 MiB VRAM CPU Vision**) | `false` (**0 MiB VRAM CPU Vision**) | `false` (**0 MiB VRAM CPU Vision**) | `false` |
| Typical Free VRAM | `~1.0–1.5 GiB` | **`~3.8–3.9 GiB`** | **`~0.7–0.9 GiB`** | **`~8+ GiB`** |

---

## 3. Crucial Tuning Lessons Learned (Real Measurements)

1. **`--kv int8` beats `--kv k8v4` on BOTH speed and quality** (when it fits):
   - Measured on RTX 3090 Ti at 512K + `--prefill 2048`: `int8` achieved **`4,808 tok/s`** Prefill / **`267.5 tok/s`** Decode vs `k8v4`'s `3,907 tok/s` Prefill / `255.6 tok/s` Decode (because `k8v4` runs Hadamard rotation + Q4_0 dequant on V every step).
2. **`--prefill 2048` vs `--prefill 512`**:
   - Chunks `>= 1024` unlock Strata's **39/40 full fused prefill kernels**, nearly doubling long-context Prefill throughput (`2,515 → 4,808 tok/s` under identical background load, and `4,850 tok/s` on 21K prompts!).
3. **Always pair `--max-context 524288` with `--rope-scaling yarn --rope-scale 2`**:
   - Without YaRN scaling, positions beyond Qwen4's native `262,144` training length rotate to unseen angles and degrade coherence.
4. **Eliminate Windows WDDM background 3D contention with a $3 HDMI Dummy Plug (Zero-Click!)**:
   - Even when Chrome / Electron / Android emulators render on your iGPU, active 60fps videos/animations still trigger DWM cross-adapter Present on the display-owning NVIDIA GPU, cutting decode throughput by ~15–22% (`338 → 267 tok/s`).
   - **Zero-Click Fix**: Keep your **DisplayPort** monitor on your NVIDIA GPU and plug an **HDMI dummy plug** into your motherboard's Intel/AMD iGPU port. When you press your DP monitor's power button, Windows automatically disconnects NVIDIA display output (`display_active: Disabled`) and hands desktop + remote control to the iGPU (`1%` NVIDIA idle!). Measured result on 512K YaRN + `prefill 2048`: **`338.4` (Code) / `349.6 tok/s` (Math) Decode** and **`5,803.8 tok/s` Prefill** (5.5K prompt in **0.95s**)!
5. **Recommended Environment Variables (Single-GPU Ampere `sm_86`)**:
   ```cmd
   set STRATA_ARENA_RAM_WAIT_S=0
   set STRATA_GDN_SPLIT=16
   set STRATA_MOE_SH9=0
   ```
   *(On `sm_86`, `alesha-pro/Strata` automatically enables all 22 Ampere exact speed switches by default.)*
