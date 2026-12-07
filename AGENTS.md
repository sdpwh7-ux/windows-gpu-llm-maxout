# AGENTS.md — Automated Setup SOP for AI Coding Agents

When a user clones `windows-gpu-llm-maxout` and asks you (Antigravity, Claude Code, Codex, Cursor, etc.) to set up, tune, or unlock their Windows PC, follow this strict, hardware-adaptive SOP.

## 1. Golden Safety Rules
- **NEVER flash VBIOS** or modify Windows EFI system partitions irreversibly. Any GA102 pre-boot unlock MUST live strictly on a dedicated removable FAT32 USB stick and pass 100% of upstream host replay tests before cold-booting.
- **NEVER bypass hardware safety gates** (e.g., single-GOP check, Secure Boot check, PROM hash check, cold-state verification).
- **NEVER fabricate benchmarks**: Always run `scripts/bench_gpu_tflops.py` and `scripts/bench_llm_server.py` before and after changes, and report real measured values.
- **Ask before huge downloads (>5 GB)** or formatting any removable USB drive.

## 2. Phase 1 — Hardware Discovery (Read-Only)
Run a single inspection command to detect:
- NVIDIA GPU model, VRAM (MiB), compute capability (`sm_86` / `sm_89` / `sm_120`), driver & CUDA version (`nvidia-smi`).
- Integrated GPU presence (Intel UHD/Iris/Arc or AMD Radeon iGPU via `Win32_VideoController`).
- CPU model, core count, AVX2/AVX-512 support, and total system RAM (`Win32_Processor`, `Win32_OperatingSystem`).
- Existing Python/CUDA/VS2022 Build Tools/CMake/Ninja installations.

## 3. Phase 2 — Universal iGPU VRAM Offload (If iGPU Present)
1. Run `powershell -ExecutionPolicy Bypass -File .\scripts\offload_desktop_to_igpu.ps1`.
2. Remind the user to restart desktop apps (or reboot once) and switch any Android emulator (e.g., MuMu) to **DirectX** rendering mode.
3. Verify migration with `.\scripts\verify_gpu_offload.ps1` and record free NVIDIA VRAM before vs after.

## 4. Phase 3 — GPU & Baseline Benchmark
1. Run `python .\scripts\bench_gpu_tflops.py results_before.json`.
2. If the user already runs a local LLM server, run `python .\scripts\bench_llm_server.py http://127.0.0.1:8080 before`.

## 5. Phase 4 — Model Selection, Native Windows Build & Parameter Tuning
Follow `docs/models-and-tuning-guide.md` and `docs/windows-strata-build-guide.md`:
- Pick the matching CUDA arch (`86` for RTX 30xx, `89` for RTX 40xx, `120` for RTX 50xx).
- Apply the **2 mandatory Windows MSVC fixes** for `alesha-pro/Strata`:
  1. Rename `<windef.h>`-colliding local `far` → `far_ch` in `engine/src/program/generate.cpp`.
  2. Patch main-thread stack reserve to 16 MB via `editbin /STACK:16777216 build\strata.exe` (prevents `0xC00000FD` during 64-token CUDA Graph capture).
- Compile native CPU `strata-vision.exe` (`-DSTRATA_PORTABLE=OFF`) for 0-VRAM multimodal vision.
- Select the config template matching detected VRAM (`configs/strata-12gb-16gb-starter.json`, `configs/strata-24gb-256k-elastic.json`, or `configs/strata-24gb-512k-yarn-optimal.json`), substitute real local paths, start server, and run `scripts/bench_llm_server.py` + a real multimodal vision test.

## 6. Phase 5 — Optional GA102 Pre-Boot Tensor Core Unlock (RTX 3090 / 3090 Ti Only)
Only execute if the user explicitly requests it AND owns a GA102 RTX 3090 / 3090 Ti:
- Read `docs/rtx3090-tensor-core-unlock-notes.md`.
- Keep the monitor plugged into the RTX GPU (Route B) while desktop apps stay on the iGPU.
- Confirm Secure Boot is OFF and Fast Startup (`HiberbootEnabled`) is `0`.
- Follow upstream `Windows-GPU-UNLOCK` build + 2× cold-boot probe capture + 22/22 host replay test + USB staging workflow.
- Re-run `scripts/bench_gpu_tflops.py` and `scripts/bench_llm_server.py` post-unlock and present an apples-to-apples before/after table.
