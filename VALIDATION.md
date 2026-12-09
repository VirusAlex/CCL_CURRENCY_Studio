# Validation — Currency Studio 1.18.5 Beta

Exact native runtime: 15 Lua files; only CFMachines.lua differs from 1.18.4. Four
outlets remain locked while nonempty. Automatic native roll emission requires 20
coins; an empty outlet is reusable. Other denominations return through native
DiscardCoin when all outlets are occupied. Native input capacity remains 300.

Focused private-game random 500 UAH (seven denominations, seed1796819346): 12 full
rolls= 240 coins, 52 retained, 208 returned; all 500 original IDs and7,422 minor units
accounted for. No mixed or automatic partial rolls. Native USD 21 control and
foreign rejection passed. Seven individual denominations retained four occupied
slots and returned three, without releasing any partial roll. Custom UAH/five
contained coins/icons survived native pooling and GC. Clean game exit 0.

The fixture follows the stock pile's automatic conversion of its final 50 coins
to loose actors and never re-feeds reject output. An early diagnostic incorrectly
treated Reset as an outlet flush, then omitted these 50 from accounting. Corrected
tests inspect live output rolls and all 500 IDs. Failed scripts/results are retained
in the maintainer workspace. Production routing examines at most four slot heads;
it does not scan piles or rebuild money in Lua.

Button and screen render targets were exported and visually reviewed. Actual
compiled editor checks exported 15 original templates, built native coins/optional
relief, banknote/native-currency fixtures and custom/automatic wrappers with
external Python blocked and source templates hidden. All emitted Lua matched
this release. ZIP CRC/hashes, one main EXE, zero overlay and no nested ZIP passed.

Older coin-material, story-generation and saved-phone cold-reload evidence covers
unchanged implementations; it is historical, not a rerun of all scenarios for
1.18.5. No full automated game release suite or new full save-file cold-reload test
was performed. Independent compiler builds may differ in EXE bytes; no antivirus
certification or Nexus approval guarantee is claimed.
