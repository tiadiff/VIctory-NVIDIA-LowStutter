# VIctory-NVIDIA-LowStutter

[![Release](https://img.shields.io/github/v/release/tiadiff/VIctory-NVIDIA-LowStutter?label=release)](https://github.com/tiadiff/VIctory-NVIDIA-LowStutter/releases/latest)
[![Fork CI](https://github.com/tiadiff/VIctory-NVIDIA-LowStutter/actions/workflows/fork-ci.yml/badge.svg)](https://github.com/tiadiff/VIctory-NVIDIA-LowStutter/actions/workflows/fork-ci.yml)<br>
[![Upstream Base](https://img.shields.io/badge/upstream-VIctory--NVIDIA%20v2026.11.28.03%20(d4b5d51)-76b900)](https://github.com/trustno1-coder/VIctory-NVIDIA)
[![Platform](https://img.shields.io/badge/platform-Windows%20x64%20D3D12-0078d4)](#quick-start)
[![License](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE)

Low-stutter, FPS-focused fork of [trustno1-coder/VIctory-NVIDIA](https://github.com/trustno1-coder/VIctory-NVIDIA) (built on [foxhound](https://github.com/readmet3xt-lab/foxhound) and [Marvisak/VIctory](https://github.com/Marvisak/VIctory)) — an open-source Xbox Series X|S (Scarlett / GDK) compatibility layer and GFX10-to-DXIL shader recompiler for Windows Direct3D 12, tuned for **NVIDIA RTX** GPUs (tested on RTX 4070 12 GB / 32 GB RAM) with **DLSS Super Resolution**, **DLSS Frame Generation (2x–6x)**, and **AMD FSR 3 Frame Generation (2x)** fallback.

Tracked continuously on **`trustno1-coder/VIctory-NVIDIA`** (`v2026.11.28.03` / `d4b5d51`, with automated 4-hour upstream sync), preserving all fork-specific hot-path optimizations cleanly on top of upstream updates.

> **Asset policy:** This repository and its releases contain **no game files, game code, decrypted assets, or third-party vendor DLLs**. You must supply your own legally obtained console dump (`game_scarlett_master.exe` and its data, e.g. Xbox Series build v1.0.2.1). See [docs/asset-policy.md](docs/asset-policy.md).

---

## FPS Milestones (RTX 4070 12 GB / 32 GB RAM)

Observed in-game 3D gameplay FPS milestones (excluding ~73–77 FPS menus/loading):

- ✅ **54 FPS shown (`27` rendered FPS x2 DLSS FG) — Series S + DLSS Performance:** Peak 1s 3D gameplay (`23.6–26.0` rendered FPS / `~47–52` FPS shown sustained; `17.5` rendered FPS median across 35 heavy scenes).
- ✅ **48 FPS shown (`24` rendered FPS x2 DLSS FG) — Series X 1440p + DLSS Performance:** Peak 1s 3D gameplay (`23` rendered -> `46` FPS shown median across 55 active FG windows; `17.7` rendered FPS median across 37 heavy scenes up to `11,377` draws/frame).
- ✅ **46 FPS shown (`23` rendered FPS x2 DLSS FG) with active in-world Bink:** Restored 2x Frame Generation output (`21.9–23.2` rendered FPS -> `40–46` FPS shown) where Bink previously dropped output to `10.2–12.9` rendered FPS / `0` generated FPS.
- ⬜ **60+ FPS shown (`30+` rendered FPS x2 DLSS FG) sustained in heavy 1440p 3D gameplay**

Prompts follow the F1 settings only, nothing is detected: Xbox button prompts
by default, keyboard keys when CONTROLS is KEYBOARD or MOUSE AND KEYBOARD is on.
Animated hold prompts keep their original icons. A custom mouse-and-keyboard
bindings file keeps the gamepad pictures.

---

## 6-Mode Launcher (`PLAY_FRAMEGEN.cmd`)

Launch via [`PLAY_FRAMEGEN.cmd`](PLAY_FRAMEGEN.cmd) (or `PLAY_FRAMEGEN.cmd 1`..`6`, plus `check`; use [`PLAY_FACES_FIX.cmd`](PLAY_FACES_FIX.cmd) to keep face-mesh relocation enabled) to verify save backups (SHA-256), download NVIDIA DLSS once, tune CPU pools (`VICTORY_INDIRECT_MERGE=1`, `6/4/4` worker caps on `< 24` logical CPUs, `12/8/8` on `24+`), and start the game in **6 preset configurations** (DLSS Frame Gen uses 2x on RTX 40 and 4x automatically on RTX 50):

1. **Series X 1440p + DLSS Quality + Frame Gen**
   > <sub>*(best balance / recommended — sharp 2560x1440 picture with 2x/4x Frame Gen and 12% global + 20% texture VRAM headroom reserved for FG)*</sub>
2. **Series X 1440p + DLSS Quality, no Frame Gen**
   > <sub>*(slowest FPS, most stable — native rendered frames only, no active FG interpolation artifacts, lower active VRAM pressure and fewest timing glitches)*</sub>
3. **Series S + DLSS Quality + Frame Gen**
   > <sub>*(lightest VRAM usage, softer picture — 1280x720 internal render (scalable down to 540p / 360p in F1); good for 8–12 GB GPUs when 1440p stutters, though Series S has slightly more console-profile compromises than Series X)*</sub>
4. **Series X 1440p + DLSS Performance + Frame Gen**
   > <sub>*(faster Series X GPU rendering — keeps 1440p Series X stability while trading sharpness/shimmer for extra frame rate without aggressive priority overrides)*</sub>
5. **EXTREME Series S: DLSS Performance + Frame Gen + big pools + High priority**
   > <sub>*(fastest overall FPS, lowest sharpness & higher quirk/instability risk — 720p Series S + Performance DLSS + FG + Windows `High` process priority + `VICTORY_LEVELS_ON_DEMAND=1` (saves 2–3 GB VRAM), `VICTORY_TEXTURE_STAGE_MS=12`, `VICTORY_TEXTURE_ROOM_PERCENT=62`, and heavier pools (`12` land / `4` pipeline workers on 24+ CPU threads), preventing DLSS `out of VRAM (39)` while trading upscaler/FG sharpness)*</sub>
6. **EXTREME Series X: 1440p DLSS Performance + Frame Gen + big pools + High priority**
   > <sub>*(fastest Series X mode, highest VRAM pressure — pushes 1440p Series X + Performance DLSS + FG + Windows `High` priority + `VICTORY_LEVELS_ON_DEMAND=1`, `VICTORY_TEXTURE_STAGE_MS=12`, `VICTORY_TEXTURE_ROOM_PERCENT=62` (preventing DLSS `out of VRAM (39)` on 12 GB cards), and big pools (`12` land / `4` pipeline workers on 24+ CPU threads))*</sub>

---

## Milestones & Implemented Progress

> **Latest Milestone (`v2026.11.28.03-tiadiff-rev` / `v1.0.2`):** **DLSS Frame Generation is now unblocked during 3D gameplay even with active in-world Bink videos**, paired with **12% global FG VRAM headroom** (`first_upload_decision`), **62% EXTREME texture pool capping + on-demand mip allocation** to prevent `out of VRAM (39)` on 12 GB GPUs, **zero-`Arc`-clone `nothing_new` host flush filtering** (cutting ~18k atomic refcount ops/frame), and **`< 24` logical CPU (`8C/16T`) worker tuning**.

### Completed
- ✅ **DLSS Frame Generation unblocked with in-world Bink video (`crates/victory-gpu/src/streamline.rs`)**
  > <sub>*(added `DLSS_LAST_FRAME` tracking in `evaluate()` so `take_movie_plane_at()` sees active 3D DLSS frames and ignores in-world/UI Bink signs/TVs that previously latched Frame Generation off, while still pausing FG for full-screen Bink cutscenes)*</sub>
- ✅ **12% DLSS Frame Gen VRAM headroom & EXTREME memory guards (`crates/victory-gpu/src/resource.rs`, `scripts/play-gta6-framegen.ps1`)**
  > <sub>*(reserved 12% of the GPU VRAM budget (`budget / 100 * 88`) in `first_upload_decision` whenever `VICTORY_FRAMEGEN=1` so Streamline/NGX stays clear of `out of VRAM (39)`, and armed EXTREME Modes 5 & 6 with `VICTORY_LEVELS_ON_DEMAND=1`, `VICTORY_TEXTURE_STAGE_MS=12`, and `VICTORY_TEXTURE_ROOM_PERCENT=62`)*</sub>
- ✅ **Zero-`Arc`-clone `nothing_new` pre-filter in host refresh flush (`crates/victory-gpu/src/host.rs`)**
  > <sub>*(removed the 256-span `FEW` threshold and moved `nothing_new` checks ahead of `Arc<Shadow>::clone`, `ask_ahead`, and `wide_each_from` in `Batch::flush` — eliminating redundant write-watch queries, thread-pool dispatch, cross-core `FLUSHES[2]` atomics, and ~18k `Arc` clone/drop ops/frame across ~85–89% unchanged spans)*</sub>
- ✅ **`< 24` logical CPU worker tuning & `VICTORY_INDIRECT_MERGE=1` (`scripts/play-gta6-framegen.ps1`, `apps/victory/src/play.rs`)**
  > <sub>*(enabled `VICTORY_INDIRECT_MERGE=1` alongside `VICTORY_PLACED_ORDER=1`, tuned `< 24` logical CPUs (`8C/16T` and smaller) in `PLAY_FRAMEGEN.cmd` to `6` thin / `4` pipeline / `4` dstorage workers so they never starve the single-threaded submitter, and kept `12 / 8 / 8` scaling on `24+` logical CPUs)*</sub>
- ✅ **Upstream-syncable architecture (`d4b5d51` / `v2026.11.28.03`)**
  > <sub>*(synced with `trustno1-coder/VIctory-NVIDIA` (`d4b5d51`, `v2026.11.28.03` + automated 4h `sync-upstream.yml`) with every fork optimization reconciled cleanly)*</sub>
- ✅ **`u64` bitset dynamic descriptor allocator (`crates/victory-gpu/src/descriptor/host.rs`)**
  > <sub>*(replaced `Vec<bool>` byte-by-byte scanning in `HostHeap::dynamic` with `DynamicBits`: 32 KiB L1-resident for 262k slots, 64-slot word scans via `trailing_zeros` / `trailing_ones`, word-masked range set/clear and `count_ones()` release accounting)*</sub>
- ✅ **Dense 16-bucket `HeapRanges` & trimmed `heap_buffer_pass` (`crates/victory-gpu/src/draw.rs`)**
  > <sub>*(packed active buffer-view ranges densely into 16 `slot % HEAP_ROUND` buckets (`O(bucket)` `forget_part` and `O(active)` `clear`, zero empty-slot scans over ~737k–1M heap slots; 0.41 ms over 72k active views spread across 720k slots), pre-sized `spans`, consumed `spans.into_values()` directly, and skipped unused `next_unwatched` `HashMap` allocations when `VICTORY_UNWATCHED_FRAMES <= 1`)*</sub>
- ✅ **Single-wait slow graphics pipeline budgeting (`crates/victory-gpu/src/pipeline/make.rs`)**
  > <sub>*(stopped slow non-screen graphics pipelines compiling in the background from repeating 500 ms frame stalls across consecutive frames (`VICTORY_PIPELINE_WAIT_ONCE=1` by default) while preserving full waits for compute dispatches (`VICTORY_PIPELINE_COMPUTE_WAIT=1`) and screen/bake passes)*</sub>
- ✅ **Hot-path allocation cleanup in submission & landing (`shadow.rs`, `host/send.rs`, `host.rs`)**
  > <sub>*(reused a `thread_local!` scratch buffer in `relay_merge` to eliminate per-64-KiB `title.clone()` heap allocations, merged `send::take` dirty-range classification into a single pass alongside parallel copy task packing, and replaced the 2-element heap `Vec` in `refresh_front` with a stack `[u64; 2]`)*</sub>
- ✅ **Console table-offset waterfall prover by shape (`crates/victory-shader/src/resource.rs`)**
  > <sub>*(unified `Tracer::waterfall_shape` fallback proving single-block `s_cbranch_execnz` read-only table-offset waterfalls directly from their SSA/machine shape across multi-entry headers and `tbuffer_load` / `image_get_lod` ops, cutting 4 group barriers per loop iteration on 32-lane NVIDIA GPUs)*</sub>

### Next Targets
- ⬜ **Verify sustained `0` `out-of-VRAM (39)` sessions on 8–12 GB GPUs after the 12% FG headroom patch**
  > <sub>*(collect post-`v1.0.2` RTX 4070 12 GB / 32 GB RAM play logs across Mode 1, 4, 5, and 6)*</sub>
- ⬜ **Profile remaining CPU submission vs GPU bottlenecks in real gameplay (`F3` / play logs)**
  > <sub>*(evaluate CPU submission timing drops after `nothing_new` pre-filtering and `VICTORY_INDIRECT_MERGE=1`)*</sub>
- ⬜ **Tackle remaining untranslated shaders in `victory-shader`**
  > <sub>*(resolve remaining Wave64-to-Wave32 lowering edge cases)*</sub>

---

## Technical Breakdown: Changes Over Upstream

Running an Xbox Series build through a translation layer is bound primarily by CPU frame preparation (descriptor heaps, buffer-view sweeps, memory write-back, pipeline compilation waits) and Wave64-to-Wave32 shader synchronization on NVIDIA GPUs.

| Area | File(s) | Bottleneck | Change |
| --- | --- | --- | --- |
| DLSS FG in-world Bink gate | `crates/victory-gpu/src/streamline.rs` | In-world/UI Bink signs and TVs kept the movie-plane gate latched during 3D gameplay, disabling DLSS Frame Generation (`0` frames shown). | Tracked `DLSS_LAST_FRAME` in `evaluate()`; `take_movie_plane_at()` lets frames within 2 presents of active DLSS SR bypass the Bink gate while keeping full-screen cutscenes gated. |
| FG VRAM headroom & EXTREME budget | `crates/victory-gpu/src/resource.rs`, `scripts/play-gta6-framegen.ps1` | First-upload VRAM admission filled up to 100% of GPU budget, causing Streamline/NGX `out of VRAM (39)` and dropping DLSS + FG on 12 GB cards. | Reserved 12% VRAM headroom (`budget / 100 * 88`) in `first_upload_decision` when `VICTORY_FRAMEGEN=1`; EXTREME Modes 5 & 6 also enable `VICTORY_LEVELS_ON_DEMAND=1`, `VICTORY_TEXTURE_STAGE_MS=12`, and `VICTORY_TEXTURE_ROOM_PERCENT=62`. |
| Host refresh flush pre-pass | `crates/victory-gpu/src/host.rs` | `Batch::flush` cloned/dropped `Arc<Shadow>` on every touched span (~85–89% unchanged) and skipped pre-filtering above `FEW = 256` spans. | Removed `FEW` and checked `slot.0.nothing_new(from, to - from)` before `Arc::clone`, `ask_ahead`, and `wide_each_from`, cutting write-watch queries, pool dispatch, and ~18k atomic `Arc` ops/frame. |
| Built-in & preset CPU/indirect tuning | `apps/victory/src/play.rs`, `scripts/play-gta6-framegen.ps1` | Running `victory.exe` directly omitted 24+ logical CPU worker-pool scaling, while `< 24` logical CPUs (`8C/16T`) could oversubscribe the single-threaded submitter under default pools. | `play.rs` scales `12/8/8` only on `24+` logical CPUs (`< 24` keep `8/6/4`); `PLAY_FRAMEGEN.cmd` sets `VICTORY_INDIRECT_MERGE=1` and caps `< 24` logical CPUs at `6` thin / `4` pipeline / `4` dstorage workers (`GTA6_NO_TUNE=1` disables; F1 menu and `--set` always override). |
| Dynamic descriptor allocator | `crates/victory-gpu/src/descriptor/host.rs` | `HostHeap::dynamic` scanned up to 262,144–1,048,576 `bool` bytes linearly under one `Mutex` shared across all `VICTORY_THIN` recording threads. | Packed `u64` bitset (`DynamicBits`, 32 KiB for 262k slots, L1-resident) with `trailing_zeros`/`trailing_ones` word scans, masked range updates, and `count_ones()` release accounting. |
| Heap buffer-view sweep | `crates/victory-gpu/src/draw.rs` | `forget_part` and `clear` over a flat `index` table still walked tens or hundreds of thousands of empty slots on a ~737k-slot heap. | Packed active entries into 16 dense `slot % HEAP_ROUND` buckets (`O(bucket)` `forget_part` and `O(active)` `clear`, zero empty-slot scans in `ranges()`), plus diagnostic slot reporting on device removal. |
| Slow graphics pipeline stalls | `crates/victory-gpu/src/pipeline/make.rs` | Non-screen graphics pipelines taking 1–5s on background workers hit the 500 ms per-frame wait budget repeatedly across consecutive frames. | Added `waited_out` tracking so a slow non-screen graphics pipeline waits at most once while its worker finishes compiling (`VICTORY_PIPELINE_WAIT_ONCE=0` restores previous behavior). Compute dispatches, screen passes, and bake passes retain full waits. |
| Submission & landing allocations | `crates/victory-gpu/src/shadow.rs`, `host/send.rs`, `host.rs` | Per-piece `title.clone()` heap allocations in `relay_merge`, double filtering over up to 80k dirty ranges in `send::take`, and a 2-element `Vec` allocation in `refresh_front`. | Reused a `thread_local!` buffer in `relay_merge`, merged `send::take` range classification into a single pass, and replaced the `Vec` in `refresh_front` with a stack `[u64; 2]`. |
| Wave32 waterfall loops | `crates/victory-shader/src/resource.rs` | Console first-lane table-offset waterfall loops with multiple entry edges or typed-buffer/LOD reads missed shape-based proving. | Extended `Tracer::waterfall_shape` to accept multi-predecessor loop headers where every entry edge initializes `T` from `EXEC` and read-only `tbuffer_load` / `image_get_lod` accesses. |

### Inherited from Latest Upstream `VIctory-NVIDIA` (`v2026.11.28.03` / `d4b5d51`)

- **Memory stack enabled by default** (`VICTORY_SLOT_EVICT`, `VICTORY_ALLOCATOR_TRIM`, `VICTORY_BUDGET_PACK`), pooled `shadow::exact()` buffers with GPU quarantine, and VRAM-scaled texture pass budgets for 8–12 GB cards.
- **Native DLSS Super Resolution & DLSS Frame Generation (2x–6x)** via NVIDIA Streamline (`--framegen-ready` / `-FrameGenReady` for on-demand F1 switching), **AMD FSR 3 Frame Generation (2x)** fallback, and optional **MFG Unlocker** support in F1 for RTX 20/30 cards.
- **F1 settings menu & F3 live stats overlay**: Series S internal render resolutions down to `540p` and `360p` (DLSS Ultra Performance), built-in **Mouse & Keyboard** toggle (`bindings.ini`) and F1 cursor release, **Save Export / Import** sharing, and persistent restart options.
- **Stall-free GPU & CPU improvements**: `PLAY_FACES_FIX.cmd` toggle for face-mesh relocation, `VICTORY_INDIRECT_MERGE`, parallel `send::take` upload task packing, AVX2 page comparisons, per-draw zero-alloc & TLS COM fast paths, synchronous compute-pipeline waits (`VICTORY_PIPELINE_COMPUTE_WAIT`), dual-CCD V-Cache core placement, face-relocation Wave32 fixes, and NaN colour scrubbing.
- Working tiled **water lighting** on 32-lane GPUs, **DualShock 4 / DualSense** direct HID support, and automatic Windows 10 D3D12 Agility SDK setup.

---

## Quick Start

### Option A: Prebuilt Release

1. Download the latest release archive from [Releases](https://github.com/tiadiff/VIctory-NVIDIA-LowStutter/releases).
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
- **`F1`**: Settings menu (DLSS mode, Frame Generation, console profile Series S / Series X, resolution down to 540p/360p, Mouse & Keyboard bindings, Save Export/Import, FPS cap, lighting, memory switches).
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
   - Close heavy background apps (browsers, overlays) on 32 GB RAM machines to minimize SSD pagefile thrashing (see [docs/windows-memory.md](docs/windows-memory.md)).
   - Exclude your game dump folder and `%LOCALAPPDATA%\victory` in Windows Defender.

---

## Troubleshooting & FAQ

- **Severe stuttering or 1–5s freezes during the first run:** Run `victory.exe shaders "<dump>\shaders.rpf"` offline first, set NVIDIA **Shader Cache Size** to **Unlimited**, and let the first launch complete its automatic warm-up restart when Frame Generation is enabled.
- **Low FPS or VRAM exhaustion (`out of VRAM (39)`) on 8–12 GB RTX cards (e.g. RTX 4070 / RTX 3060 / RTX 4060):** Start with Series S (`PLAY_FRAMEGEN.cmd 3`), Series X 1440p + DLSS Performance (`PLAY_FRAMEGEN.cmd 4`), or EXTREME Modes `5`/`6` (which enable `VICTORY_LEVELS_ON_DEMAND=1`, `VICTORY_TEXTURE_STAGE_MS=12`, and `VICTORY_TEXTURE_ROOM_PERCENT=62`). `first_upload_decision` also automatically reserves 12% of the VRAM budget whenever `VICTORY_FRAMEGEN=1` (keep `VICTORY_TEXTURE_ROOM_PERCENT` at `80` or `62` under FG), and consult [docs/windows-memory.md](docs/windows-memory.md).
- **Black screen or `0x887E0003` on Windows 10:** Windows 10's inbox D3D12 stops at Shader Model 6.5. Run `victory.exe get-d3d12` (or accept the first-launch prompt) to place Microsoft's D3D12 Agility SDK (`D3D12\D3D12Core.dll`) next to `victory.exe`.
- **How to pull new upstream `VIctory-NVIDIA` updates:**
  ```powershell
  git remote add upstream https://github.com/trustno1-coder/VIctory-NVIDIA.git
  git fetch upstream
  git merge upstream/main
  cargo build --release --locked -p victory
  ```

---

## Extra Environment Switches Added in This Fork

| Switch | Default | Effect |
| --- | --- | --- |
| `VICTORY_PIPELINE_WAIT_ONCE` | `1` | Non-screen graphics pipelines that time out waiting once finish asynchronously instead of repeating per-frame 500 ms stalls (`0` reverts to waiting every frame). |
| `GTA6_NO_TUNE` | unset | Set to `1` to disable automatic `VICTORY_PLACED_ORDER=1` and 24+ logical CPU worker-pool tuning inside `victory.exe` (`play.rs`) and `scripts/play-gta6-framegen.ps1`. |

All upstream switches (see [docs/README-foxhound.md](docs/README-foxhound.md), [docs/dlss.md](docs/dlss.md), [docs/windows-memory.md](docs/windows-memory.md), [docs/linux-proton.md](docs/linux-proton.md), and [docs/findings.md](docs/findings.md)) remain supported unchanged.

---

## Measured Benchmarks & Telemetry

### Microbenchmark (`HeapRanges` Span Aggregation)
Measured with `cargo test --release --locked -p victory-gpu --lib draw::heap_range_tests::spans_of_a_pass -- --ignored --nocapture` (72,000 active views spread across a 720,000-slot sparse heap):

| Implementation | Time per Pass | Speedup |
| --- | --- | --- |
| Sparse table scan (baseline) | `1.23 ms` | 1.0x |
| Dense 16-bucket `HeapRanges` (`LowStutter`) | `0.41 ms` | **3.0x** |

### Live Play-Log Telemetry (RTX 4070 12 GB / i7-11700K / 32 GB RAM)
Recorded from `%LOCALAPPDATA%\victory\logs\` on Windows 11 with **DLSS Performance + 2x DLSS Frame Generation** (`VICTORY_TEXTURE_ROOM_PERCENT=80`):

| Metric | Observed Result |
| --- | --- |
| Series S FG output (`001239`) | **2,641 active presents -> 5,282 frames shown** (exact 2.0x; peak **27 -> 54 FPS shown**) |
| Series S heavy gameplay (`4,000+` draws/frame) | **23.6–26.0 rendered FPS** (~47–52 FPS shown with 2x FG; `39–42 ms/frame`) / **17.5 rendered FPS** median across 35 heavy windows (up to `7,437` draws/frame) |
| Series X 1440p FG output (`224130`) | **1,214 active presents -> 2,412 frames shown** (peak **24 -> 48 FPS shown**, **23 -> 46 FPS shown** median across 55 active FG windows; **17.7 rendered FPS** median across 37 heavy windows up to `11,377` draws/frame) |
| Descriptor heap sweep / heap-sync wait median | **`0.20 ms`** sweep / **`0.07 ms`** sync wait |
| Device losses / crashes | **0** |

### In-World Bink Gate & Host Flush Verification (RTX 4070 12 GB / Windows 11)
Diagnostic comparison across `%LOCALAPPDATA%\victory\logs\` before and after the `DLSS_LAST_FRAME` in-world Bink gate fix:

| Check | Before (`234822`) | After (`000708`, pre-12% VRAM patch) |
| --- | --- | --- |
| In-world Bink sign uploads | `287` plane uploads (`275` Bink signs) | `151` plane uploads (`151` Bink signs) |
| DLSS Frame Gen presents held off by Bink | Held off (`0` frames shown across `3,408` off presents) | **`0` presents held off**, `23` presents on -> **`46` frames shown** (exact 2x in active 3D window; `378` on / `748` shown total before VRAM limit) |
| Unchanged spans in `Batch::flush` | — | **`7,824 / 8,911`** (~`87.8%` `nothing_new`), directly motivating the zero-`Arc`-clone pre-filter and `12%` FG VRAM headroom cap (`resource.rs`, `host.rs`) |

Have RTX 20/30/40/50 numbers to share? Open a [Benchmark Report](https://github.com/tiadiff/VIctory-NVIDIA-LowStutter/issues/new?template=benchmark_report.yml) or post in [Discussions](https://github.com/tiadiff/VIctory-NVIDIA-LowStutter/discussions).

---

<<<<<<< HEAD
## Verification & Tests
=======
- **Memory compares moved to the card**: 11 to about 22 frames a second on the
  base of the time.
- **Settings measured, not guessed**: one switch at a time, on the same scene,
  run after run.
- **The base itself chosen by measurement**: the same rooms went from 15-17
  frames a second to 26-30, at a higher resolution.
- **The 30 frames a second were the title's own frame interval**, not the
  layer's limit: found, and lifted.

**Picture and frames**

- **DLSS in place of the title's upscaler**, with its model and mode to choose.
- **DLSS frame generation with up to six frames shown for each one rendered**,
  switched and changed while playing, without a restart, once it was on at the
  start or made ready with `-FrameGenReady` (foxhound's is 2x, set at the start). By Streamline's own count it shows exactly 2, 4 and 6.
- **Why frame generation showed nothing on a full 12 GB card**, found and
  fixed: the card's memory is now shared out so that it has room.
- **The frame rate at the top left of the picture**: frames rendered a second
  and, with frame generation, frames shown (`FPS: 28.4  FG: 170.4`).

**Playing it**

- **The F1 settings menu**, in every build: DLSS, frame generation, frame rate
  cap, console profile, picture size, the light estimates and the main speed
  switches, saved to `victory-settings.txt` and applied at the next start
  ("SAVE AND RESTART NOW" does that for you, "SAVE AND CLOSE GAME" saves and
  closes the game; lines marked LIVE change at once).
- **The F3 stats panel**, in every build: frame rate and frame time, frames
  shown with frame generation, draws, how busy the GPU and the submitting
  thread are, copies, RAM and VRAM. The menu switches it too.
- **Open water without dark blocks.** Two of the title's water light programs
  run on 32-lane cards only in a form that left whole tiles of the sea dark
  (around boats, along shores, under bridges) and cost about 15 ms of the
  card a frame. They are left out there: no blocks and 30 fps instead of 25
  on the first boat ride (RTX 5070), with water that is darker and bluer.
  WATER LIGHT in the menu (`VICTORY_WATER_LIGHT=1`) runs them again.
  `--set VICTORY_WATER_VOLUME_PORTALS=1` separately enables an experimental
  lowering for the volume-portals compute shader on 32-lane hosts. An explicit
  `VICTORY_WAVE_WIDE` setting takes precedence.
- **The screen stays on with a pad in hand.** The title's pad input arrives
  through GameInput's synthetic pad, which the system's activity timer never
  counts, so Windows turned the picture off mid-session on its display
  timeout. A display and sleep request is now held for the whole run
  (`VICTORY_KEEP_AWAKE=0` leaves the power plan alone).
- **One command to play**: the launcher builds the layer the first time and
  applies what the menu saved.
- **`Get-NVIDIA-DLSS.cmd`**: the eight NVIDIA files that are loaded, about
  70 MB, taken out of NVIDIA's 263 MB release without downloading the rest.
  NVIDIA's licence does not let a repository carry them, so they come from
  NVIDIA.

**Tested, not assumed**

- Every pull request sent here was read line by line and, where it touched the
  game, built and run on this card before it was merged: ten so far.

Where each of these is today: this fork's own code in this tree is the F1
menu, the stats panel in every build, the water light switch, frame
generation from 2x to 6x with its live switching and memory handling, the
lifted frame rate cap, the frame rate line, the launcher and the NVIDIA file
fetcher. The foxhound line carries the descriptor slots, the
compares on the card, the interface plane and the face network in its own
form. The black-blob scrub, the graphics card picker and the ray-tracing
builder path are in this repository's history, and come over as this base
turns out to need them.

### The base since 2026-11-26: foxhound

On 2026-11-26 this fork moved onto
[readmet3xt-lab/foxhound](https://github.com/readmet3xt-lab/foxhound)
(`02fc18a`, GPL-3.0-or-later). On the same PC it ran the same rooms at close to
twice the frame rate of what this fork had, at a higher resolution, so its
tree is now this one's, with its history kept, and this fork's own additions
are on top. What foxhound is and how it got there is in its own README, kept as
[docs/README-foxhound.md](docs/README-foxhound.md); its measurements are in
[docs/findings.md](docs/findings.md).

What foxhound brings:

- the Series X profile at a native 2560x1440;
- DLSS Super Resolution and DLSS Frame Generation through NVIDIA Streamline,
  loaded when the game runs (nothing of NVIDIA's is needed to build);
- an estimate of indirect light and of reflections in place of the title's ray
  tracing, and fewer stalls at scene cuts.

What this fork has on top of it is under
[What this fork brings](#what-this-fork-brings) above.

## Where it stands

Tested on one PC: Windows 11, Ryzen 7 9800X3D, 64 GB RAM, **GeForce RTX 5070
12 GB**; the title's Xbox Series build v1.0.2.1, Series X profile, 2560x1440
output, DLSS Quality. Frame rates are the layer's own count, in the opening
rooms.

| | |
|---|---|
| Opening rooms | mostly 26-30 frames a second rendered (33-38 ms a frame) |
| Frame generation | 2x to 6x on top of that: by Streamline's own count, exactly 2, 4 and 6 frames shown for each one rendered |
| Device losses, crashes | none in the measured runs |
| Before this base (Series S, 720p to 1080p by DLSS) | 15-17 frames a second in the same rooms |

foxhound's own measurements, on an RTX 4070 SUPER, are in its README.

What is known to be wrong:

- **No ray tracing.** The title's own is off (`VICTORY_BVH_BUILDER=1`, or the
  menu's RAY TRACING, turns it on: slow and with a broken picture on this
  base). An estimate stands in for indirect light and reflections.
- **Frame generation needs room in the card's memory.** The layer fills the
  card with textures up to its budget; with frame generation on from the start
  the launcher holds a fifth of the budget back (a little less while it is only
  ready), so a few more textures can come late. Switched on from the menu on a
  full 12 GB card it can still say that memory is past the budget; it then
  runs, perhaps unevenly.
- **Frames are only generated while the game's window has the focus**, and
  about a second passes after a change before they come.
- **The first run of every new build stutters** while the driver compiles
  pipelines (foxhound's README, *Warming up*, says how to make them ahead).
- "SAVE AND RESTART NOW" can leave the old game's process behind without a
  window; it goes when the PC restarts.
- What foxhound lists as wrong (the heat-haze pass left out, hitches in
  cutscenes) applies here too.

## How to run it

You need Windows 10 or 11 (x64), a CPU with AVX2, 32 GB of RAM or more, an
SSD, an NVIDIA GeForce RTX card with a recent driver (RTX 40 or later for frame
generation, with hardware-accelerated GPU scheduling on; more than 2x needs an
RTX 50), [Rust](https://rustup.rs) (the toolchain is pinned), the Visual Studio
Build Tools with "Desktop development with C++", and **your own dump** of the
title's Xbox Series build v1.0.2.1 (the folder with
`game_scarlett_master.exe`).

The translated shaders need a D3D12 runtime and GPU driver that support Shader
Model 6.6 with directly indexed descriptor heaps. Parts of the world drawn with
mesh shaders also require GPU support (`D3D12_OPTIONS7`). GeForce RTX 20 series
and later have this feature. GeForce GTX 10 series cards lack it even with the
Agility SDK installed.
>>>>>>> upstream/main

```powershell
cargo test --release --locked -p victory-shader --lib resource::tests
cargo test --release --locked -p victory-shader --lib emit::waterfall_tests
cargo test --release --locked -p victory-gpu --lib descriptor::host::
cargo test --release --locked -p victory-gpu --lib draw::
cargo test --release --locked -p victory-gpu --lib pipeline::make::
cargo test --release --locked -p victory-gpu --lib shadow::
cargo test --release --locked -p victory-gpu --lib streamline::
cargo test --release --locked -p victory-gpu --lib resource::
cargo test --release --locked -p victory-gpu --lib host::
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

- **[trustno1-coder/VIctory-NVIDIA](https://github.com/trustno1-coder/VIctory-NVIDIA)** — upstream base for this fork (DLSS/FG, F1/F3 UI, memory stack, Mouse & Keyboard, save sharing, water light, PlayStation HID, continuous integration of community PRs).
- **[readmet3xt-lab/foxhound](https://github.com/readmet3xt-lab/foxhound)** — core submission/copy architecture and measurements ([docs/findings.md](docs/findings.md)).
- **[Marvisak/VIctory](https://github.com/Marvisak/VIctory)** — original clean-room Xbox Series loader, HLE, D3D12 backend, and GFX10-to-DXIL shader recompiler.
- Community forks and contributors whose fixes and research fed upstream: `fxceless/victory-fork`, `codec-d/cool_fox`, `DexNom/VIctory`, `Belobug/VIctory-Belobug-AMD`, `avatarmanz/VIctory-7900XTX`, `DueTonight`, `mikan123pro`, and PR authors across `VIctory` / `VIctory-NVIDIA`.

Licensed under **GPL-3.0-or-later**. See [LICENSE](LICENSE) and [docs/asset-policy.md](docs/asset-policy.md).

<!-- UPSTREAM_CHANGELOG_START -->
---

## Upstream Changelog ([trustno1-coder/VIctory-NVIDIA](https://github.com/trustno1-coder/VIctory-NVIDIA))

> Ultimo sync automatico: **2026-11-30 11:13 UTC** · Upstream `main` @ [`41adb551`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/41adb551) (+0 nuovi commit)
> 
> _Elenco generato dal sync job verificato: include esclusivamente i merge dalla repository ufficiale effettivamente adottati e integrati in questa repo._

- [`41adb551`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/41adb551) *(2026-11-29)* — Diagnostics build compiles again: the windows-cut line's MB helper, and timing() shadowed in submit
- [`d052b34d`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/d052b34d) *(2026-11-29)* — Merge pull request #2607 from nidea1/fix/remap-queue-cursor-and-compaction
- [`6511915c`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/6511915c) *(2026-11-29)* — Merge pull request #2116 from OGShotz/small-copy-zen2
- [`c267dc88`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/c267dc88) *(2026-11-29)* — Merge pull request #2509 from wrq2007/perf/parallel-small-host-copies
- [`1ae4ca89`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/1ae4ca89) *(2026-11-29)* — Merge pull request #2530 from qlfu/pr/perf-shadow-refresh-hotpath
- [`d3035ad9`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/d3035ad9) *(2026-11-29)* — Merge pull request #2604 from qlfu/pr/perf-single-pass-ask-once
- [`ad92b353`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/ad92b353) *(2026-11-29)* — Merge pull request #2795 from ghptc/fix/write-query-summary-20261129
- [`0f1328be`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/0f1328be) *(2026-11-29)* — Merge pull request #2971 from Brazzo978/perf/coalesce-written-page-parts
- [`f366c825`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/f366c825) *(2026-11-29)* — Merge pull request #2814 from Nosheboo/perf/fault-ask-spin-backoff
- [`5b42f998`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/5b42f998) *(2026-11-29)* — Merge pull request #2834 from 101Leafy/nv/refused-ask
- [`2a5b86ad`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/2a5b86ad) *(2026-11-29)* — Merge pull request #2854 from ghptc/perf/split-write-watch-20261129
- [`0ba02ea2`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/0ba02ea2) *(2026-11-29)* — Native size: monitors below 1440 lines or taller than 16:9 get 2560x1440 (start crash at +0x247af2d)
- [`32b38669`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/32b38669) *(2026-11-29)* — Preload: a short used-pipeline list no longer skips the full warm-up (#3156)
- [`716a0c99`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/716a0c99) *(2026-11-29)* — Game-requests workflow: catch a post that is only the game, its files or its exe
- [`7995b81b`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/7995b81b) *(2026-11-29)* — Game-requests workflow: catch "do you have the main exe", skip warnings and technical comments
- [`fbe3dc20`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/fbe3dc20) *(2026-11-29)* — Game-requests workflow: delete requests instead of answering them
- [`f72cec77`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/f72cec77) *(2026-11-29)* — XMem: keep 8 GiB of the title's window spare at start, give it back if the 6.5 GB heap is refused
- [`cec481f4`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/cec481f4) *(2026-11-29)* — F1 menu: SAVE AND CLOSE GAME, and the two save rows at the bottom of the list
- [`05d1c564`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/05d1c564) *(2026-11-29)* — Shaders: a wave64 compute program is folded before the wave-wide and approximate forms (foliage flickered from an empty shader cache)
- [`f889bb07`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/f889bb07) *(2026-11-29)* — Merge main (spam workflow) into the v2026.11.29.02 hotfix
- [`1082df39`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/1082df39) *(2026-11-29)* — Input: pad readings recorded to a file and replayed from one, for unattended test runs
- [`d7c2d8a7`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/d7c2d8a7) *(2026-11-29)* — Descriptor heap: 393,216 dynamic slots on a capped host (draws dropped as an area streams in)
- [`b214e008`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/b214e008) *(2026-11-29)* — Descriptor slots: the plain next-fit scan is the default again
- [`4ffb47bb`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/4ffb47bb) *(2026-11-29)* — Render targets: aliasing off by default and depth twins made at once (block artifacts)
- [`3222c1eb`](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/3222c1eb) *(2026-11-29)* — Prompts follow the F1 settings only: Xbox pictures by default, keys only with CONTROLS=KEYBOARD or MOUSE AND KEYBOARD on

<!-- UPSTREAM_CHANGELOG_END -->
