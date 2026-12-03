# Standalone renderer reserve experiment

This work is on `dev`, created from main commit
`23a5778415d76f3bfa46708c7c8099abd5fbb64a` (1.15.0-beta).
It does not incorporate PR #1, NewCurrencyCore, or its renderer-selection code.
No production runtime or released asset is changed by this experiment.

## Question and controls

Does the fixed unused renderer reserve materially affect a stationary money-pile
scene? Bake capacities 8, 16, 64, 128, 256 and 512 using the retained original
Tools/build-pile-bridge.py recipe from the CCS_MODDING CurrencyFramework project.
Only SLOTS and ignored output locations differ. The reserve64 native asset files
must match Resources/Visuals byte-for-byte. Stock renderer exports and compiled
Niagara data are preserved by the existing baker.

All variants use one identical generated RBT currency containing eight ordinary
denominations: 1, 2, 5, 10, 20, 50, 100 and 200. Each of sixteen native serialized
piles contains 3,750 of each denomination: 30,000 bills per pile, 480,000 total.
The native composition generator creates bank states; this does not spawn
480,000 physical bill actors or process them through Lua during measurement.
The game's normal visual decimation remains enabled: each pile exposes 7,500
denomination indices to its Niagara array. All eight indices and the composition
count are checked before and after visible measurement.

The view is fixed on an unobstructed 4×4 grid outside the level geometry.
Resolution is 1280×720, DX11, VSync/frame cap off. Four identical nonshadowing
lights and an owned plain camera rotator are used. Real wall time from the native
GetRealTimeSeconds is sampled once per game frame. Warmup, state generation,
validation, garbage collection and screenshots are outside the sample intervals.

Per run: 10 s warmup + 8 s baseline before adding the test piles; construct sixteen piles;
15 s warmup + 20 s visible; hide Niagara components, 3 s settle + 8 s hidden;
restore visibility, capture, return to menu and exit normally. Hidden component
visibility is a control, not proof that every simulation task stops. Native CSV
profiler outputs are supplemental when available; wall-frame intervals do not
establish separate CPU/GPU timings. The baseline keeps the same loaded private
Slot3 profile; it means no added RBT piles, not an otherwise empty Unreal world.

There are two repetitions per reserve: ascending sizes in round one, descending
in round two. Each run starts a separate process using the established private
installation and copied Slot3 test profile. No actual player saves are used.
The adapted runner removes CF/NewCurrency/NewBanknotes namespaces only from the
private fixture and restores them in finally. ModsFolderPath loads only the probe
and shared helpers. The runner retains a time limit and a 24GiB per-process memory
watchdog on the 64GB test host. The original 8GiB limit stopped the first reserve128
construction attempt; it is retained and excluded. The limit was then increased
to 16GiB and 24GiB for larger reserves. Completed runs below those limits do not
change their probe, settings or timing workload when the threshold is raised.

## Reproduce on the local modding workspace

Use the README Python environment. Supply the existing CurrencyFramework project
from CCS_MODDING, its retained native extraction inputs, a released clean core
folder, the native asset tooling, repak/retoc and a Lua 5.4 executable. These are
explicit local test dependencies, not runtime dependencies of the released mod.

```powershell
python -B -X utf8 Tools/prepare_reserve_benchmark.py `
  --project '<CurrencyFramework-project>' --base-core '<released-clean-core-folder>'

python -B -X utf8 Tools/run_reserve_benchmark.py `
  --project '<CurrencyFramework-project>' --prepared '<prepared-output>' `
  --slots 8 --rounds 1 --pilot --lua '<lua54-executable>'

# Inspect Setup16.png / SixteenPiles.png before the comparison.
python -B -X utf8 Tools/run_reserve_benchmark.py `
  --project '<CurrencyFramework-project>' --prepared '<prepared-output>' `
  --slots 8 16 64 128 256 512 --rounds 2 --lua '<lua54-executable>'

python -B -X utf8 Tools/summarize_reserve_benchmark.py --prepared '<prepared-output>'
```

Never run private game probes concurrently. Each generated baker/runner/probe is
saved before execution. Prior probe versions remain in ignored Build/Tests/History
and the project's Diagnostics/TestScripts/History. The prepared output contains
input artwork, native bake logs/reports, variant containers, runtime/probe hashes,
per-frame samples, process memory, screenshots and clean-exit proof. Native DLLs,
game assets, saved profiles and executable containers must not be committed here.

Failed/invalid pilots are retained but excluded from comparison. The first pilot
had a borrowed-rotator camera problem; the second showed level geometry obscuring
part of the grid. The final view uses a plain rotator and an isolated location.

## Interpretation

Compare both repetitions, empty baseline, visible frame times and hidden control.
Report run-to-run variation alongside the difference from reserve64. This tests
the fixed reserve itself, not per-pile dynamic selection, T3 feeding, different
active denomination counts, or a general hardware performance guarantee.
No release-capacity change should be inferred without the actual results.
