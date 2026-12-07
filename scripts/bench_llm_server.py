"""Universal Local LLM Benchmark (OpenAI-compatible /v1/chat/completions).

Works with Strata, llama.cpp server, vLLM, SGLang, LM Studio, Ollama, etc.
Measures Decode speed (tok/s), Prefill speed (5.5K & 21K), speculative draft acceptance,
and live NVIDIA GPU VRAM / Power / Temp telemetry.

Usage:
    python scripts/bench_llm_server.py [base_url] [tag] [--include-21k]
    python scripts/bench_llm_server.py http://127.0.0.1:8080 my_run --include-21k
"""
import json
import subprocess
import sys
import time
import urllib.request


def get_smi():
    try:
        return subprocess.check_output(
            [
                "nvidia-smi",
                "--query-gpu=memory.used,memory.free,power.draw,temperature.gpu,utilization.gpu,clocks.current.graphics",
                "--format=csv,noheader",
            ],
            text=True,
        ).strip()
    except Exception:
        return "nvidia-smi unavailable"


def detect_model(base_url):
    try:
        with urllib.request.urlopen(f"{base_url}/v1/models", timeout=10) as r:
            obj = json.loads(r.read().decode("utf-8"))
            data = obj.get("data") or []
            if data and isinstance(data[0], dict) and data[0].get("id"):
                return data[0]["id"]
    except Exception:
        pass
    return "local-model"


def chat_call(base_url, model_id, prompt, max_tokens=512, reasoning_effort=None):
    payload = {
        "model": model_id,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
        "top_p": 0.95,
        "max_tokens": max_tokens,
        "stream": False,
    }
    if reasoning_effort is not None:
        payload["reasoning_effort"] = reasoning_effort
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url}/v1/chat/completions",
        data=data,
        headers={"Content-Type": "application/json"},
    )
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=300) as resp:
        raw = resp.read().decode("utf-8")
    dt = time.perf_counter() - t0
    obj = json.loads(raw)
    timings = obj.get("timings", {})
    usage = obj.get("usage", {})
    msg = obj["choices"][0]["message"]
    content = msg.get("content") or ""
    reasoning = msg.get("reasoning_content") or ""
    comp_tok = usage.get("completion_tokens") or 0
    pred_tps = timings.get("predicted_per_second") or (comp_tok / dt if dt > 0 else 0.0)
    return {
        "wall_s": round(dt, 2),
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": comp_tok,
        "prompt_per_second": round(timings.get("prompt_per_second", 0.0), 1),
        "predicted_per_second": round(pred_tps, 1),
        "prompt_ms": round(timings.get("prompt_ms", 0.0), 1),
        "predicted_ms": round(timings.get("predicted_ms", 0.0), 1),
        "draft_n": timings.get("draft_n"),
        "draft_n_accepted": timings.get("draft_n_accepted"),
        "smi": get_smi(),
        "preview": (content or reasoning)[:120].replace("\n", " "),
    }


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    include_21k = "--include-21k" in sys.argv[1:]
    base_url = (args[0] if len(args) > 0 else "http://127.0.0.1:8080").rstrip("/")
    tag = args[1] if len(args) > 1 else "bench"
    model_id = detect_model(base_url)

    print(f"=== LLM Benchmark [{tag}] -> {base_url} (model={model_id}) ===", flush=True)
    print(f"Pre SMI: {get_smi()}", flush=True)

    # Warmup
    _ = chat_call(base_url, model_id, "Reply OK.", max_tokens=16, reasoning_effort="off")

    # 1. Coding decode
    r_code = chat_call(
        base_url,
        model_id,
        "Write a thread-safe O(1) LRU Cache in Python with complete type annotations and brief complexity analysis.",
        max_tokens=512,
        reasoning_effort="off",
    )
    print("SHORT_CODE_OFF :", json.dumps(r_code, ensure_ascii=False), flush=True)

    # 2. Math reasoning
    r_math = chat_call(
        base_url,
        model_id,
        "100 lamps numbered 1..100 start OFF. In round k (k=1..100), toggle every lamp divisible by k. How many stay ON? Give a concise proof.",
        max_tokens=768,
        reasoning_effort="high",
    )
    print("MATH_HIGH      :", json.dumps(r_math, ensure_ascii=False), flush=True)

    # 3. ~5.5K long-context prefill
    filler = (
        "System audit record: Single-GPU local LLM node running high-throughput quantized MoE inference with resident expert caching. "
        "Key metrics monitored: VRAM fragmentation, NVMe direct I/O latency, PCIe Gen4 bandwidth, KV cache precision, and iGPU desktop isolation.\n"
    ) * 110
    r_5k = chat_call(
        base_url,
        model_id,
        filler + "\nSummarize the core focus of these repeated audit records in 3 bullet points.",
        max_tokens=256,
        reasoning_effort="off",
    )
    print("LONG_PREFILL   :", json.dumps(r_5k, ensure_ascii=False), flush=True)

    # 4. Optional ~21K sustained long-context prefill
    if include_21k:
        filler_21k = (
            "Node hardware telemetry log: high-bandwidth local inference stack with resident experts, speculative verification, and zero-VRAM CPU vision.\n"
        ) * 750
        r_21k = chat_call(
            base_url,
            model_id,
            filler_21k + "\nIn one sentence, summarize what this telemetry log describes.",
            max_tokens=128,
            reasoning_effort="off",
        )
        print("21K_PREFILL    :", json.dumps(r_21k, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
