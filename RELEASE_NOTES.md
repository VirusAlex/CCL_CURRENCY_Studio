# Currency Studio 1.18.5 Beta — stock coin sorter support

Changes since **1.18.4 Beta**. Framework **0.11.3-alpha**.

- The stock **coin sorter** now supports authored coin currencies. Use its normal currency button to cycle through USD/EUR/JPY/GBP and enabled custom currencies containing coins.
- The currency button and screen show the selected currency's icon. Amounts, denomination labels and slot progress support authored coins.
- **Only empty outlets can change denomination.** An occupied outlet stays assigned until its complete **20-coin roll** is automatically wrapped and ejected. Denominations are never mixed to free an outlet, and partial rolls are not automatically ejected by this extension.
- Currencies with more than four denominations work through the four physical outlets. When all four hold partial rolls, other denominations are returned unchanged through the stock reject outlet. Collect them for another pass as outlets become available.
- Keeps native coin intake, counting, money accounting, paper consumption and roll creation. Routing checks at most four slot heads; no Lua pile-composition scans or virtual money buffers are added.
- Custom selection, contained coins and icons were checked through native object pooling and garbage collection. Existing banknote/T3, coin artwork, relief, wrapper and quest features remain available.

## Upgrade

Extract the complete new Studio folder. Open your existing project or mod package, **rebuild the complete currency mod and install it with the game closed**. Updating the editor alone does not update an already installed mod. Existing currencies and artwork do not need to be recreated. Keep the EXE, DLLs, CashStudioData and Documents together.

## Focused verification

A real stock sorter processed one random pile of **500 UAH coins across seven denominations**. It produced **12 full rolls (240 coins)**, retained **52 coins** in locked outlets and returned **208 coins**. All **500 IDs and 74.22 UAH** were accounted for, with no mixed-denomination or automatically ejected partial rolls. The native input capacity of 300 was retained; the test followed the stock pile's conversion of its last 50 coins into loose actors.

Vanilla USD control, rejection of foreign currency, four locked partial outlets, custom icons, pooling and clean exit passed. Button/screen render targets were visually reviewed. Fresh compiled-package checks are recorded in VALIDATION.md. No full automated game release suite or new full save-file cold-reload test was run.
