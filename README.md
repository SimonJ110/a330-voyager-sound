# A330 Voyager – A330 sound patch (MSFS 2024)

Gives the Nattani **A330 Voyager / MRTT** the sound of the default MSFS 2024 **A330** (Microsoft / iniBuilds) with the **AEK A330 sound mod** on top: Trent engines, APU, cockpit switches, warnings and callouts, driven by the Voyager's own FlyByWire-style systems.

> **Status:** private test build, shared with AEK for review. Not for public release until AEK and Nattani have agreed. See [Credits and licences](#credits-and-licences).

## What you need

| | |
|---|---|
| MSFS 2024 | with the default **A330** installed (not only streamed) |
| Nattani **A330 Voyager** ([flightsim.to](https://flightsim.to/addon/84140/a330-243-mrtt-voyager)) | in Community (`nattani-a330-voyager`) |
| Headwind **A330-900 (A339X)** ([flightsim.to](https://flightsim.to/addon/18198/airbus-a330-900neo-conversion)) | in Community: the Voyager's systems run on it |
| **AEK A330 Sound Enhancement** ([flightsim.to](https://flightsim.to/addon/108717/a330-sound-enhancement)) | in Community (`xAEKSND_A330`) |

This repository contains **no soundbank (`.pck`) files**. Setup links your own installed copies into the mod on your PC.

## Install

1. Close MSFS 2024.
2. Copy `mod/zz-a330-voyager-a330-sound` into your **Community** folder.
3. Run `zz-a330-voyager-a330-sound\_setup\setup.bat` and choose **1**. It finds both soundbanks, links them in (hard links: no extra disk space) and rebuilds `layout.json`.
4. Start the sim.

Run setup again after an update of the sim's A330 or of the AEK mod. To uninstall, delete the folder: the linked banks are only links, so the originals are untouched.

## What it changes

Nothing in the Voyager, Headwind or AEK folders is modified. The mod overrides these files in the sim's virtual file system:

| File | Change |
|---|---|
| `A330_VOYAGER/sound/sound.xml` | AEK's A330 `sound.xml`, remapped to the Voyager: A330-only variables → Voyager (FlyByWire) variables, A330 model parts → Voyager model parts, engine fixes, added callouts and controls |
| `A330_VOYAGER/model*/…_Ext*.xml` (4) | Nattani's exterior models + one block that writes scaled N1/N2 for the sound (Voyager TOGA N1 83.6 / N2 103.3 → A330 90.0 / 95.0) |
| `A330_VOYAGER/model*/A330_NEO_INTERIOR_MRTT.xml` (4) | Nattani's interior model, loading the `VOYAGER_SND` templates instead of Headwind's |
| `ModelBehaviorDefs/VOYAGER_SND/…` | Copy of Headwind's A339X interior templates with only the cockpit sound names changed to A330/AEK sounds. The Headwind aircraft keeps its own templates |

Full list: [CHANGES.md](CHANGES.md).

## Rebuilding from the originals

`build/build.py` regenerates every patched file from your installed originals (Python 3.8+, no extra packages):

```
python build/build.py ^
  --aek      "<Community>\xAEKSND_A330\SimObjects\Airplanes\microsoft-a330\common\sound\sound.xml" ^
  --voyager  "<Community>\nattani-a330-voyager\SimObjects\Airplanes\A330_VOYAGER" ^
  --headwind "<Community>\headwindsim-aircraft-a330-900\ModelBehaviorDefs\A339X" ^
  --out      mod\zz-a330-voyager-a330-sound
```

The variable map, model-part map, N1/N2 scale and cockpit click map are tables at the top of the script.

## Known gaps

- **GPWS voices** (pull up, sink rate, terrain, minimums, TCAS…): the Voyager requests them by A320 sound names that only exist in the older FlyByWire banks. The altitude callouts (2500 → 5 ft) are rebuilt here from height above ground.
- **Cabin sounds** (boarding music, PA, chatter) and some systems hums (fuel pumps, fans): no equivalent in the A330/AEK banks.
- A few controls may use Asobo base-template sounds and stay silent.
- Why not mix in the FlyByWire banks? They are Wwise format 135 (MSFS 2020); the A330/AEK banks are 145 (MSFS 2024). The two don't play together in one aircraft.

## Credits and licences

| Part | Author | Terms |
|---|---|---|
| A330 soundbank (`microsoft_a330.pc.pck`) | Microsoft / iniBuilds | Part of MSFS 2024. **Not included**; each user's own copy is linked locally |
| AEK soundbank (`AEK_A330_SND.pc.pck`) | [AEK](https://flightsim.to/addon/108717/a330-sound-enhancement) | **Not included**, not modified. AEK's terms forbid unauthorized redistribution or modification of the `.pck` |
| `sound.xml` (derived from AEK's) | AEK, with changes listed in CHANGES.md | AEK's terms, included **with AEK's permission** (pending) |
| Voyager model files (8, patched) | [Nattani](https://flightsim.to/addon/84140/a330-243-mrtt-voyager) | Nattani's terms, included **with Nattani's permission** |
| `ModelBehaviorDefs/VOYAGER_SND` | [Headwind Simulations](https://flightsim.to/addon/18198/airbus-a330-900neo-conversion) (A339X), based on FlyByWire | **GNU GPL v3**, modified copies (sound names only); see its NOTICE.txt |
| Setup scripts, `build/build.py`, docs | this repository | GNU GPL v3 ([LICENSE](LICENSE)) |

Not affiliated with Microsoft, iniBuilds, AEK, Nattani, Headwind Simulations or FlyByWire Simulations.

The GPL v3 in [LICENSE](LICENSE) covers this repository's own files and the `VOYAGER_SND` templates only, not the AEK- or Nattani-derived files.
