# Technical notes - Kidou Senshi Gundam Senki: Lost War Chronicles (PS2, SLPS-25123)

First survey 2026-12-25 (from the Claude app, scripts in tools/survey/).

## Discs
- Both images: 2,857,795,584 bytes, 1,395,408 sectors; SYSTEM.CNF BOOT2 = cdrom0:\SLPS_251.23;1, VER 1.01, NTSC.
  Primary volume descriptors identical; 400 sampled 64 KB blocks compared, 1 differs - find what (boot program?
  a data file?). Checked against Redump: see below.
- Files: SLPS_251.23 (3,070,852), MODULES\ (21 IRX incl. USBMLOAD), ENVVAR\ENVVAR.LCK + HIDE\EV_HIDE.LCK,
  MB\FILES_R.LCK (1,385 bytes - probably the file list), **MB\GAME.MB** (373 MB, game data), **MB\STREAM.MB**
  (324 MB, voice/streams?), MB\OLM.MB (2.6 MB), **MB\MOVIE1-3.MB** (660 + 636 + 847 MB = movies), ZDUMMY.ZZZ (9.5 MB
  padding at the end).

## Text
- Program: ~336 Japanese strings (~5,200 characters), e.g. mobile suit names "ＭＳ－１４Ｇ　ゲルググ陸戦型", "ＭＳ－１８Ｅ　
  ケンプファー", "ＹＭＳ－１６Ｍ　ザメル", "ゲームオーバー", "クリア". Mission briefings, dialogue and menus are probably in
  GAME.MB (format unknown) and pictures.
- Voice: mission radio and briefings (STREAM.MB?) - subtitles where there is no text. Movies: ~2.1 GB in MOVIE*.MB.

## Related English work
- None found. (Its Federation story was later included in the PS3 "Gundam Side Stories" - Japanese only; an English
  fan guide covers the story - reference only.)

# Work by Claude Code (2026-12-25)

## Discs (checked in full)
- Both match Redump (libretro's copy of the database; redump.org refused the connection). Normal: CRC32 BB35BADD, MD5
  79217c41eb3f12c4bce145ae0770b4ba, SHA-1 f0394fc933f890e9a13e52cdeb688cb1b5b6c510. Limited Box: CRC32 1C8C6230, MD5
  6460c4a8888faa9b296b67a4a262ab43, SHA-1 b00dddf2621f4c7b7c677a052d39023a6fc06eb1.
- They differ in 33 sectors only: 0-11 (mastering), 261-282 and 304-309 (UDF dates, file name), 311 (SYSTEM.CNF names
  SLPS_251.23 / SLPS_251.22). Program and all data are identical and at the same places: one set of changes fits both.
- LBAs: program 312, FILES_R.LCK 1817, OLM 2357, GAME 3621, STREAM 185966, MOVIE1 344376, MOVIE2 666424, MOVIE3 977030,
  ZDUMMY.ZZZ 1390761 (9.5 MB of padding, free to use). Nothing we do moves a file.

## Containers and formats (tools/mb.py, xts.py, bnk.py)
- MB: "MB11CDVD", u32 count, u32 table bytes, u32 data offset, "ARCC", 44-byte entries (name[32], sector, size, extra). No
  compression or encryption of the data.
- XTS picture packs, BNK sprite rectangles: see the headers of tools/xts.py and tools/bnk.py. A menu text is one named
  rectangle of a picture; the program refers to it by name. "ace." files = a second set for a special version (Gundam Ace
  magazine); translated the same way.
- Voices: STREAM.MB *.adi = 24 kHz mono PS2 ADPCM with a header; movies: PSS, MPEG-2 + PCM 48 kHz (tools/audio_extract.py).

## Program
- The program file still holds the developers' function names (Ghidra reads them: out/ghidra/export). $gp 0x2E7670.
- Memory: C heap from 0x428F00 (only 8 KB used), the game's pools from 0x600000 (pxMemInit) -> 0x500000-0x5FFFFF is never
  used (zero in memory dumps): our block is loaded there by the program file's spare (empty) program header; in the file it
  lies over the symbol tables behind the loaded part, so the file keeps its size.
- Subtitles: tools/subs.py (three replaced "jal"s: MksMoviePlay_EasyRun, playPss's loadImage, paxMainDraw's paxVif1EndList).

## Whisper
- int8 is not supported on this graphics card (CUBLAS_STATUS_NOT_SUPPORTED): float16 only. The demo movies (gameplay, noise) make
  it invent text without voice detection.

### Speech and script (2026-12-25)
- English: `script/en/*.txt` (bri = briefings, ev1-5 = pilots, tbe/tbz = operators, movies). `python -X utf8 tools/script.py` makes
  script/subs/*.json (splits long lines, warns above 25 letters a second, lists lines marked `?` = heard doubtfully).
- Pilot clips ev_XXXnn: the same number means the same situation for everyone: 00 start, 01-04 attack cries, 05 hit, 06 shield lost, 07-10
  damage, 11-12 shot down, 13-14 enemy sighted, 15-16 comrade shot down, 17-20 enemy destroyed, 21-24 attack, 25+ special.
- game.olm holds the operators' tables (gmeve_*, form_voice_name); briefing.olm and title.olm use only tbe137-141, tbz141-145.
- na_ms = the gallery's narrator, who reads the profile text that is on the screen.
- Loading pictures (ld_bg_*, ld_nl_*): "XTS\0", 80-byte entries, 24-bit tiles; all English already. No movie has burned-in Japanese.
- Eleven movies are 720 x 480 (anie08, noel09, noel09t, rach09, yuki09, may07, jane09, ed_*), the rest 640 x 448. The game rounds the
  buffer width up to 64 (720 -> FBW 12); so must sub_movie (v1.0 rounded down: doubled text). PCSX2 shows the left 640 columns only;
  subtitles use the same place as in the 640-wide movies.
- Save states keep the old subtitle block: after a build, start the game afresh.
