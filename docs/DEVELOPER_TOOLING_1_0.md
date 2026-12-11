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
| cargo-flamegraph | CPU flamegraph profiler for Rust/native host workloads | Installed in CI; actual sampling requires supported host perf permissions |
| cargo-bloat | Find large Rust functions/crates in binaries | Installed in CI; use on release artifacts when a baseline is defined |
| cargo-semver-checks | Detect Rust public API compatibility breaks | Installed in CI; execution deferred because `minefade-core` is `publish = false` |
| samply | Interactive sampling profiler with Firefox Profiler UI | Installed in CI; actual profiling requires a representative executable/device |
| Dependabot | Automated updates for GitHub Actions, Gradle and Cargo dependencies | Configured in `.github/dependabot.yml`; weekly PRs begin once this branch is merged |
| OSV-Scanner | Cross-ecosystem dependency vulnerability scanning | Installed and run in CI |
| actionlint | GitHub Actions workflow static validation | Installed and run in CI |
| Clippy | Rust static analysis | Installed and run in CI |
| rustfmt | Rust formatting validation | Installed and run in CI |
| pytest | Existing Python regression suite | Installed and run in CI |
| cppcheck | C++ static analysis | Installed and run in CI |
| apitrace | Graphics API trace/replay inspection | Installed in CI as a host utility; Android GLES capture must be validated on a real device |
| heaptrack | Native heap allocation profiling | Installed in CI as a host utility; use with a desktop/native harness |
| Perfetto Trace Processor | Query and analyze Perfetto trace files | Downloaded and smoke-tested in CI |
| Perfetto heap_profile | Capture native heap allocation call stacks | Downloaded and smoke-tested in CI; device profiling requires Android 10+ and a profileable/debuggable app |
| clang-tidy | C++ static analysis toolchain | Installed in CI; targeted rollout recommended |
| clang-format | C++ formatting toolchain | Installed in CI; targeted rollout recommended |
| CodeQL | C++/Java-Kotlin/Python code scanning | Pull requests |
| Dependency Review | New dependency risk review | Pull requests |
| Android Lint | Android project diagnostics | CI report uploaded; currently non-blocking because the existing app has one `GestureBackNavigation` error and 92 warnings |
| Gradle Build Action | Gradle caching and setup | CI |
| Rust Cache | Cargo build cache | CI |
| Miri | Execute Rust tests under an interpreter to detect undefined behavior in unsafe code | Nightly CI job |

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

These are additional candidates beyond the first group. Some are now installed in CI (see the table above); hardware/desktop and future-backend tools remain documented rather than falsely marked as installed.

