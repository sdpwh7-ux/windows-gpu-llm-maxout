# Non-Invasive Pre-Boot Tensor Core Unlock Notes (RTX 3090 / 3090 Ti GA102)

> **Scope & Safety Notice**:
> - This section applies **only** to NVIDIA GA102 consumer cards (RTX 3090 / RTX 3090 Ti) where FP16/BF16/TF32 FP32-accumulate Tensor Core throughput is throttled at the hardware selector level compared to workstation GA102 silicon (RTX A6000 / A40).
> - **This repository does NOT redistribute any NVIDIA firmware or unlock binaries.** Follow the upstream open-source UEFI pre-boot project (`Windows-GPU-UNLOCK` / `Zagitta/gpu-unlock`) to build your card's exact profile from your own cold-boot hardware captures.
> - **Zero VBIOS flashing**: The unlock runs strictly from an isolated FAT32 USB stick at UEFI pre-boot before Windows boots and resets cleanly on full power-off. Unplugging the USB stick immediately restores 100% stock behavior.

---

## 1. Key Compatibility Rule: Route B Display + iGPU Offload

Many GA102 pre-boot unlock tools enforce a **single-RTX physical GOP safety gate** (`gops == 1`): the RTX 3090 / 3090 Ti must own the sole physical display output during UEFI boot.

- If you plug your monitor into the motherboard iGPU port (Route A), the pre-boot GOP gate may refuse to arm.
- **Recommended Solution (Route B + `offload_desktop_to_igpu.ps1`)**:
  1. Keep your monitor plugged directly into the RTX 3090 / 3090 Ti.
  2. Enable your CPU's integrated GPU (AMD Radeon iGPU or Intel UHD/Arc) in BIOS (`iGPU Multi-Monitor = Enabled`).
  3. Run `scripts/offload_desktop_to_igpu.ps1` to pin browsers, Electron/IDE apps, office/chat apps, remote desktop tools, and Android emulators to the iGPU (`GpuPreference=1;`).
  4. Result: Your RTX 3090 Ti still passes the single-GOP UEFI gate **and** frees **~22.1 GiB** of clean VRAM at Windows idle!

---

## 2. Measured Hardware Verification (RTX 3090 Ti 24GB, Windows 11)

Measured with `scripts/bench_gpu_tflops.py` (PyTorch CUDA, 8192×8192 GEMM) before and after cold-booting from the dedicated FAT32 USB stick (`SS0: 0x25021104 -> 0x88888888`, `SS1: 0x3 -> 0x8`, `PCIe FLR=1`, `FINAL status=0 clean=1`):

| Metric | Stock (Before) | Unlocked (After) | Gain |
|---|---:|---:|---:|
| **TF32 (Tensor Core)** | `38.68 TFLOPS` | **`66.84 TFLOPS`** | **+72.8%** |
| **FP16 (FP32 accumulate)** | `78.04 TFLOPS` | **`128.53 TFLOPS`** | **+64.7%** |
| **BF16 (FP32 accumulate)** | `79.09 TFLOPS` | **`131.10 TFLOPS`** | **+65.8%** |
| Load Temp / Power | `44.3°C` / `473.7 W` | **`54.3°C` / `433.5 W`** | Safe thermal envelope |

---

## 3. Practical Notes

- **Warm reboots & Sleep** preserve the unlocked selector state; a **full power-off (cold shutdown)** clears it until the next cold-boot through the USB stick.
- **Other GPU workloads benefit even more than LLM decode**: LLM long-context prefill (`+19%` to `+60%` with fused chunks), speculative verification (DFlash 2), PyTorch training / LoRA fine-tuning, Diffusion (Flux/SDXL/Wan), Whisper, OCR, and TensorRT workloads all directly scale with the unlocked FP16/BF16/TF32 Tensor Core throughput.
