# Third-party components and resource inputs

No third-party executable/DLL is checked in. Build commands obtain or build tools
separately, under the ignored `ThirdParty` directory.

| Component | Purpose | Source / version used by the original release |
| --- | --- | --- |
| Python / Tk | Application runtime and UI | https://www.python.org/ ; Python 3.12.14 |
| Pillow | PNG/atlas/icon processing | https://github.com/python-pillow/Pillow ; original build 13.0.0 |
| Nuitka | Compiles Python into Windows executables | https://github.com/Nuitka/Nuitka ; 4.3.4 |
| zstandard | Nuitka onefile compression dependency | https://github.com/indygreg/python-zstandard ; 0.25.0 |
| repak | PAK reading/writing | https://github.com/trumank/repak/tree/v0.2.2 ; commit 56a36e553ea23285479567639d8733d0a9202112 |
| retoc | Unreal IoStore packing | https://github.com/trumank/retoc/tree/v0.1.2 ; commit ea66af5a93adff6c50a5d505c6899e7a8c2696bb |

repak license texts (MIT/Apache-2.0) and retoc's MIT license are under `Licenses`.
Python/Tk/Pillow/Nuitka and their dependencies retain their own licenses; consult
the upstream distributions when redistributing a rebuilt executable.

The `.uasset`/`.uexp` files in this repository are non-executable Unreal resource
inputs adapted for Cash Cleaner Simulator: reserved money-pile renderers, one
quest template and one collection-frame template. They are required for building
the complete editor. Game content and trademarks remain the property of their
respective owners. No banknote artwork or user currency pack is included.

No new first-party open-source license was selected as part of this review export.
