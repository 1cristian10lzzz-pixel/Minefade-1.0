# Minefade 1.0 — developer tooling

This tooling is for development/CI machines. It is not packaged into the Android APK.
The stable `main` branch is unchanged; integrate this branch through review after CI and device validation.

## Integrated in this branch

| Tool | Role | Integration |
|---|---|---|
| cargo-nextest | Rust test runner | CI |
| cargo-deny | Rust licenses, advisories, sources and duplicate dependency policy | CI + `rust-core/deny.toml` |
| cargo-audit | RustSec vulnerability audit | CI |
| Clippy | Rust static analysis | CI |
| rustfmt | Rust formatting validation | CI |
| pytest | Existing Python regression suite | CI |
| cppcheck | C++ static analysis | CI |
| clang-tidy | C++ static analysis toolchain | Installed in CI; targeted rollout recommended |
| clang-format | C++ formatting toolchain | Installed in CI; targeted rollout recommended |
| CodeQL | C++/Java-Kotlin/Python code scanning | Pull requests |
| Dependency Review | New dependency risk review | Pull requests |
| Android Lint | Android project diagnostics | CI |
| Gradle Build Action | Gradle caching and setup | CI |
| Rust Cache | Cargo build cache | CI |

## Additional renderer and performance tools to use

| Tool | Best use in Minefade | How to use |
|---|---|---|
| RenderDoc | OpenGL ES frame capture, draw calls, textures and state | Desktop capture client + supported Android device |
| Perfetto | CPU scheduling, frame timing, memory and system traces | Instrument app and inspect traces |
| Android Performance Analyzer (APA) | System CPU/GPU/memory/power analysis | Separate desktop tool; currently open beta |
| Android GPU Inspector (AGI) | GPU/system profiling; frame capture is Vulkan-oriented | Optional device-dependent profiler |
| Arm Performance Studio / Streamline | Mali GPU counters and frame analysis | Optional for ARM Mali devices |
| Snapdragon Profiler | Adreno/Qualcomm GPU analysis | Optional for supported Qualcomm devices |
| Tracy Profiler | CPU/GPU zones, memory and frame timelines | Add client instrumentation only after measured baseline |
| Simpleperf | Native CPU call stacks | Android NDK profiling |
| Android Studio Profiler | Java/Kotlin, memory, CPU and energy | Android Studio |
| Google Benchmark | Repeatable C++ microbenchmarks | Add benchmarks around measured hot paths |
| Jetpack Macrobenchmark | Startup and user journey benchmarks | Android instrumentation tests |
| UI Automator | UI/touch-flow automation | Android instrumentation tests |
| HWASan | Native memory error detection | ARM64-compatible diagnostic builds/devices |
| ndk-stack | Symbolize native crash logs | NDK command-line utility |

## Further candidates (not enabled automatically)

- **GFXReconstruct**: Vulkan capture/replay. Not useful to the current GLES renderer until a Vulkan backend exists.
- **apitrace / GAPID**: graphics API tracing options; validate GLES support and device compatibility before adoption.
- **Optick**: another game-oriented CPU profiler; compare overhead and maintenance against Tracy before choosing one.
- **GameBench**: device-level performance measurement; commercial/service terms may apply.
- **Mali Offline Compiler**: shader analysis for Mali GPUs; use only when shader variants and target GPU are known.
- **KTX-Software**: texture container/transcoding toolkit. Do not replace the current RGBA atlas until a tested GLES3 ETC2/ASTC fallback pipeline exists.
- **meshoptimizer**: mesh simplification/LOD and index/cache optimization. The current renderer uploads non-indexed vertex arrays; first prototype indexed meshes and verify identical output.
- **GoogleTest / Catch2**: C++ unit test frameworks. The repository already has native smoke tests; choose one only after mapping current test coverage.
- **Criterion.rs**: Rust microbenchmarks; add when stable benchmark targets are identified.
- **cargo-llvm-cov**: Rust coverage reports.
- **cargo-fuzz**: fuzz parsers and untrusted content formats in isolated host builds.
- **cargo-mutants**: mutation testing for critical Rust logic.
- **OSV-Scanner**: cross-ecosystem dependency vulnerability scanning; complement CodeQL and RustSec.
- **Dependabot**: automated dependency update PRs; enable repository settings after reviewing update grouping and CI load.
- **actionlint / zizmor**: GitHub Actions workflow validation and security linting.

## Renderer-specific rollout

1. Record a baseline with Perfetto, Simpleperf and RenderDoc on representative low/mid/high Android GPUs.
2. Add Tracy zones around chunk meshing, upload scheduling, transparent sorting and frame phases. Keep profiling behind a diagnostic build flag.
3. Benchmark chunk meshing, frustum culling, transparent sorting and atlas upload independently.
4. Test KTX texture variants behind an opt-in path; keep RGBA fallback.
5. Prototype indexed chunk meshes and LOD using meshoptimizer; do not replace production drawing until image parity and memory/frame-time wins are measured.
6. Keep RenderDoc, profilers, sanitizers and analysis tools out of the release APK.

## Notes

- Android Performance Analyzer was announced in May 2026 as an open beta. Its availability and GPU capabilities depend on the workstation/device combination.
- RenderDoc supports Android OpenGL ES and Vulkan capture; AGI frame capture is focused on Vulkan.
- HWASan requires compatible ARM64 diagnostic targets. It is not a universal replacement for all-device tests.
- No performance improvement is claimed until benchmark traces from real devices confirm it.
