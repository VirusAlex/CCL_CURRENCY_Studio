# Currency Studio 1.13.1 Beta

Changes since **1.13.0 Beta**. Includes Framework **0.7.1-alpha**.

- Large-pile T3 feeding: let the game's native denomination-array code process
  the pile. Removed the second Lua pass over every bill after each top-up.
- Resolve custom renderer IDs from the native bill palette once at startup,
  keeping machine denomination settings separate. Remap conflicting donor IDs
  without changing the cooked renderer topology; retain the 64-slot reserve.
- Keep registered function objects, Lua wrappers and callbacks alive together.
- Focused native checks: random 30,000-bill stock and custom piles, frozen stationary
  T3, full 1,000-bill input, actual physical-overlap refilling over 600 frames per
  pile, rendered indices, forced Lua/Unreal GC, stable retained assets and clean
  exit, with and without New Banknotes. The final run added no profiling hooks.
- Custom pile refresh measured about 0–1 ms versus 71 ms in the earlier probe.
  This is a focused operation measurement, not a general FPS benchmark or proof
  that every game/hardware crash is resolved. Failed exploratory probes are retained.
