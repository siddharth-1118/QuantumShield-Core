# QuantumShield-Core Benchmarks

Measured on Windows x64 (`gcc.exe (tdm64-1) 10.3.0 -std=c99 -O2`, Python 3.13.9 `ctypes` harness calling `c_core/vss_pqc.dll`).

Command:
```sh
python tests/benchmark.py
```

| Operation | Iters | Total | Latency | Throughput |
|---|---:|---:|---:|---:|
| ML-KEM-768 keygen | 500 | 61.8 ms | 0.124 ms/op | 8086.8 ops/s |
| ML-KEM-768 encaps | 500 | 67.0 ms | 0.134 ms/op | 7459.8 ops/s |
| ML-KEM-768 decaps | 500 | 78.0 ms | 0.156 ms/op | 6410.7 ops/s |
| ML-DSA-65 keygen | 100 | 40.2 ms | 0.402 ms/op | 2486.5 ops/s |
| ML-DSA-65 sign | 50 | 43.7 ms | 0.875 ms/op | 1143.0 ops/s |
| ML-DSA-65 verify | 100 | 35.0 ms | 0.350 ms/op | 2854.2 ops/s |
| PQ-AEAD encrypt (1 KB) | 1000 | 34.5 ms | 0.035 ms/op | 28978.0 ops/s |
| PQ-AEAD encrypt (1 MB) | 20 | 503.0 ms | 25.148 ms/op | 39.8 ops/s |

Notes:
- Pure ISO C99, zero assembly intrinsics, zero external crypto libraries.
- `ctypes` wrapper overhead is included in the measurements above.
- Pure-VSS ML-KEM-768 interop test (`tests/pqc_pure_test.vss`) completed SHA3-256 + full Pure-VSS ↔ C99 bidirectional ML-KEM-768 roundtrip in `721.234 ms`.
