# VIctory-Fastlane

An upstream-tracking performance fork of [trustno1-coder/VIctory-NVIDIA](https://github.com/trustno1-coder/VIctory-NVIDIA) (built on [foxhound](https://github.com/readmet3xt-lab/foxhound) and [Marvisak/VIctory](https://github.com/Marvisak/VIctory)) for running Xbox Series X|S titles natively on Windows PCs with Direct3D 12.

Currently rebased on **`VIctory-NVIDIA v2026.11.27.8`** (`64d4931`). Every change in this repository is kept as a small, self-contained commit on top of `upstream/main` so upstream fixes (rendering, input, memory management, Streamline/FSR updates) rebase cleanly.

> **Asset policy:** This repository and its releases contain **no game files, game code, decrypted assets, or third-party vendor DLLs**. You must supply your own legally obtained console dump (`game_scarlett_master.exe` and its data). See [docs/asset-policy.md](docs/asset-policy.md).

---

## Why this fork exists

Running an Xbox Series build through a translation layer is heavily bound by CPU frame preparation (descriptor management, buffer-view sweeps, memory write-back, pipeline compilation waits) and Wave64-to-Wave32 shader overhead on NVIDIA GPUs.

VIctory-Fastlane targets those specific hot paths without diverging from upstream architecture:

| Area | File(s) | Bottleneck | Change |
| --- | --- | --- | --- |
| Dynamic descriptor allocator | `crates/victory-gpu/src/descriptor/host.rs` | `HostHeap::dynamic` scanned up to 262,144–1,048,576 `bool` bytes linearly under a single `Mutex` shared across all `VICTORY_THIN` recording threads. | Packed bitset (`Vec<u64>`, 32 KiB for 262k slots, L1-resident) using `trailing_zeros`/`trailing_ones` word scans, masked range updates, and `count_ones()` release accounting. |
| Heap buffer-view sweep | `crates/victory-gpu/src/draw.rs` | `HeapRanges` held a sparse `Vec<Option<...>>` up to ~737k–1M slots; `heap_buffer_pass` walked empty slots every frame, queried `GetDeviceRemovedReason()` per 256-slot chunk, grew `spans` from capacity 0, cloned every `Arc<Shadow>` twice, and allocated `next_unwatched` even when unused. | Packed active entries densely into 16 `slot % HEAP_ROUND` buckets (`O(bucket)` `forget_part`, zero empty-slot scans in `ranges()`), moved `device_removed()` once after `each_view`, pre-sized `spans`, consumed `spans.into_values()` directly, and skipped `next_unwatched` allocation when `VICTORY_UNWATCHED_FRAMES <= 1`. |
| Slow pipeline stalls | `crates/victory-gpu/src/pipeline/make.rs` | Non-screen pipelines compiling for 1–5s on background workers hit the 500 ms per-frame wait budget repeatedly across consecutive frames. | Added `waited_out` tracking so a slow non-screen pipeline waits at most once while its worker finishes compiling (`VICTORY_PIPELINE_WAIT_ONCE=0` restores previous behavior). Screen and bake passes retain their full budget. |
| Submission / landing allocations | `crates/victory-gpu/src/shadow.rs`, `host/send.rs`, `host.rs` | Per-piece `title.clone()` heap allocations in `relay_merge`, double filtering over up to 80k dirty ranges in `send::take`, and a 2-element `Vec` allocation in `refresh_front`. | Reused a `thread_local!` buffer in `relay_merge`, merged `send::take` into a single pass, and replaced the `Vec` in `refresh_front` with a stack `[u64; 2]`. |
| Wave32 waterfall loops | `crates/victory-shader/src/resource.rs` | Console first-lane table-offset waterfall loops that `Structured` could not prove fell back to emulated Wave64 loops with 4 group barriers per iteration on 32-lane NVIDIA hardware. | Added `Tracer::waterfall_shape` fallback to prove single-block `s_cbranch_execnz` read-only table-offset waterfalls directly from their SSA/machine shape, lowering them to single-pass `NonUniformResourceIndex` accesses. |
| Built-in launcher CPU scaling | `apps/victory/src/play.rs` | Running `victory.exe` directly omitted the 16/24+ logical CPU worker pool tuning used by `PLAY_FRAMEGEN.cmd`. | Auto-configures `VICTORY_PLACED_ORDER=1`, `VICTORY_THIN_THREADS=12`, `VICTORY_UNDER_THREADS=8`, and `VICTORY_LAND_THREADS=6/8` on 16+/24+ thread CPUs (set `GTA6_NO_TUNE=1` to disable; F1 menu and `--set` always override). |

### Inherited from upstream `VIctory-NVIDIA v2026.11.27.8`

- Native **DLSS Super Resolution** and **DLSS Frame Generation** (2x on RTX 40, up to 6x on RTX 50) via NVIDIA Streamline, plus **AMD FSR 3 Frame Generation** (2x) fallback.
- Working tiled **water lighting** on 32-lane GPUs (fixed dark tiles without disabling water light; `VICTORY_WATER_LIGHT=0` disables it).
- **F1 settings menu** (saves immediately to `victory-settings.txt`) and **F3 live stats overlay** (FPS, frame time, FG rate, CPU/GPU busy %, draws, RAM/VRAM).
- **DualShock 4 and DualSense** direct HID support (USB/Bluetooth) with rumble.
- Long-session memory controls (`VICTORY_SLOT_EVICT`, `VICTORY_ALLOCATOR_TRIM`, `VICTORY_BUDGET_PACK`), automatic Windows 10 D3D12 Agility SDK fetcher, and warm-up auto-restart.

---

## Quick Start

### Option A: Prebuilt Release (`v1.0.0`)

1. Download `v1.0.0.zip` from [Releases](https://github.com/tiadiff/VIctory-Fastlane/releases).
2. Extract `victory.exe` next to your dump's `game_scarlett_master.exe` (or keep it in its folder and launch via `Play-VIctory.cmd` / `PLAY_FRAMEGEN.cmd`).
3. Double-click `victory.exe`. On first launch it prompts once to download the official NVIDIA Streamline DLSS DLLs (~70 MB from `NVIDIA-RTX/Streamline`), or AMD FidelityFX DLLs if using FSR 3. On Windows 10 it also offers to fetch Microsoft's D3D12 Agility SDK (`D3D12Core.dll`) for Shader Model 6.6 support.

### Option B: Build from Source

Requires Windows 10/11 x64, an AVX2 CPU, 32 GB+ RAM, an SSD, an SM 6.6 + Mesh Shader GPU (RTX 20/30/40/50), [Rust](https://rustup.rs) (pinned via `rust-toolchain.toml`), and Visual Studio Build Tools ("Desktop development with C++").

```powershell
git clone https://github.com/tiadiff/VIctory-Fastlane.git
cd VIctory-Fastlane
cargo build --release --locked -p victory
```

Point `game_dir.txt` (git-ignored) at your dump folder on line 1, or pass `-Exe` directly:

```powershell
.\Get-NVIDIA-DLSS.cmd
.\PLAY_FRAMEGEN.cmd
```

In-game controls:
- **`F1`**: Settings menu (DLSS mode, Frame Generation, console profile Series S / Series X, resolution, FPS cap, lighting, memory switches).
- **`F3`**: Live performance and memory overlay.

---

## Reducing Stutter on 12 GB VRAM / 32 GB RAM Systems

Before judging frame pacing in gameplay, do these four things once:

1. **Pre-translate shaders offline** across all CPU threads so gameplay does not compile thousands of containers on the fly:
   ```powershell
   .\target\release\victory.exe shaders "C:\path\to\Game\shaders.rpf"
   ```
2. **Pre-warm recorded D3D12 pipelines** after a play session (with `VICTORY_PIPELINE_BOOK=1`, enabled by default):
   ```powershell
   .\target\release\victory.exe warm
   ```
3. **NVIDIA Control Panel -> Manage 3D Settings -> Shader Cache Size -> `Unlimited`** (or `100 GB`). Default 4 GB caps cause constant DXCache eviction and recompile stutters.
4. **Windows settings**:
   - Force `victory.exe` to **High Performance** (your discrete NVIDIA GPU) under *Settings -> System -> Display -> Graphics*.
   - Use the **High Performance** power plan so single-threaded submission preparation is not downclocked.
   - Close heavy background apps (browsers, overlays) on 32 GB RAM machines to minimize pagefile swapping.
   - Add Windows Defender exclusions for your game dump directory and `%LOCALAPPDATA%\victory`.

---

## Keeping Up to Date with Upstream

This repository tracks `trustno1-coder/VIctory-NVIDIA` directly. To pull new upstream releases while keeping local optimizations cleanly rebased:

```powershell
git remote add upstream https://github.com/trustno1-coder/VIctory-NVIDIA.git
git fetch upstream
git rebase upstream/main
cargo build --release --locked -p victory
```

---

## Running Tests & Policy Checks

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

## Extra Environment Switches Added in This Fork

| Switch | Default | Effect |
| --- | --- | --- |
| `VICTORY_PIPELINE_WAIT_ONCE` | `1` | Non-screen pipelines that time out waiting once finish asynchronously instead of repeating per-frame 500 ms stalls (`0` reverts to waiting every frame). |
| `GTA6_NO_TUNE` | unset | Set to `1` to disable automatic 16/24+ logical CPU worker-pool tuning inside `victory.exe` (`play.rs`). |

All upstream switches (documented in [docs/README-foxhound.md](docs/README-foxhound.md), [docs/findings.md](docs/findings.md), and source comments) remain supported unchanged.

---

## Credits & License

Built on top of the work of the VIctory community:

- **[trustno1-coder/VIctory-NVIDIA](https://github.com/trustno1-coder/VIctory-NVIDIA)** — upstream base for this fork (DLSS/FG, F1/F3 UI, water light, PlayStation HID, continuous integration of community PRs).
- **[readmet3xt-lab/foxhound](https://github.com/readmet3xt-lab/foxhound)** — core submission/copy architecture and measurements ([docs/findings.md](docs/findings.md)).
- **[Marvisak/VIctory](https://github.com/Marvisak/VIctory)** — original clean-room Xbox Series loader, HLE, D3D12 backend, and GFX10-to-DXIL shader recompiler.
- Community forks whose ideas and fixes fed upstream: `fxceless/victory-fork`, `codec-d/cool_fox`, `DexNom/VIctory`, `Belobug/VIctory-Belobug-AMD`, `avatarmanz/VIctory-7900XTX`, and PR authors across `VIctory` / `VIctory-NVIDIA`.

Licensed under **GPL-3.0-or-later**. See [LICENSE](LICENSE) and [docs/asset-policy.md](docs/asset-policy.md).
