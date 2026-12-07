# Windows Native Build Guide for `alesha-pro/Strata` & CPU `strata-vision`

This guide documents the **exact MSVC + CUDA + Ninja build steps** and the **two Windows-specific fixes** required to compile and run `alesha-pro/Strata` cleanly on Windows 10/11 (works for any CUDA architecture: `86` for RTX 30xx, `89` for RTX 40xx, `120` for RTX 50xx).

---

## 1. Prerequisites

- **Visual Studio 2022 Build Tools** (Desktop development with C++ workload, MSVC v143)
- **NVIDIA CUDA Toolkit** (12.6+ or 13.x; make sure `nvcc`, `nvvm`, `crt`, `cublas`, `cudart` are installed)
- **CMake 3.28+** & **Ninja** (`winget install Kitware.CMake Ninja-build.Ninja`)
- **Python 3.11+** (for `serve.server`)

---

## 2. Windows Fix #1: `<windef.h>` `far` Macro Collision in `generate.cpp`

On Windows, `<windows.h>` / `<minwindef.h>` defines `#define far` (an empty legacy 16-bit pointer macro).
In `engine/src/program/generate.cpp` (around line 21998), a local vector named `far` triggers `error C2760: syntax error: unexpected token '.'`.

**Fix**: Rename the local variable `far` → `far_ch`:

```cpp
// Before:
std::vector<strata::core::VmmChunk> far;
strata::core::qsa_kv_elastic_tail(lo, [&](strata::core::VmmChunk h) { far.push_back(h); });
size_t next = 0;
skvl.n_kv = (int64_t) want_ch;
mapped = far.size() >= want_ch && skvl.r.reserve((uint64_t) want_ch * G) &&
         skvl.r.map_range(0, skvl.r.chunks(), [&] {
             return next < want_ch ? far[next++] : (strata::core::VmmChunk) 0;
         });

// After:
std::vector<strata::core::VmmChunk> far_ch;
strata::core::qsa_kv_elastic_tail(lo, [&](strata::core::VmmChunk h) { far_ch.push_back(h); });
size_t next = 0;
skvl.n_kv = (int64_t) want_ch;
mapped = far_ch.size() >= want_ch && skvl.r.reserve((uint64_t) want_ch * G) &&
         skvl.r.map_range(0, skvl.r.chunks(), [&] {
             return next < want_ch ? far_ch[next++] : (strata::core::VmmChunk) 0;
         });
```

---

## 3. Configure & Compile (`strata.exe` + Native CPU `strata-vision.exe`)

Save as `build_strata.cmd` (replace `CMAKE_CUDA_ARCHITECTURES=86` with `89` for RTX 40xx or `120` for RTX 50xx):

```bat
@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat"
set "PATH=C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v13.5\bin;%PATH%"

REM 1. Build Strata CUDA engine (q4_lite + 64-token verify window for DFlash 2)
cmake -S engine -B build -G Ninja ^
  -DCMAKE_BUILD_TYPE=Release ^
  -DSTRATA_ENABLE_CUDA=ON ^
  -DCMAKE_CUDA_ARCHITECTURES=86 ^
  -DSTRATA_GEOMETRY=q4_lite ^
  -DSTRATA_WINDOW_MAX_T=64
if errorlevel 1 exit /b %errorlevel%
cmake --build build --target strata -j
if errorlevel 1 exit /b %errorlevel%

REM 2. Build native CPU vision encoder (0 MiB GPU VRAM; uses AVX2 / AVX-512 of your CPU)
cmake -S terminal/tools/vision -B build-vision -G Ninja ^
  -DCMAKE_BUILD_TYPE=Release ^
  -DSTRATA_PORTABLE=OFF
if errorlevel 1 exit /b %errorlevel%
cmake --build build-vision --target strata-vision -j
```

---

## 4. Windows Fix #2: `0xC00000FD` Stack Overflow During 64-Token CUDA Graph Capture

Linux defaults to an **8 MB** main-thread stack (`ulimit -s`), whereas MSVC links executables with a tiny **1 MB** stack by default.
When `STRATA_WINDOW_MAX_T=64` captures the verify CUDA graphs at startup, Windows exits with `0xC00000FD` (stack overflow).

**Instant 1-second fix (no relink needed)** from a VS Developer Command Prompt:

```bat
editbin /STACK:16777216 build\strata.exe
```

Verify with `dumpbin /headers build\strata.exe | findstr /i stack` → should show `1000000 size of stack reserve` (16 MB).

---

## 5. Bonus Tips for Windows Deployment

- **Reusing an existing unsplit GGUF for `--ple-gguf`**: Always also pass `--native-dense-gguf <trunk40.gguf>` so Strata does not scan dense layers twice and throw `duplicate tensor blk.0.ffn_down_shexp.weight`.
- **Save 11.5 GB RAM**: Use `--ple-io direct` (NVMe unbuffered reads + bounded row cache) instead of `--ple-io ram` unless you have 64GB+ RAM to spare.
- **512K Context Coherence**: Whenever `--max-context 524288` exceeds the model's native 262,144 trained length, pass `--rope-scaling yarn --rope-scale 2`.
- **Single-GPU sm_86 Env Vars**: Set `STRATA_GDN_SPLIT=16` and `STRATA_MOE_SH9=0` before starting `serve.server`.
