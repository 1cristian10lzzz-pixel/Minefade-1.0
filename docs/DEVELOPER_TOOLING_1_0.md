# Minefade 1.0 — developer tooling

This tooling is for development/CI machines. It is not packaged into the Android APK.
The stable `main` branch is unchanged; integrate this branch through review after CI and device validation.

## Installed and enabled in this branch

| Tool | Role | Integration/status |
|---|---|---|
| cargo-nextest | Rust test runner | Installed and run in CI |
| cargo-deny | Rust licenses, advisories, sources and duplicate dependency policy | Installed and run in CI + `rust-core/deny.toml` |
| cargo-audit | RustSec vulnerability audit | Installed and run in CI |
| cargo-llvm-cov | Rust code coverage | Installed and run in CI; LCOV uploaded as artifact |
| cargo-fuzz | libFuzzer integration for Rust | Installed in CI; fuzz targets/runs are a follow-up |
| cargo-mutants | Rust mutation testing | Installed in CI; expensive mutation campaigns are a follow-up |
| cargo-machete | Detect unused Cargo dependencies | Installed and run in CI |
| Dependabot | Automated updates for GitHub Actions, Gradle and Cargo dependencies | Configured in `.github/dependabot.yml`; weekly PRs begin once this branch is merged |
| OSV-Scanner | Cross-ecosystem dependency vulnerability scanning | Installed and run in CI |
| actionlint | GitHub Actions workflow static validation | Installed and run in CI |
| Clippy | Rust static analysis | Installed and run in CI |
| rustfmt | Rust formatting validation | Installed and run in CI |
| pytest | Existing Python regression suite | Installed and run in CI |
| cppcheck | C++ static analysis | Installed and run in CI |
| clang-tidy | C++ static analysis toolchain | Installed in CI; targeted rollout recommended |
| clang-format | C++ formatting toolchain | Installed in CI; targeted rollout recommended |
| CodeQL | C++/Java-Kotlin/Python code scanning | Pull requests |
| Dependency Review | New dependency risk review | Pull requests |
| Android Lint | Android project diagnostics | CI report uploaded; currently non-blocking because the existing app has one `GestureBackNavigation` error and 92 warnings |
| Gradle Build Action | Gradle caching and setup | CI |
| Rust Cache | Cargo build cache | CI |

**Important:** GitHub Actions runners are temporary. “Installed in CI” means the tool is downloaded and used by the repository's checks; it does not mean the tool is installed on your personal computer or inside the APK.

## Android and renderer profiling tools

| Tool | Best use in Minefade | Requirement/status |
|---|---|---|
| RenderDoc | OpenGL ES frame capture, draw calls, textures and render state | Separate desktop client + supported Android device |
| Perfetto | CPU scheduling, frame timing, memory, native heap and system traces | Android device + desktop/browser trace viewer |
| Android Performance Analyzer (APA) | System CPU/GPU/memory/power analysis | Separate desktop tool; announced as open beta in May 2026 |
| Android GPU Inspector (AGI) | System profiling and GPU frame analysis | Separate desktop tool; frame capture has Vulkan-focused workflows |
| Arm Performance Studio / Streamline | Mali GPU counters, frame analysis and shader profiling | Separate desktop suite; Mali-specific counters depend on device |
| Snapdragon Profiler | Adreno/Qualcomm CPU, GPU, DSP, memory and power analysis | Separate desktop tool + supported Qualcomm device |
| Tracy Profiler | CPU/GPU zones, memory and frame timelines | Add client instrumentation after a measured baseline |
| Optick | Game-engine CPU profiling | Separate profiler; compare overhead/maintenance with Tracy before adding instrumentation |
| Simpleperf | Native CPU call stacks | Android NDK profiling |
| Android Studio Profiler | Java/Kotlin, memory, CPU and energy | Android Studio |
| Google Benchmark | Repeatable C++ microbenchmarks | Add benchmarks around measured hot paths |
| Jetpack Macrobenchmark | Startup and user journey benchmarks | Android instrumentation tests |
| UI Automator | UI/touch-flow automation | Android instrumentation tests |
| HWAddressSanitizer | Native memory error detection | Compatible ARM64 diagnostic builds/devices |
| ndk-stack | Symbolize native crash logs | NDK command-line utility |

## Additional tools found for Minefade

These are new candidates, beyond the first group. Their value depends on the graphics backend and target devices; they are not all installed automatically.

