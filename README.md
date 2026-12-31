# Mobile Suit Gundam: Lost War Chronicles (PlayStation 2): English Translation

This is an English fan translation of *Kidou Senshi Gundam Senki: Lost War Chronicles* (機動戦士ガンダム戦記, Bandai 2002,
SLPS-25123 and Limited Box SLPS-25122) for the Sony PlayStation 2, by **shadwolf-labs**. The game is a mobile suit
shooter with two campaigns set in the One Year War, one for the Earth Federation and one for the Principality of Zeon,
with mission briefings, radio chatter and animated story scenes.

Also known as: Mobile Suit Gundam Senki, Gundam Senki, 機動戦士ガンダム戦記 Lost War Chronicles.

**Current version: 1.1** (30 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![Title screen](screenshots/title.png)
![Main menu](screenshots/menu.png)
![Story scene](screenshots/story.png)
![Mission map](screenshots/map.png)
![Mission briefing](screenshots/briefing.png)
![Radio line in battle](screenshots/battle.png)

## Translated

- Subtitles for the spoken Japanese, which the original game shows without any text:
  - the story scenes, the tutorials and the demos
  - the mission briefings
  - the operators' and pilots' radio lines during missions, and their battle shouts
- All text pictures with Japanese: menus, options, key configuration, mission map and mission cards, gallery profiles,
  memory card messages and endings.
- The title of the save on the memory card.
- "Translation by shadwolf-labs" on the title screen.

Names follow the official English names of *Mobile Suit Gundam*, as in Bandai's 2001 release. This game's own characters
are spelled as on the ID cards in the game, or else as in its credits and in common English use. The full list is in
[`docs/GLOSSARY.md`](docs/GLOSSARY.md).

## Patching

There is one patch for each edition. Use the one for your Redump image.

| Your copy (Redump) | Patch |
|---|---|
| `Mobile Suit Gundam - Lost War Chronicles (Japan).iso` | `Gundam.Lost.War.Chronicles.PS2.English.v1.1.xdelta` |
| `Mobile Suit Gundam - Lost War Chronicles (Japan) (Limited Box).iso` | `Gundam.Lost.War.Chronicles.PS2.English.v1.1.Limited.Box.xdelta` |

Apply it to the `.iso` with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta patcher.
Check your image first:

| Edition | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| Normal | 2,857,795,584 | BB35BADD | 79217c41eb3f12c4bce145ae0770b4ba | f0394fc933f890e9a13e52cdeb688cb1b5b6c510 |
| Limited Box | 2,857,795,584 | 1C8C6230 | 6460c4a8888faa9b296b67a4a262ab43 | b00dddf2621f4c7b7c677a052d39023a6fc06eb1 |

The patched image has the same size, and no file on the disc moves. For the checksums of the patched images, see the
release's `README.txt`.

If you use an emulator, start the patched game normally. An old save state brings the Japanese program back.

## Known limitations

- Songs and cries without words have no subtitles.
- The narration in the gallery has no subtitles, because it reads out the profile text on the screen.
- The credits are unchanged: every name already stands there in Latin letters, sometimes spelled differently from the
  subtitles.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game. They need Python 3, Pillow and
numpy, on Windows (the pictures use the Windows font Trebuchet MS). This repository contains no game data.

1. Put the Redump `.iso` in the project folder under the name above.
2. `python -X utf8 -I tools/mb.py list`, then `python -X utf8 tools/xts.py dump` (lists the archives and unpacks the pictures).
3. `python -X utf8 tools/build.py` writes the translated disc, `test_j.iso`. For the Limited Box, add
   `--edition limited --out FILE.iso`.
4. `python -X utf8 tools/release.py v1.1 normal=test_j.iso limited=FILE.iso` makes the patches in `work/release/`.

The English text is in [`script/en/`](script/en/). [`NOTES.md`](NOTES.md) lists the game's formats and addresses.

## Credits

- Translation and hacking: shadwolf-labs.
- Subtitle font: DejaVu (see `tools/fonts/LICENSE_DEJAVU`).
- *Mobile Suit Gundam* © Sotsu Agency, Sunrise; game © 2002 Bandai.

This is an unofficial fan project, not affiliated with the rights holders. Please own the original game.

## Version history

- **1.1** (2026-12-30): fixed doubled, flickering subtitles in ten story scenes (the operators' and mechanics' last scenes
  and the endings), and moved the subtitles of those scenes away from the edge of the screen.
- **1.0** (2026-12-25): first release.
