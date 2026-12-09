# Currency Studio 1.18.3 Beta

Changes since the previous public release **1.17.0 Beta**. Framework **0.11.2-alpha**.

- Added monetary **coin authoring**: choose one of15 native shapes and supply Front, Back and optional Rim pictures. Values support two decimal places. Existing native coin denominations retain their identity.
- Includes original UV drawing templates, contour masks and examples that can be viewed and saved from the editor.
- Authored pictures work on individual coins, native loose-coin piles and20-coin rolls. Pure and same-currency mixed rolls have labels and decorated ends. Coin-only currencies are supported.
- Optional grayscale **Height Front / Height Back** pictures add lighting relief; a missing side stays flat. Studio packs the native UV/normal maps automatically. **Generate heights from pictures** estimates grayscale relief from the artwork; it is an approximation, not measured geometry.
- **Package contents** now lists coins from ZIPs and installed/unpacked folders, with independent Include checkboxes and Front/Back previews. Excluded designs are removed only from the newly built package.
- **Coin collection** story quests request **200–2,000 currency units** in100-unit steps. Choose the amount and any included coin or a specific coin denomination manually, or randomize them. The game generates the shipment; genuine money covers the goal plus5–15%.
- Currencies with coins add4–16 incidental coins to banknote story shipments. Ordinary random cash jobs retain native coin-filler probability with a small authored-coin filler. Native random coin activities include authored currency and denomination routes.
- Coin goals use coin-compatible rules: native bill-only clean/dry/counterfeit rules no longer prevent their acceptance. Incoming and required return containers remain separate choices.
- Retained repair of unaccepted phone offers after saving/reloading. Focused cold-load tests accepted three saved offers and verified real monetary contents, including the first offer.
- Keeps banknote artwork/UV editing, ribbons, stock-currency additions without duplicate T3 entries, collection frames and custom shared frame layouts. Banknote/coin reserves are baked once during the build, up to64 authored identities each; no per-pile Lua composition selection is added.

## Upgrade

Extract the complete new Studio folder and keep CurrencyStudio.exe, DLLs, CashStudioData and Documents together. Open your project, installed mod or existing package; review the content checkboxes, then **rebuild and install the whole mod with the game closed**. Replacing the editor alone does not update existing game packages. Keep currency IDs and chapter numbers stable to retain progression. The public Studio release contains an empty core and no personal currency packs or images.

## Focused verification

Checked15 coin forms,450-coin native pile,20-coin pure/mixed rolls, values/materials, pool restoration and cold reload; both private game runs exited with code0. Coin story deliveries at200 and2,000, a pinned denomination, native objective validation, random cash filler, configured random coin routes and the native currency picker passed. Three saved phone offers were accepted after a full restart and contained sufficient money. A complete randomly generated coin mission was not played through to completion; no full automated release suite was run.

Source/UI checks cover checkbox filtering, folder/ZIP imports, coin-only rebuilding, manual coin goals,80 deterministic plan seeds and image previews. The actual compiled EXE built15 forms, story plans, a filtered one-coin package and banknote regression fixtures with external Python blocked/source templates hidden. See VALIDATION.md and NEXUS_REVIEW.md for scope, build instructions and hashes.