| Tool | Why it may help | Priority / condition |
|---|---|---|
| [apitrace](https://apitrace.github.io/) | Trace/replay OpenGL ES API calls and inspect framebuffers, textures and state | High: directly relevant to the current GLES renderer; validate Android capture workflow |
| [Samsung GPUWatch](https://developer.samsung.com/galaxy-gpuwatch) | On-device GPU activity overlay and counters | Medium: only for compatible Samsung Galaxy devices |
| [PVRTune](https://www.imaginationtech.com/developers/powervr-developer-tools/) | Real-time GPU counters and frame profiling | Medium: only for PowerVR GPUs |
| [Mali Offline Compiler](https://developer.arm.com/Tools%20and%20Software/Mali%20Offline%20Compiler) | Analyze shader cost and likely bottlenecks without a connected device | High when shader variants are established; Mali GPUs only |
| [NVIDIA Nsight Graphics](https://developer.nvidia.com/nsight-graphics) | Desktop graphics debugging, frame inspection and GPU profiling | Medium: useful for a future desktop renderer/test harness on supported NVIDIA hardware |
| [NVIDIA Nsight Systems](https://developer.nvidia.com/nsight-systems) | System-wide CPU/GPU timelines and synchronization bottlenecks | Medium: host-side profiling and supported target workflows |
| [Perfetto heapprofd](https://perfetto.dev/docs/data-sources/native-heap-profiler) | Native allocation call stacks to find C++ memory churn/leaks | High: Android 10+ and a debuggable/profileable build |
| [cargo-flamegraph](https://github.com/flamegraph-rs/flamegraph) | Rust CPU sampling and flamegraph visualization | High for profiling Rust core hot paths on a supported host |
| [cargo-bloat](https://github.com/RazrFalcon/cargo-bloat) | Identify functions/crates contributing to native binary size | Medium: useful for APK/native library size work |
| [cargo-machete](https://github.com/bnjbvr/cargo-machete) | Find unused Cargo dependencies | Medium: dependency cleanup |
| [cargo-semver-checks](https://github.com/obi1kenobi/cargo-semver-checks) | Detect accidental public API breaks in Rust crates | Low/medium: core is currently marked `publish = false` |
| [Miri](https://github.com/rust-lang/miri) | Detect undefined behavior in Rust code, especially unsafe code | High if unsafe Rust is introduced |
| [proptest](https://proptest-rs.github.io/proptest/) | Property-based tests for parsers, world data and serialization | High for untrusted model/mod/world formats |
| [Criterion.rs](https://bheisler.github.io/criterion.rs/book/) | Statistical Rust microbenchmarks | High once stable core benchmark targets are selected |
| [Kani](https://github.com/model-checking/kani) | Bounded verification of small safety-critical Rust functions | Experimental: use only on isolated pure logic |
| [SPIRV-Tools](https://github.com/KhronosGroup/SPIRV-Tools) | Validate, disassemble and optimize SPIR-V shaders | Defer until a Vulkan/SPIR-V shader path exists |
| [Vulkan SDK validation layers](https://github.com/KhronosGroup/Vulkan-ValidationLayers) | Catch Vulkan API misuse and synchronization errors | Defer until a Vulkan backend exists |

## Deliberately postponed — remind us to return to these

1. Install Android Performance Analyzer, Arm Performance Studio, Snapdragon Profiler and RenderDoc on a development computer, then capture traces on real devices with compatible GPUs.
2. Evaluate Samsung GPUWatch and PVRTune only when a Samsung/PowerVR test device is available.
3. Add Optick or Tracy instrumentation to the engine after collecting a baseline; do not add both blindly.
4. GFXReconstruct is Vulkan capture/replay and should wait until Minefade has a Vulkan backend. The current renderer uses OpenGL ES.
5. Add actual cargo-fuzz targets for the untrusted model/mod/archive parsers, then run scheduled fuzz campaigns.
6. Run cargo-mutants on selected Rust modules only after the normal test suite is stable; full mutation runs can be slow.
7. Fix the existing Android predictive-back lint finding in `MainActivity.java` and then review the remaining 92 warnings. The current CI keeps the report visible but non-blocking; it does not claim those findings are fixed.

## Renderer-specific rollout

1. Record a baseline with Perfetto, apitrace/RenderDoc and Simpleperf on representative low/mid/high Android GPUs.
2. Add profiler zones around chunk meshing, upload scheduling, transparent sorting and frame phases, behind a diagnostic build flag.
3. Benchmark chunk meshing, frustum culling, transparent sorting and atlas upload independently.
4. Test KTX texture variants behind an opt-in path; keep the RGBA fallback.
5. Prototype indexed chunk meshes and LOD using meshoptimizer; do not replace production drawing until image parity and memory/frame-time wins are measured.
6. Keep profilers, sanitizers and analysis tools out of the release APK.

## Notes

- Android Performance Analyzer was announced in May 2026 as an open beta. Availability and GPU capabilities depend on the workstation/device combination.
- RenderDoc/apitrace support graphics capture workflows, but Android device capture must be verified on the actual GLES driver.
- Android GPU Inspector supports system profiling across several mobile GPU vendors; frame capture workflows are Vulkan-oriented.
- HWASan requires compatible ARM64 diagnostic targets. It is not a universal replacement for all-device tests.
- No performance improvement is claimed until benchmark traces from real devices confirm it.
