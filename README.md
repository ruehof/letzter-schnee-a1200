# LETZTER SCHNEE (最後の雪, "Last Snow")

[Deutsche Fassung](README.de.md)

A sword-fighting game in the spirit of "Street Fighter II" for the **Amiga 1200** (AGA, 14 MHz 68EC020, 2 MB chip RAM, PAL,
**no fast RAM needed**), written entirely in assembly and running at 50 frames per second.

![Bamboo grove](bilder/bambushain.png)
![K.O. effect](bilder/todesschnitt.png)

MORI, a blind swordsman with a cane sword, faces KUROGANE in a bamboo grove, HEBIZO in a snowed-in fishing village and ONIMARU
at night in front of a gambling house. The mood is inspired by the film "Zatoichi – The Last" (2010). Characters, graphics, music and
sounds are original creations, and nobody is modelled after an actor. In-game text is German.

## Testers with a real A1200 wanted!

So far the game has only been tested in the cycle-exact WinUAE emulator, never on real hardware. If you own an A1200, please try
`LETZTER_SCHNEE.adf` and open an issue. Useful details:

- Kickstart version, PAL or NTSC machine, accelerator or fast RAM, floppy drive or Gotek
- Does it boot, and does it load all the way to the title screen?
- Is the scrolling smooth, or do you see flicker, stray lines or wrong colours on the fighters?
- Does the right edge of the picture look clean on your monitor?
- Do music and effects sound right?

## Running it

- **Real Amiga:** write the ADF to a disk or put it on a Gotek. It boots by itself. A plain A1200 with 2 MB chip RAM is enough.
- **Windows:** install [WinUAE](https://www.winuae.net) and double-click `start.bat`. It uses the free AROS ROM built into WinUAE.
- **Other emulators:** A1200, AGA, 68020, 2 MB chip RAM, PAL, ADF in DF0.

## Controls

Joystick in port 2, or keyboard: **WASD**, **F** = fire, **G** = second button.
Player 2: joystick in port 1, or **cursor keys**, **K** / **L**.

| Input (facing right) | Move |
|---|---|
| fire | slash |
| forward + fire | heavy slash |
| down + fire | low slash, knocks down |
| down + back + fire | thrust |
| up + fire | rising cut |
| fire while jumping | air cut |
| down/forward + fire | blade wave |
| back + fire | whirling cut |
| hold back | block |

**ESC** returns to the title. Best of three rounds, 60 seconds each. A demo fight starts after 30 seconds on the title screen.
Menu: EIN SPIELER = one player, ZWEI SPIELER = two players, ZUSCHAUEN = watch.

## What the hardware does

| Part | Use |
|---|---|
| Playfields | Dual playfield with 4+4 bitplanes and 32-bit fetch, both used entirely for the stage |
| Sprites | The fighters are pure hardware sprites: two attached pairs of 64-pixel sprites each, so 128 pixels wide with 15 colours, at zero blitter cost |
| Copper: multiplexing | All 8 sprites are used three times per frame: portraits → fighters → reflections |
| Copper: palettes | Switches the sprite colour bank in the middle of the line, right between the two silhouettes, so each fighter has colours of their own |
| Copper: colours | Background plus 4 registers rewritten on every line in 24 bit, chosen by a quantiser on the PC. 740 to 1040 colours counted in fight screenshots |
| Copper: scrolling | Every line has its own speed in quarter pixels: drifting clouds, waves, mountains, houses at 0.65. The floor starts at exactly that speed at the horizon and reaches 1.0 at the fighters' feet. Foreground at 1.4 |
| Copper: reflections | Rewrites the sprite pointers backwards on every line, with ripples and a dark palette of their own |
| Copper: K.O. effect | A second pair of copper lists takes over: red world, black and white fighters, shock wave, slow motion |
| Blitter | Blade waves and captions, the latter spread over four frames |
| CPU | 56 snowflakes or leaves, 40 sparks, flickering shadows, game logic, copper list |
| Title screen | HAM8, 320 × 256, menu made of sprites |
| Paula | 4 channels: taiko, koto, erhu (melody), shakuhachi. Effects share the shakuhachi channel |
| Disk | Own boot block and MFM track loader, packed data, no operating system |

## Resolution and frame rate

**288 × 216 pixels** are visible. That leaves 96 of the 312 PAL lines free of bitplane DMA, which is when the bitplanes are changed.
The 32 pixels missing from the usual 320 are the price of fine scrolling *and* all 8 sprites at the same time.

Measured in the cycle-exact emulator (raster lines per frame, 312 available):

| Case | Average | Maximum | Dropped frames |
|---|---|---|---|
| Bamboo grove, CPU vs CPU | 165 | 209 | 0 |
| Fishing village | 174 | 239 | 0 |
| Night | 167 | 210 | 0 |
| Complete ladder, 6 rounds with K.O. and captions | – | 275 | 0 |

## Building

You need Python 3.10 or later and [vasm](http://sun.hasenbraten.de/vasm/) (`vasmm68k_mot`) in `tools/vasm`, in the PATH, or named by the `VASM` variable.

```
pip install -r requirements.txt
python build.py
```

- `src/`: assembly sources. `main.s` main loop, `draw.i` copper, sprites and blitter, `game.i` rules and AI, `sys.i` interrupt, sound and input, `title.i` title, `boot.s` and `loader.i` boot block and track loader
- `gfx/`: Python scripts that compute all graphics and sounds on the PC
- `tools/`: emulator settings and test scripts. They remote-control WinUAE, expected in `tools/winuae` or named by the `WINUAE` variable

Source comments are in German.

## Third-party parts

In-game captions were rendered with Noto Sans JP (SIL Open Font License, see `gfx/fonts/OFL.txt`).
This project is not affiliated with the owners of "Street Fighter" or "Zatoichi".

## License

[MIT](LICENSE). The font in `gfx/fonts/` is under its own license, the SIL Open Font License.
