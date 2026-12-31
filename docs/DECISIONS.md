# Decisions

User decisions are in docs/PLAN.md ("Decisions made by the user"). Decisions taken while working
unattended go here, each with how to reverse it.

1. **Voice subtitles** (2026-12-25): small white letters on a see-through black box, drawn over the finished picture. Menus and
   briefings: bottom centre. In missions: top centre, because the gauges fill the bottom. Reverse: PLACE in tools/subs.py.
2. **Rank names** in lists: Corporal, Sergeant, Sgt. Major, Warrant Officer, Ensign, Lieutenant, Captain, Major, Lt. Colonel,
   Colonel (the other Gundam glossaries call 中尉 and 大尉 both "Lieutenant"; a list of ranks needs different names).
   Reverse: RANK in script/pics.py.
3. **Staff and cast roll** left as it is: every name already stands there in Latin letters too.
4. **Title screen**: the logo is already English; only "Translation by shadwolf-labs" is added above the copyright line.
   Reverse: CREDIT in tools/pics.py.
5. **Character names**: Noel Anderson, Annie Brevig, Rachel Milsteen, Yuki Nakasato, May Kauwin, Jane Contie (the staff roll
   writes "Underson" and "Contie"). Reverse: docs/GLOSSARY.md and the script files.
6. **MS spellings in the menus** (Z'Gok, Hygogg, Efreet, Xamel ...) are the game's own Latin labels and are used in our text too.
7. **Gallery narration** (na_ms, 33 clips) has no subtitles: the voice reads the profile text that stands on the screen in English.
   Reverse: add the clips to script/en/.
8. **Tutorial and demo movies**: subtitles at the top left with a box, because the game display fills the bottom. Reverse: record() in tools/subs.py.
9. **720-wide movies** (2026-12-30): subtitles where the other movies have them (centre 320, last line ending at 424), because the right
   80 columns lie outside the picture. Reverse: record() in tools/subs.py.
