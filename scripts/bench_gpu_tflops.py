"""Universal NVIDIA GPU Compute & Bandwidth Benchmark (VRAM D2D, PCIe, FP32, TF32, FP16, BF16).

Works on any NVIDIA CUDA GPU (RTX 30/40/50 series, workstation, datacenter).
Usage:
    python scripts/bench_gpu_tflops.py [optional_output.json]
"""
import json
import subprocess
import sys
import time
from datetime import datetime
import torch


def query_smi():
    try:
        return subprocess.check_output(
            [
                "nvidia-smi",
                "--query-gpu=name,driver_version,pcie.link.gen.current,pcie.link.width.current,"
                "clocks.current.graphics,clocks.current.memory,power.draw,power.limit,"
                "temperature.gpu,memory.used,memory.free",
                "--format=csv,noheader",
            ],
            text=True,
        ).strip()
    except Exception:
        return "nvidia-smi unavailable"


def bench_vram_d2d(dev):
    n_bytes = 1024 * 1024 * 1024  # 1 GiB each -> 2 GiB read+write
    a = torch.empty(n_bytes // 4, dtype=torch.float32, device=dev)
    b = torch.empty_like(a)
    a.fill_(1.0)
    for _ in range(5):
        b.copy_(a)
    torch.cuda.synchronize()
    t0 = time.perf_counter()
    iters = 40
    for _ in range(iters):
        b.copy_(a)
    torch.cuda.synchronize()
    dt = time.perf_counter() - t0
    gbps = (2.0 * n_bytes * iters) / dt / 1e9
    del a, b
    torch.cuda.empty_cache()
    return round(gbps, 2)


def bench_pcie(dev):
    pcie_bytes = 512 * 1024 * 1024
    cpu_pin = torch.empty(pcie_bytes // 4, dtype=torch.float32, pin_memory=True)
    gpu_buf = torch.empty(pcie_bytes // 4, dtype=torch.float32, device=dev)
    for _ in range(3):
        gpu_buf.copy_(cpu_pin, non_blocking=False)
    torch.cuda.synchronize()
    t0 = time.perf_counter()
    for _ in range(20):
        gpu_buf.copy_(cpu_pin, non_blocking=False)
    torch.cuda.synchronize()
    h2d = (pcie_bytes * 20) / (time.perf_counter() - t0) / 1e9
    t0 = time.perf_counter()
    for _ in range(20):
        cpu_pin.copy_(gpu_buf, non_blocking=False)
    torch.cuda.synchronize()
    d2h = (pcie_bytes * 20) / (time.perf_counter() - t0) / 1e9
    smi_active = query_smi()
    del cpu_pin, gpu_buf
    torch.cuda.empty_cache()
    return round(h2d, 2), round(d2h, 2), smi_active


def bench_gemm(dev, label, dtype, allow_tf32=False, fp16_red=False, n=8192, iters=30):
    torch.backends.cuda.matmul.allow_tf32 = allow_tf32
    torch.backends.cuda.matmul.allow_fp16_reduced_precision_reduction = fp16_red
    torch.backends.cuda.matmul.allow_bf16_reduced_precision_reduction = False
    x = torch.randn(n, n, dtype=dtype, device=dev)
    y = torch.randn(n, n, dtype=dtype, device=dev)
    for _ in range(6):
        z = torch.mm(x, y)
    torch.cuda.synchronize()
    t0 = time.perf_counter()
    for _ in range(iters):
        z = torch.mm(x, y)
    torch.cuda.synchronize()
    dt = time.perf_counter() - t0
    tflops = (2.0 * n * n * n * iters) / dt / 1e12
    smi_now = query_smi()
    del x, y, z
    torch.cuda.empty_cache()
    print(f"{label:28s}: {tflops:7.2f} TFLOPS | {smi_now}")
    return {"label": label, "tflops": round(tflops, 2), "smi": smi_now}


def main():
    assert torch.cuda.is_available(), "CUDA not available. Install PyTorch with CUDA support."
    dev = torch.device("cuda:0")
    props = torch.cuda.get_device_properties(0)
    print(f"=== GPU Benchmark @ {datetime.now().isoformat(timespec='seconds')} ===")
    print(f"Device: {props.name} | SM {props.major}.{props.minor} | SMs={props.multi_processor_count}")
    print("Idle SMI:", query_smi())

    d2d = bench_vram_d2d(dev)
    print(f"VRAM D2D Bandwidth          : {d2d:7.2f} GB/s")
    h2d, d2h, pcie_smi = bench_pcie(dev)
    print(f"PCIe Pinned H2D / D2H       : {h2d:6.2f} / {d2h:6.2f} GB/s | {pcie_smi}")

    gemm_results = [
        bench_gemm(dev, "FP32 (CUDA Core, no TF32)", torch.float32, allow_tf32=False, iters=15),
        bench_gemm(dev, "TF32 (Tensor Core)", torch.float32, allow_tf32=True, iters=30),
        bench_gemm(dev, "FP16 (FP32 accumulate)", torch.float16, allow_tf32=False, fp16_red=False, iters=40),
        bench_gemm(dev, "FP16 (FP16 accumulate)", torch.float16, allow_tf32=False, fp16_red=True, iters=60),
        bench_gemm(dev, "BF16 (FP32 accumulate)", torch.bfloat16, allow_tf32=False, iters=40),
    ]

    if len(sys.argv) > 1:
        out_path = sys.argv[1]
        payload = {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "device": props.name,
            "vram_d2d_gbps": d2d,
            "pcie_h2d_gbps": h2d,
            "pcie_d2h_gbps": d2h,
            "gemm": gemm_results,
        }
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        print("Saved JSON ->", out_path)


if __name__ == "__main__":
    main()
