# PR #3 review - Custom art frame generator

Reviewed head: `9c0f09efd8371980500e332ebe5c6eb737b55ffa`.
Contribution: chri1852, https://github.com/ekibanu4/CCL_CURRENCY_Studio/pull/3.

The contribution adds optional collection-frame artwork, shared sets across
currencies, numeric note positions, per-side orientation and store icons. It
does not introduce a dependency on another mod or change T3/pile processing.

Accepted with these integration corrections:

- The new editor originally clipped its position controls by 130 px at 1280x900
  and 240 px at the 1120x790 minimum. A matching-background scrolling container
  and mouse wheel handling keep all controls reachable.
- Both shared frame Lua modules are refreshed in every rebuilt package, including
  automatic-only packages, keeping manifests and runtime distribution consistent.
- The contributor's generated StudioIconPreview cache is excluded. Paint.NET
  source projects are retained as binary artwork sources, with appropriate Git
  attributes and a format-aware source audit.

Focused checks passed: automatic/custom/shared builds, portable project paths,
package reopen/rebuild, image/layout retention, coordinate limits and ordinary-only
sets. A private playable game verified three frames and 11 native note inserts,
including custom regular front/back slots, collectible-only slots, artwork,
native shop products and excess-note rejection. Clean menu return and exit0.

The compiled standalone EXE also builds automatic/shared/mixed custom packages
with external Python blocked and source resources hidden. Standard source/native
currency/collectible and compiled reserve checks passed. The EXE has zero overlay,
one main application process and no startup self-extraction/nested core ZIP.

No full automated in-game suite, real game installation, private save replacement,
visual screenshot approval or antivirus certification is claimed. Lower-level
evidence and failed probes remain local, outside release archives.