| Tool | Why it may help | Priority / condition |
|---|---|---|
| [apitrace](https://apitrace.github.io/) | Trace/replay OpenGL ES API calls and inspect framebuffers, textures and state | High: directly relevant to the current GLES renderer; validate Android capture workflow |
| [Samsung GPUWatch](https://developer.samsung.com/galaxy-gpuwatch) | On-device GPU activity overlay and counters | Medium: only for compatible Samsung Galaxy devices |
| [PVRTune](https://www.imaginationtech.com/developers/powervr-developer-tools/) | Real-time GPU counters and frame profiling | Medium: only for PowerVR GPUs |
| [Mali Offline Compiler](https://developer.arm.com/Tools%20and%20Software/Mali%20Offline%20Compiler) | Analyze shader cost and likely bottlenecks without a connected device | High when shader variants are established; Mali GPUs only |
| [NVIDIA Nsight Graphics](https://developer.nvidia.com/nsight-graphics) | Desktop graphics debugging, frame inspection and GPU profiling | Medium: useful for a future desktop renderer/test harness on supported NVIDIA hardware |
| [NVIDIA Nsight Systems](https://developer.nvidia.com/nsight-systems) | System-wide CPU/GPU timelines and synchronization bottlenecks | Medium: host-side profiling and supported target workflows |
| [Perfetto heapprofd](https://perfetto.dev/docs/data-sources/native-heap-profiler) | Native allocation call stacks to find C++ memory churn/leaks | High: Android 10+ and a debuggable/profileable build |
| [cargo-flamegraph](https://github.com/flamegraph-rs/flamegraph) | Rust CPU sampling and flamegraph visualization | Installed in CI; capture needs perf permissions and a host benchmark |
| [cargo-bloat](https://github.com/RazrFalcon/cargo-bloat) | Identify functions/crates contributing to native binary size | Installed in CI; run on release artifacts once size baselines exist |
| [cargo-machete](https://github.com/bnjbvr/cargo-machete) | Find unused Cargo dependencies | Medium: dependency cleanup |
| [cargo-semver-checks](https://github.com/obi1kenobi/cargo-semver-checks) | Detect accidental public API breaks in Rust crates | Installed in CI; checks deferred because core is `publish = false` |
| [Miri](https://github.com/rust-lang/miri) | Detect undefined behavior in Rust code, especially unsafe code | Installed and runs the Rust tests in a separate nightly CI job |
| [proptest](https://proptest-rs.github.io/proptest/) | Property-based tests for parsers, world data and serialization | High for untrusted model/mod/world formats |
| [Criterion.rs](https://bheisler.github.io/criterion.rs/book/) | Statistical Rust microbenchmarks | High once stable core benchmark targets are selected |
| [Kani](https://github.com/model-checking/kani) | Bounded verification of small safety-critical Rust functions | Experimental: use only on isolated pure logic |
| [SPIRV-Tools](https://github.com/KhronosGroup/SPIRV-Tools) | Validate, disassemble and optimize SPIR-V shaders | Defer until a Vulkan/SPIR-V shader path exists |
| [samply](https://github.com/mstange/samply) | Interactive sampling profiler with Firefox Profiler visualization | Installed in CI; use for host-side Rust/C++ workloads |
| [Google Bloaty](https://github.com/google/bloaty) | Attribute binary size by symbols, sections and compile units; compare size regressions | High for APK `.so` size investigations; separate native toolchain build |
| [LLVM MCA](https://llvm.org/docs/CommandGuide/llvm-mca.html) | Estimate throughput and resource pressure of machine code for selected CPU targets | Medium: analyze hot native functions after profiling identifies them |
| [UBSan](https://clang.llvm.org/docs/UndefinedBehaviorSanitizer.html) | Catch undefined behavior such as invalid shifts, misaligned pointers and signed overflow | High: supported on Android; add a diagnostic CMake build variant |
| [Valgrind](https://valgrind.org/) | Detect memory errors and leaks in compatible host-native test binaries | Medium: desktop harness only; not a replacement for Android HWASan |
| [heaptrack](https://github.com/KDE/heaptrack) | Attribute native heap allocations to call stacks | Installed in CI as a host utility; profile a native harness locally |
| [Perfetto Trace Processor](https://perfetto.dev/docs/analysis/trace-processor) | Run SQL queries over Android/system performance traces | Installed and smoke-tested in CI |
| [apitrace](https://apitrace.github.io/) | Capture and inspect graphics API calls and resource state | Installed as a host utility; verify GLES-on-Android capture before relying on it |
| [VkConfig](https://www.lunarg.com/products/vulkan-configurator/) | Configure and order Vulkan validation layers | Defer until a Vulkan backend exists |
| [Kani](https://github.com/model-checking/kani) | Model-check small Rust functions and prove bounded safety properties | Experimental; apply only to isolated pure logic, not yet installed |
| [Mali Offline Compiler](https://developer.arm.com/Tools%20and%20Software/Mali%20Offline%20Compiler) | Estimate shader instruction/cycle costs for specific Mali GPUs | Separate Arm Performance Studio download; requires target GPU generation |
| [Vulkan SDK validation layers](https://github.com/KhronosGroup/Vulkan-ValidationLayers) | Catch Vulkan API misuse and synchronization errors | Defer until a Vulkan backend exists |

## Deliberately postponed — remind us to return to these

1. Install Android Performance Analyzer, Arm Performance Studio, Snapdragon Profiler and RenderDoc on a development computer, then capture traces on real devices with compatible GPUs. APA Frame Profiler currently targets Vulkan; Minefade's GLES renderer should use Perfetto/AGI system traces and RenderDoc/Arm Graphics Analyzer for GLES frame capture.
2. Evaluate Samsung GPUWatch and PVRTune only when a Samsung/PowerVR test device is available.
3. Add Optick or Tracy instrumentation to the engine after collecting a baseline; do not add both blindly.
4. GFXReconstruct is Vulkan capture/replay and should wait until Minefade has a Vulkan backend. The current renderer uses OpenGL ES.
5. Add actual cargo-fuzz targets for the untrusted model/mod/archive parsers, then run scheduled fuzz campaigns.
6. Run cargo-mutants on selected Rust modules only after the normal test suite is stable; full mutation runs can be slow.
7. Fix the existing Android predictive-back lint finding in `MainActivity.java` and then review the remaining 92 warnings. The current CI keeps the report visible but non-blocking; it does not claim those findings are fixed.
8. Add UBSan to a dedicated native diagnostic build, and run host memory tools (Valgrind/heaptrack) only against a desktop-compatible native test harness.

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
