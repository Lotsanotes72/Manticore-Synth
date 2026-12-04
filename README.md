# Manticore

A modular grid synthesizer by **Fellowship of the String**, VST3 + standalone for Windows.

Four lanes of four slots, filled from a pool of 28 modules (wavetable/additive OSC, FM, noise, exciter, resonator, comb,
13-model VCF, shaper, ring mod, EQ), a modulation rack (4 ENV, 4 LFO, 4 MSEG, 4 mappers, 4 mod math, 24-slot matrix,
4 macros), an FX grid (Main + 3 aux buses), a 16-step arpeggiator, an XY vector mixer (4 pads) and 500 factory presets with favourites.

## What's new in 1.2.1 (Sound Design Course)

- The manual's chapter 13 is now a 32-lesson **Sound Design Course** (foundations, rock/metal/prog, film/fantasy,
  ambient/sound design, and a Mutate/Breed/Haunt workflow), with a matching preset for each lesson in the new
  **Recipes** browser category (531 factory presets in all).
- Lessons are written once as code in `tools/recipes.py` (builder in `tools/recipelib.py`): the same calls set the
  preset values and print the manual steps, so text and presets always agree. `python3 tools/build_recipes.py --install`
  rebuilds `tools/recipes_out/` and replaces the Recipes category in `Resources/factory_presets.json.gz`;
  `tools/recipe_levels.json` holds each lesson's level-matched Master. Then run `tools/make_manual.py`.
- Matrix, XY and Mod Math amounts now display as percentages (with one decimal when needed, e.g. +12.5% = one octave of Tune).

## What's new in 1.2 (sound quality)

- **Automatic voice oversampling**, decided from the patch: about 96 kHz for saturating filters (Ladder family, Sallen-Key,
  OTA, Steiner, Bite, any Drive), SHAPE, RING and the Squash/Ring Wave FX; about 192 kHz for FM, the Sync/Mirror/Formant/
  Quantize/Fold Wave FX and every offline render (freeze). Linear-phase Kaiser halfband decimators (`dsp/Oversampling.h`).
  The internal rate is the same at 44.1, 48 and 96 kHz sessions, so patches sound the same at each.
- **Zero-delay-feedback Ladder, Cascade and Diode**: self-oscillation exactly in tune at any cutoff and rate, resonance
  the same strength across the range; the Ladder keeps its gentle warmth at Drive 0.
- **Wavetables**: 2048-sample cycles, half-octave mip levels capped at 20 kHz, cubic interpolation, crossfade on mip
  changes. The Classic table now lands exactly on sine (0), triangle (2/7), saw (4/7) and square (7/7); 1.1 sessions and
  presets are moved automatically.
- Noise and exciters generate at ~48 kHz at any voice rate; resonator, comb damping and the Decimate shaper are rate-independent.
- Reverb Decay is the true RT60 at 1 kHz. Init master trimmed to -12 dB. All 500 presets migrated and level-matched again.

## What's new in 1.1

- **Mutate** (whole patch, or one module from its editor), **Breed** (A x B, or with a random favourite) and **Haunt**
  (slow drift with ghost pointers, Follow and Capture). Offline level matching keeps every result at the original loudness.
- **Padlocks** on the grid layout, each lane, the modulators, the matrix, the effects, the arp and the XY pads.
- **Undo / Redo** now covers 48 steps of everything (snapshot history).
- **XY Vector Mixer** page: 4 pads x 4 targets per axis; pads are automatable and also global mod sources.
- 40 factory presets renamed so their instrument word matches the sound (stars and saved sessions follow automatically).

## Build (GitHub, same as the other Fellowship plug-ins)

1. Upload this folder to a GitHub repository (branch `main`).
2. The workflow in `.github/workflows/build.yml` runs on every push (or from **Actions > Build Manticore (Windows) > Run workflow**).
3. When it finishes, open the run and download **Manticore-Setup** (the installer) or **Manticore-VST3** (the bare plug-in).

JUCE 8.0.10 is downloaded automatically by CMake.

## Folders

| Path | What |
|---|---|
| `Source/` | Plug-in code: `Params.*` (every parameter, once), `Evolve.*` (Mutate / Breed / Haunt rules, padlocks), `dsp/` (engine), `ui/` (interface), `Presets.*` |
| `Resources/` | Fonts (SIL OFL), app icon, `factory_presets.json.gz` (the 500 presets built into the plug-in) |
| `installer/` | Inno Setup script and the desktop / setup icons |
| `docs/` | `Manticore_User_Manual.pdf`, screenshots, preset list |
| `tools/` | Generators for presets (`make_presets.py`, `normalize_presets.py`), icons and the manual |
| `tests/` | Offline test / render / screenshot tool (Linux, not shipped) |

## Regenerating things (optional)

```
python3 tools/make_presets.py      # 500 presets (applies the stored levels in tools/levels.json)
python3 tools/make_icons.py        # icons
python3 tools/make_manual.py       # manual (needs the screenshots in docs/img)
```
Tests: `ManticoreTests unit` (everything) or `ManticoreTests evolve` (Mutate / Breed / Haunt / XY, plus a 60-preset sweep).

To re-level presets after changing sounds: build with `-DMC_BUILD_TESTS=ON`, run
`ManticoreTests render out.json`, then `python3 tools/normalize_presets.py out.json`, rebuild and repeat until it settles.
