# HD textures for 4K play in PCSX2

Two scripts that let PCSX2 show the game with textures at twice the size. No textures are included: the pack is built from your own copy of the game.

The PS2 game cannot load bigger textures itself, so they come from PCSX2's texture replacement. That normally fails for this game, because PCSX2 recognises a texture by its contents and most of this game's textures have leftover memory around them. `patch_iso.py` makes a copy of the ISO that fixes this. Text, story and gameplay stay the same.

## How to use it

You need the English ISO (the original Japanese one works too, but the font is only prepared for English text), PCSX2 2.x, Python 3, about 5 GB of free space and preferably an NVIDIA card.

1. Install [PyTorch](https://pytorch.org/get-started/locally/) for your graphics card, then
   ```
   pip install numpy opencv-python xxhash spandrel
   ```
2. Get a 2x upscaling model. The scripts were made with **AniScale2 Omni** (`2x_AniScale2_Omni_i16_40K.pth`) by Sirosky, from the [Upscale-Hub releases](https://github.com/Sirosky/Upscale-Hub/releases). Other 2x models that [spandrel](https://github.com/chaiNNer-org/spandrel) supports should work as well.
3. Make the HD ISO:
   ```
   python hd_textures/patch_iso.py game_EN.iso game_EN_HD.iso
   ```
   It prints the name of the PCSX2 settings file for step 5.
4. Build the pack (3,133 files, 1.2 GB, about 10 minutes on an RTX 5070 Ti):
   ```
   python hd_textures/build_pack.py game_EN_HD.iso 2x_AniScale2_Omni_i16_40K.pth "<PCSX2 folder>/textures/SLPS-25299/replacements"
   ```
5. Turn it on in PCSX2: right-click the game, Properties, Graphics. Set Internal Resolution to 5x (for a 4K screen) and tick Load Textures under Texture Replacement. Untick Asynchronous Texture Loading: with it on, PCSX2 2.8.2 sometimes lost the graphics device while the game started (3 of 10 starts, none of 17 with it off). Or save this as `<PCSX2 folder>/gamesettings/<name from step 3>`:
   ```
   [EmuCore/GS]
   upscale_multiplier = 5
   LoadTextureReplacements = true
   LoadTextureReplacementsAsync = false
   ```

Memory card saves carry over. Save states made with another ISO do not.

## What the pack does

- Every texture is enlarged once, by 2x. A second pass would invent detail that is not in the art.
- The original colours are kept: whatever the model shifts over larger areas is put back.
- Transparency is enlarged separately and stays on the PS2 scale (128 is opaque).
- Letters are smoothed from the game's own 1-bit font, one by one. No model is used for them.
- Repeating ground and wall textures are enlarged with their opposite edge next to them, so no seams appear.

## Files

| File | What it does |
|---|---|
| `patch_iso.py` | Makes the HD ISO. The changes to the program are explained at the top |
| `build_pack.py` | Reads all textures from the ISO, enlarges them and saves them |
| `names.py` | Works out the file name PCSX2 will look for |
| `font.py` | The font image and its smooth version |
| `hgpt.py` | Reads the game's texture formats |

## Known limits

- The opening movie and other videos are not textures and stay as they are.
- Japanese characters outside the prepared set still work, but a font image that contains them falls back to the original letters.
- Two noise textures of one battle demo use another format and are left alone.
