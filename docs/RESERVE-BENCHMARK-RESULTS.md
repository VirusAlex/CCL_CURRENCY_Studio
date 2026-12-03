# Standalone renderer reserve benchmark

16 native piles × 30,000 bills; eight generated denominations, 3,750 of each per pile.
All runs use the unchanged main 1.15 runtime, DX11, 1280×720, uncapped, VSync off.
Only the baked renderer reserve changes. Reserve64 assets match the released assets byte-for-byte.

| Reserve | Runs | Visible FPS | FPS by run | Mean ms | p95 ms | p99 ms | Baseline FPS | Hidden FPS | Peak private GiB |
|---:|---:|---:|:---|---:|---:|---:|---:|---:|---:|
| 8 | 2 | 113.1 | 114.2, 111.9 | 8.843 | 9.690 | 10.210 | 229.8 | 217.2 | 6.89 |
| 16 | 2 | 95.9 | 97.4, 94.5 | 10.425 | 11.404 | 12.248 | 226.4 | 215.1 | 7.07 |
| 64 | 2 | 50.3 | 51.4, 49.1 | 19.891 | 22.115 | 23.045 | 235.0 | 211.3 | 7.84 |
| 128 | 2 | 31.5 | 31.6, 31.4 | 31.761 | 33.724 | 34.903 | 228.2 | 210.5 | 9.39 |
| 256 | 2 | 16.6 | 16.6, 16.6 | 60.227 | 63.488 | 65.547 | 215.7 | 199.1 | 12.26 |
| 512 | 2 | 8.7 | 8.8, 8.7 | 114.369 | 120.758 | 124.211 | 201.8 | 182.0 | 15.05 |

Warmup and generation are excluded from the sample. Hidden means Niagara component visibility is off; it does not establish that all simulation work stops.
Frame times are end-to-end game-frame wall intervals, not isolated GPU or renderer timings. Two repetitions expose run-to-run variation but are not a broad hardware study. Baseline means before adding the test piles; the same private Slot3 world remains loaded.
This tests stationary rendered piles, not T3 feeding or all possible money mixtures. All 480,000 states and all eight rendered denomination indices are validated before and after visible sampling.
Initial pilots are excluded. Native CSV profiler outputs, when available, are supplemental; their absence does not turn wall-frame timing into GPU timing.

## Retained runs

- Reserve 8, round 1: `20261203-172431`; clean exit 0.
- Reserve 16, round 1: `20261203-172626`; clean exit 0.
- Reserve 64, round 1: `20261203-172821`; clean exit 0.
- Reserve 128, round 1: `20261203-173224`; clean exit 0.
- Reserve 256, round 1: `20261203-173421`; clean exit 0.
- Reserve 512, round 1: `20261203-173619`; clean exit 0.
- Reserve 512, round 2: `20261203-173821`; clean exit 0.
- Reserve 256, round 2: `20261203-174025`; clean exit 0.
- Reserve 128, round 2: `20261203-174224`; clean exit 0.
- Reserve 64, round 2: `20261203-174421`; clean exit 0.
- Reserve 16, round 2: `20261203-174616`; clean exit 0.
- Reserve 8, round 2: `20261203-174813`; clean exit 0.

## Hardware and excluded attempts

Host: Intel Core i7-14700KF, NVIDIA GeForce RTX 4070 Ti, 64GB installed RAM; see retained hardware.json for the captured system data.
Construction attempts stopped by a memory watchdog are retained and excluded. The final large-reserve runner uses a 24 GiB process limit on the 64 GB host. A guard threshold changes cancellation only; completed runs below the threshold retain the same probe and sample workload.
The normal native 7,500-index visual representation is retained for each 30,000-state pile. This is not a claim that 480,000 separate physical bill actors or meshes were spawned.

## Conclusion

For this eight-denomination / sixteen-pile workload, reserve 8 produced 2.25× the measured FPS of reserve 64, with 55.5% lower mean frame time.
The repeated differences are much larger than run-to-run variation. The earlier expectation that unused reserve slots would have little cost is not supported for this heavy scene.
This supports evaluating package-time reserve sizing for the denominations actually included. It does not require per-pile Lua selection, and does not justify choosing 8 for a package containing more than 8 slots.
This is a stationary-pile result on one host at one resolution, not a promise of the same gain in normal play or T3 feeding. No production capacity/runtime was changed.
