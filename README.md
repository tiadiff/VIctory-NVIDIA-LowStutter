# VIctory-NVIDIA-LowStutter

[![Release](https://img.shields.io/github/v/release/tiadiff/VIctory-NVIDIA-LowStutter?label=release)](https://github.com/tiadiff/VIctory-NVIDIA-LowStutter/releases/latest)
[![Fork CI](https://github.com/tiadiff/VIctory-NVIDIA-LowStutter/actions/workflows/fork-ci.yml/badge.svg)](https://github.com/tiadiff/VIctory-NVIDIA-LowStutter/actions/workflows/fork-ci.yml)<br>
[![Upstream Base](https://img.shields.io/badge/upstream-VIctory--NVIDIA%20v2026.11.27.8-76b900)](https://github.com/trustno1-coder/VIctory-NVIDIA)
[![Platform](https://img.shields.io/badge/platform-Windows%20x64%20D3D12-0078d4)](#quick-start)
[![License](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)

Low-stutter, FPS-focused fork of [trustno1-coder/VIctory-NVIDIA](https://github.com/trustno1-coder/VIctory-NVIDIA) (built on [foxhound](https://github.com/readmet3xt-lab/foxhound) and [Marvisak/VIctory](https://github.com/Marvisak/VIctory)) — an open-source Xbox Series X|S (Scarlett / GDK) compatibility layer and GFX10-to-DXIL shader recompiler for Windows Direct3D 12, tuned for **NVIDIA RTX** GPUs (tested on RTX 4070 12 GB / 32 GB RAM) with **DLSS Super Resolution**, **DLSS Frame Generation (2x–6x)**, and **AMD FSR 3 Frame Generation (2x)** fallback.

Tracked continuously on **`VIctory-NVIDIA v2026.11.27.8`** (`64d4931`). Every optimization lives as a small, self-contained commit on top of `upstream/main` so upstream fixes rebase cleanly with zero drift.

> **Asset policy:** This repository and its releases contain **no game files, game code, decrypted assets, or third-party vendor DLLs**. You must supply your own legally obtained console dump (`game_scarlett_master.exe` and its data, e.g. Xbox Series build v1.0.2.1). See [docs/asset-policy.md](docs/asset-policy.md).

---

## 6-Mode Launcher (`PLAY_FRAMEGEN.cmd`)

Launch via [`PLAY_FRAMEGEN.cmd`](PLAY_FRAMEGEN.cmd) (or `PLAY_FRAMEGEN.cmd 1`..`6`, plus `check`) to verify save backups (SHA-256), download NVIDIA DLSS once, tune CPU pools, and start the game in **6 preset configurations** (DLSS Frame Gen uses 2x on RTX 40 and 4x automatically on RTX 50):

1. **Series X 1440p + DLSS Quality + Frame Gen**
   > <sub>*(best balance / recommended — sharp 2560x1440 picture with 2x/4x Frame Gen and 20% VRAM headroom reserved for FG)*</sub>
2. **Series X 1440p + DLSS Quality, no Frame Gen**
   > <sub>*(slowest FPS, most stable — native rendered frames only, no active FG interpolation artifacts, lower active VRAM pressure and fewest timing glitches)*</sub>
3. **Series S + DLSS Quality + Frame Gen**
   > <sub>*(lightest VRAM usage, softer picture — 1280x720 internal render; good for 8–12 GB GPUs when 1440p stutters, though Series S has slightly more console-profile compromises than Series X)*</sub>
4. **Series X 1440p + DLSS Performance + Frame Gen**
   > <sub>*(faster Series X GPU rendering — keeps 1440p Series X stability while trading sharpness/shimmer for extra frame rate without aggressive priority overrides)*</sub>
5. **EXTREME Series S: DLSS Performance + Frame Gen + big pools + High priority**
   > <sub>*(fastest overall FPS, lowest sharpness & higher quirk/instability risk — 720p Series S + Performance DLSS + FG + Windows `High` process priority + heavier pools (`12` land / `4` pipeline workers on 24+ CPU threads), increasing upscaler/FG artifacts and background Windows/shader thread contention)*</sub>
6. **EXTREME Series X: 1440p DLSS Performance + Frame Gen + big pools + High priority**
   > <sub>*(fastest Series X mode, least stable / highest VRAM & crash risk — pushes 1440p Series X, 1.5–2 GB active FG overhead, `High` CPU priority, and big pools together, making VRAM exhaustion, frame-pacing hitches, or system freezes most likely on 8–12 GB GPUs or 32 GB RAM)*</sub>

---

## Milestones & Implemented Progress

### Completed
- ✅ **Upstream-syncable architecture**
  > <sub>*(clean linear commit stack rebased directly on `trustno1-coder/VIctory-NVIDIA v2026.11.27.8` (`64d4931`) with zero conflicts across upstream updates — 44-file upstream release rebased cleanly)*</sub>
- ✅ **`u64` bitset dynamic descriptor allocator (`crates/victory-gpu/src/descriptor/host.rs`)**
  > <sub>*(replaced `Vec<bool>` byte-by-byte scanning in `HostHeap::dynamic` with `DynamicBits`: 32 KiB L1-resident for 262k slots, 64-slot word scans via `trailing_zeros` / `trailing_ones`, word-masked range set/clear and `count_ones()` release accounting; verified against randomized reference ring-search tests and 51/51 `descriptor::host` tests)*</sub>
- ✅ **Dense bucketed `HeapRanges` & trimmed `heap_buffer_pass` (`crates/victory-gpu/src/draw.rs`)**
  > <sub>*(packed active buffer-view ranges densely into 16 `slot % HEAP_ROUND` buckets (`O(bucket)` `forget_part`, zero empty-slot scans over ~737k–1M heap slots; 0.41 ms over 72k active views spread across 720k slots); moved `GetDeviceRemovedReason()` COM queries out of the per-chunk `each_view` loop, pre-sized `spans`, consumed `spans.into_values()` directly (eliminating ~4,400 redundant `Arc<Shadow>` clones/frame), and skipped unused `next_unwatched` `HashMap` allocations when `VICTORY_UNWATCHED_FRAMES <= 1`)*</sub>
- ✅ **Single-wait slow pipeline budgeting (`crates/victory-gpu/src/pipeline/make.rs`)**
  > <sub>*(stopped slow non-screen pipelines compiling in the background from repeating 500 ms frame stalls across consecutive frames (`VICTORY_PIPELINE_WAIT_ONCE=1` by default) while keeping full budgets for screen and bake passes)*</sub>
- ✅ **Hot-path allocation cleanup in submission & landing (`shadow.rs`, `host/send.rs`, `host.rs`)**
  > <sub>*(reused a `thread_local!` scratch buffer in `relay_merge` to eliminate per-64-KiB `title.clone()` heap allocations, merged `send::take` dirty-range classification into a single pass over up to 80k runs/frame, and replaced the 2-element heap `Vec` in `refresh_front` with a stack `[u64; 2]`)*</sub>
- ✅ **Console table-offset waterfall prover by shape (`crates/victory-shader/src/resource.rs`)**
  > <sub>*(added `Tracer::waterfall_shape` fallback to prove single-block `s_cbranch_execnz` read-only table-offset waterfalls directly from their SSA/machine shape where `Structured` cannot track outer `EXEC` masks, lowering them to single-pass `NonUniformResourceIndex` accesses and cutting 4 group barriers per loop iteration on 32-lane NVIDIA GPUs; verified with 38/38 `resource::tests` and 6/6 hardware/WARP `waterfall_tests`)*</sub>
- ✅ **Automatic 24+ thread worker-pool tuning in `victory.exe` & `PLAY_FRAMEGEN.cmd` (`apps/victory/src/play.rs`, `scripts/play-gta6-framegen.ps1`)**
  > <sub>*(enables `VICTORY_PLACED_ORDER=1` on all CPUs and scales worker pools to `12 / 8 / 8` only on `24+` logical CPUs, keeping crate defaults (`8 / 6 / 4`) on `< 24` logical CPUs such as 8C/16T to prevent thread oversubscription during initial 3D streaming; `GTA6_NO_TUNE=1` disables, while F1 menu and `--set` always take precedence)*</sub>
- ✅ **Clean-room verification & `v1.0.1` Release**
  > <sub>*(all unit and GPU tests green (`victory-shader`, `victory-gpu`, `victory`), `cargo xtask policy` green, and Windows x64 `v1.0.1.zip` published with SHA-256 checksums)*</sub>

### Next Targets
- ⬜ **Profile live RTX 4070 12 GB / 32 GB RAM frame logs (`F3` / play logs)**
  > <sub>*(rank remaining CPU submission vs GPU bottlenecks in real gameplay sessions)*</sub>
- ⬜ **Investigate aggressive unmapped host-texture reclamation & VRAM budget gating**
  > <sub>*(target 8–12 GB GPUs to avoid memory pressure during long play sessions)*</sub>
- ⬜ **Tackle remaining untranslated shaders in `victory-shader`**
  > <sub>*(resolve the remaining 26 Wave64-to-Wave32 lowering failures and 5 descriptor-as-data cases)*</sub>

---

## Technical Breakdown: Changes Over Upstream

Running an Xbox Series build through a translation layer is bound primarily by CPU frame preparation (descriptor heaps, buffer-view sweeps, memory write-back, pipeline compilation waits) and Wave64-to-Wave32 shader synchronization on NVIDIA GPUs.

| Area | File(s) | Bottleneck | Change |
| --- | --- | --- | --- |
| Dynamic descriptor allocator | `crates/victory-gpu/src/descriptor/host.rs` | `HostHeap::dynamic` scanned up to 262,144–1,048,576 `bool` bytes linearly under one `Mutex` shared across all `VICTORY_THIN` recording threads. | Packed `u64` bitset (`DynamicBits`, 32 KiB for 262k slots, L1-resident) with `trailing_zeros`/`trailing_ones` word scans, masked range updates, and `count_ones()` release accounting. |
| Heap buffer-view sweep | `crates/victory-gpu/src/draw.rs` | `HeapRanges` held a sparse `Vec<Option<...>>` up to ~737k–1M slots; `heap_buffer_pass` walked empty slots every frame, queried `GetDeviceRemovedReason()` per 256-slot chunk, grew `spans` from capacity 0, cloned every `Arc<Shadow>` twice, and allocated `next_unwatched` even when unused. | Packed active entries into 16 dense `slot % HEAP_ROUND` buckets (`O(bucket)` `forget_part`, zero empty-slot scans in `ranges()`), moved `device_removed()` once after `each_view`, pre-sized `spans`, consumed `spans.into_values()` directly, and skipped `next_unwatched` allocation when `VICTORY_UNWATCHED_FRAMES <= 1`. |
| Slow pipeline stalls | `crates/victory-gpu/src/pipeline/make.rs` | Non-screen pipelines taking 1–5s on background workers hit the 500 ms per-frame wait budget repeatedly across consecutive frames. | Added `waited_out` tracking so a slow non-screen pipeline waits at most once while its worker finishes compiling (`VICTORY_PIPELINE_WAIT_ONCE=0` restores previous behavior). Screen and bake passes retain their full budget. |
| Submission & landing allocations | `crates/victory-gpu/src/shadow.rs`, `host/send.rs`, `host.rs` | Per-piece `title.clone()` heap allocations in `relay_merge`, double filtering over up to 80k dirty ranges in `send::take`, and a 2-element `Vec` allocation in `refresh_front`. | Reused a `thread_local!` buffer in `relay_merge`, merged `send::take` into a single pass, and replaced the `Vec` in `refresh_front` with a stack `[u64; 2]`. |
| Wave32 waterfall loops | `crates/victory-shader/src/resource.rs` | Console first-lane table-offset waterfall loops unproven by `Structured` fell back to emulated Wave64 loops with 4 group barriers per iteration on 32-lane NVIDIA hardware. | Added `Tracer::waterfall_shape` fallback proving single-block `s_cbranch_execnz` read-only table-offset waterfalls directly by SSA/machine shape, lowering them to single-pass `NonUniformResourceIndex` accesses. |
| Built-in launcher CPU scaling | `apps/victory/src/play.rs`, `scripts/play-gta6-framegen.ps1` | Running `victory.exe` directly omitted `VICTORY_PLACED_ORDER=1` and 24+ logical CPU worker-pool tuning, while scaling `12/8/6` (26 workers) onto 8C/16T CPUs caused initial 3D streaming oversubscription alongside `VICTORY_HELPER_PRIORITY=1`. | Enables `VICTORY_PLACED_ORDER=1` on all CPUs and scales `VICTORY_THIN_THREADS=12`, `VICTORY_UNDER_THREADS=8`, `VICTORY_LAND_THREADS=8` only on `24+` logical CPUs, keeping crate defaults (`8/6/4`) on `< 24` logical CPUs such as 8C/16T (`GTA6_NO_TUNE=1` disables; F1 menu and `--set` always override). |

### Inherited from Upstream `VIctory-NVIDIA v2026.11.27.8`

- Native **DLSS Super Resolution** and **DLSS Frame Generation** (2x on RTX 40, up to 6x on RTX 50) via NVIDIA Streamline, plus **AMD FSR 3 Frame Generation** (2x) fallback for RTX 20/30 and non-DLSS GPUs.
- Working tiled **water lighting** on 32-lane GPUs (fixed dark blocks without disabling water light; `VICTORY_WATER_LIGHT=0` disables it).
- **F1 settings menu** (saves immediately to `victory-settings.txt`) and **F3 live stats overlay** (FPS, frame time, FG rate, CPU/GPU busy %, draws, RAM/VRAM).
- **DualShock 4 and DualSense** direct HID support (USB/Bluetooth) with rumble.
- Long-session memory switches (`VICTORY_SLOT_EVICT`, `VICTORY_ALLOCATOR_TRIM`, `VICTORY_BUDGET_PACK`), automatic Windows 10 D3D12 Agility SDK fetcher, and warm-up auto-restart.

---

## Quick Start

### Option A: Prebuilt Release (`v1.0.1`)

1. Download `v1.0.1.zip` from [Releases](https://github.com/tiadiff/VIctory-NVIDIA-LowStutter/releases).
2. Extract `victory.exe` next to your dump's `game_scarlett_master.exe` (or keep it in its extracted folder and launch via `PLAY_FRAMEGEN.cmd` / `Play-VIctory.cmd`).
3. Double-click `victory.exe`. On first launch it asks once to download official NVIDIA Streamline DLSS DLLs (~70 MB from `NVIDIA-RTX/Streamline`), or AMD FidelityFX DLLs if using FSR 3. On Windows 10 it also offers to fetch Microsoft's D3D12 Agility SDK (`D3D12Core.dll`) for Shader Model 6.6 support.

### Option B: Build from Source

Requires Windows 10/11 x64, an AVX2 CPU, 32 GB+ RAM, an NVMe/SATA SSD, an SM 6.6 + Mesh Shader GPU (RTX 20/30/40/50), [Rust](https://rustup.rs) (pinned via `rust-toolchain.toml`), and Visual Studio Build Tools ("Desktop development with C++").

```powershell
git clone https://github.com/tiadiff/VIctory-NVIDIA-LowStutter.git
cd VIctory-NVIDIA-LowStutter
cargo build --release --locked -p victory
```

Put your dump directory path on line 1 of `game_dir.txt` (git-ignored), then run:

```powershell
.\Get-NVIDIA-DLSS.cmd
.\PLAY_FRAMEGEN.cmd
```

In-game hotkeys:
- **`F1`**: Settings menu (DLSS mode, Frame Generation, console profile Series S / Series X, resolution, FPS cap, lighting, memory switches).
- **`F3`**: Live FPS, frame-time, CPU/GPU utilization, and RAM/VRAM stats panel.

---

## Reducing Stutter on 12 GB VRAM / 32 GB RAM Systems

Before judging frame pacing in gameplay, apply these four steps once:

1. **Pre-translate shaders offline** across all CPU threads so gameplay does not compile ~26,500 containers on the fly:
   ```powershell
   .\target\release\victory.exe shaders "C:\path\to\Game\shaders.rpf"
   ```
2. **Pre-warm recorded D3D12 pipelines** after a play session (with `VICTORY_PIPELINE_BOOK=1`, enabled by default):
   ```powershell
   .\target\release\victory.exe warm
   ```
3. **NVIDIA Control Panel -> Manage 3D Settings -> Shader Cache Size -> `Unlimited`** (or `100 GB`). Default 4 GB caps evict compiled PSOs and cause repeated recompile hitches.
4. **Windows setup**:
   - Force `victory.exe` to **High Performance** (discrete NVIDIA GPU) in *Settings -> System -> Display -> Graphics*.
   - Switch Windows Power Plan to **High Performance** so single-threaded submission preparation does not downclock.
   - Close heavy background apps (browsers, overlays) on 32 GB RAM machines to minimize SSD pagefile thrashing.
   - Exclude your game dump folder and `%LOCALAPPDATA%\victory` in Windows Defender.

---

## Troubleshooting & FAQ

- **Severe stuttering or 1–5s freezes during the first run:** Run `victory.exe shaders "<dump>\shaders.rpf"` offline first, set NVIDIA **Shader Cache Size** to **Unlimited**, and let the first launch complete its automatic warm-up restart.
- **Low FPS or VRAM exhaustion on 8–12 GB RTX cards (e.g. RTX 4070 / RTX 3060 / RTX 4060):** Start with Series S (`PLAY_FRAMEGEN.cmd 3`) or Series X 1440p + DLSS Performance (`PLAY_FRAMEGEN.cmd 4`), keep `VICTORY_TEXTURE_ROOM_PERCENT=80` when Frame Generation is enabled, and close other VRAM-heavy apps (browsers, external frame-gen overlays).
- **Black screen or `0x887E0003` on Windows 10:** Windows 10's inbox D3D12 stops at Shader Model 6.5. Run `victory.exe get-d3d12` (or accept the first-launch prompt) to place Microsoft's D3D12 Agility SDK (`D3D12\D3D12Core.dll`) next to `victory.exe`.
- **How to pull new upstream `VIctory-NVIDIA` updates:**
  ```powershell
  git remote add upstream https://github.com/trustno1-coder/VIctory-NVIDIA.git
  git fetch upstream
  git rebase upstream/main
  cargo build --release --locked -p victory
  ```

---

## Extra Environment Switches Added in This Fork

| Switch | Default | Effect |
| --- | --- | --- |
| `VICTORY_PIPELINE_WAIT_ONCE` | `1` | Non-screen pipelines that time out waiting once finish asynchronously instead of repeating per-frame 500 ms stalls (`0` reverts to waiting every frame). |
| `GTA6_NO_TUNE` | unset | Set to `1` to disable automatic `VICTORY_PLACED_ORDER=1` and 24+ logical CPU worker-pool tuning inside `victory.exe` (`play.rs`) and `scripts/play-gta6-framegen.ps1`. |

All upstream switches (see [docs/README-foxhound.md](docs/README-foxhound.md) and [docs/findings.md](docs/findings.md)) remain supported unchanged.

---

## Measured Benchmarks & Telemetry

### Microbenchmark (`HeapRanges` Span Aggregation)
Measured with `cargo test --release --locked -p victory-gpu --lib draw::heap_range_tests::spans_of_a_pass -- --ignored --nocapture` (72,000 active views spread across a 720,000-slot sparse heap):

| Implementation | Time per Pass | Speedup |
| --- | --- | --- |
| Sparse table scan (upstream baseline) | `1.23 ms` | 1.0x |
| Dense 16-bucket `HeapRanges` (`LowStutter`) | `0.41 ms` | **3.0x** |

### Live Play-Log Telemetry (RTX 4070 12 GB / i7-11700K / 32 GB RAM)
Recorded from `%LOCALAPPDATA%\victory\logs\` on Windows 11 with **Series X 1440p + DLSS Performance + 2x DLSS Frame Generation** (`VICTORY_TEXTURE_ROOM_PERCENT=80`, 2,641 active DLSS gameplay presents):

| Metric | Observed Result |
| --- | --- |
| DLSS Frame Generation output | **2,641 active presents -> 5,282 frames shown** (exact 2.0x) |
| Settled heavy gameplay (`4,000+` draws/frame) | **23.6–26.0 rendered FPS** (~47–52 FPS shown with 2x FG; `39–42 ms/frame`) |
| All 35 heavy windows (incl. PSO compiles, up to `7,437` draws/frame) | **17.5 rendered FPS** median |
| Descriptor heap sweep / heap-sync wait median | **`0.20 ms`** sweep / **`0.07 ms`** sync wait |
| Device losses / crashes | **0** |

Have RTX 20/30/40/50 numbers to share? Open a [Benchmark Report](https://github.com/tiadiff/VIctory-NVIDIA-LowStutter/issues/new?template=benchmark_report.yml) or post in [Discussions](https://github.com/tiadiff/VIctory-NVIDIA-LowStutter/discussions).

---

## Verification & Tests

```powershell
cargo test --release --locked -p victory-shader --lib resource::tests
cargo test --release --locked -p victory-shader --lib emit::waterfall_tests
cargo test --release --locked -p victory-gpu --lib descriptor::host::
cargo test --release --locked -p victory-gpu --lib draw::
cargo test --release --locked -p victory-gpu --lib pipeline::make::
cargo test --release --locked -p victory-gpu --lib shadow::
cargo test --release --locked -p victory --bin victory
cargo xtask policy
```

Benchmarking dense `HeapRanges` span aggregation (72,000 active views across a 720,000-slot sparse heap):

```powershell
cargo test --release --locked -p victory-gpu --lib draw::heap_range_tests::spans_of_a_pass -- --ignored --nocapture
```

---

## Credits & License

Built on top of the work of the VIctory community:

- **[trustno1-coder/VIctory-NVIDIA](https://github.com/trustno1-coder/VIctory-NVIDIA)** — upstream base for this fork (DLSS/FG, F1/F3 UI, water light, PlayStation HID, continuous integration of community PRs).
- **[readmet3xt-lab/foxhound](https://github.com/readmet3xt-lab/foxhound)** — core submission/copy architecture and measurements ([docs/findings.md](docs/findings.md)).
- **[Marvisak/VIctory](https://github.com/Marvisak/VIctory)** — original clean-room Xbox Series loader, HLE, D3D12 backend, and GFX10-to-DXIL shader recompiler.
- Community forks whose fixes and research fed upstream: `fxceless/victory-fork`, `codec-d/cool_fox`, `DexNom/VIctory`, `Belobug/VIctory-Belobug-AMD`, `avatarmanz/VIctory-7900XTX`, and PR authors across `VIctory` / `VIctory-NVIDIA`.

Licensed under **GPL-3.0-or-later**. See [LICENSE](LICENSE) and [docs/asset-policy.md](docs/asset-policy.md).
