"""Reference from the retained 12-run stationary-pile experiment, not a GPU model."""
from studio_version import PILE_CAPACITY

# Reserve, measured end-to-end mean frame milliseconds (two runs pooled).
MEASURED_MS = {8: 8.843, 16: 10.425, 64: 19.891, 128: 31.761, 256: 60.227, 512: 114.369}
BENCHMARK_TABLE = 'Measured reserve → FPS: 8 → 113.1   ·   16 → 95.9   ·   64 → 50.3\nAdditional stress tests: 128 → 31.5   ·   256 → 16.6   ·   512 → 8.7 (outside the 64-slot build limit).'
BENCHMARK_CONTEXT = ('Reference workload: 16 stationary piles × 30,000 bills, 8 active denominations; '
    '1280 × 720, DX11, i7-14700KF, RTX 4070 Ti. Two runs per size. '
    'This compares renderer reserves, not the cost of adding each currency. Actual gameplay FPS varies. '
    'Between measured sizes, frame time is interpolated; below 8 slots no direct measurement is available.')

def estimate(slots):
    if type(slots) is not int or not 1 <= slots <= PILE_CAPACITY:
        return None
    reference = max(8, slots)
    if reference in MEASURED_MS:
        ms = MEASURED_MS[reference]
    else:
        lower, upper = (8, 16) if reference < 16 else (16, 64)
        fraction = (reference-lower)/(upper-lower)
        ms = MEASURED_MS[lower] + fraction*(MEASURED_MS[upper]-MEASURED_MS[lower])
    fps = 1000/ms
    baseline = 1000/MEASURED_MS[8]
    return dict(slots=slots, fps=fps, drop_fps=baseline-fps,
                drop_percent=100*(1-fps/baseline), measured=slots in (8, 16, 64),
                below_measured_range=slots < 8)

def preview(slots):
    if slots == 0:
        return ('No banknotes included', 'Include a currency or banknote to calculate the build reserve.')
    if slots > PILE_CAPACITY:
        return (f'{slots} denomination slots selected — maximum {PILE_CAPACITY}',
                'Exclude currencies or banknotes before building.')
    row = estimate(slots)
    title = f'Automatic pile reserve: {slots} / {PILE_CAPACITY} denomination slots'
    if row['below_measured_range']:
        detail = 'No direct measurement below 8 slots. The 8-slot stress-test reference is about 113 FPS.'
    else:
        kind = 'Measured' if row['measured'] else 'Interpolated'
        detail = f'{kind} stress-test reference: about {row["fps"]:.0f} FPS'
        if slots > 8:
            detail += f' — about {row["drop_fps"]:.0f} FPS ({row["drop_percent"]:.0f}%) below the 8-slot reference.'
        else:
            detail += ' — the baseline for comparing reserve sizes.'
    return title, detail
