# Changelog

## 0.8.0

First public English patch for the Japanese PlayStation 2 disc SCPS-15110.

- Include the translated story and battle text, variable-width English font, menu graphics, tutorials and map labels from the local test series.
- Include the June classroom, mission and post-battle fixes from 0.1.122. Remove the virtual controller hooks from the player build.
- Support installation from the original ISO. The 0.1.x images were local test builds.

## 0.1.122 - 2026-12-23

Local English test build. [June 2 to June 7](docs/review-0.1.122.md) and [PINE captures](work/ui/screens-0.1.122.json).

- Translate the Homeroom banner, promotion and officer notices. Shorten the vote choices to keep both counts readable.
- Separate Area and Goal from mission details. Translate the combat unit, Yase River Trail, equipment, radio names and tactical map labels.
- Translate 165 map textures for units, facilities and terrain. Fit the grade abbreviation beside Assault.
- Translate the squad and enemy names in the battle reports and separate the operation from the result in War Update.
- Add a temporary PINE analog stick helper and a checkpoint replay tool. No release.

## 0.1.121 · 2026-12-23

Local English test build. June 1 retest (`docs/review-0.1.121.md`) · PINE screenshots (`work/ui/screens-0.1.121.json`)

- Translate the item pickup and pay rank, restore the four stat lookups and align the recovery columns.
- Keep the second surname inside the relationship panel. Use Switch on both report controls and clamp the item description background to its last texture row.
- Check five PINE checkpoints and correct the previous QA note about 211th.

## 2026-12-23 · 0.1.120 playtest

Played Kurano's June 1 opening through the June 2 transition via PINE. Logged findings and captures (`docs/day1-0.1.120.md`) with screen coordinates (`work/ui/qa-day1-0.1.120.json`). No ISO changes.

## 0.1.120 · 2026-12-22

Local English test build. Review (`docs/review-0.1.120.md`) · English gallery (spoilers) (`work/ui/english-gallery-0.1.120.html`) · Emulator checks (`work/ui/screens-0.1.120.json`)

- Reuse 207 English story captions from White Chapter 0.8.6 after matching the original graphics and timing files. Translate 34 battle labels on six sheets and update their packed copies.
- Translate 66 executable and battle text fields, including character histories, notices, mission types and Blue Chapter terrain labels.
- Add a cross-game comparison tool, a local story compiler and a searchable gallery decoded from the test ISO. Verify the patch reconstruction and cold boot in muted PCSX2. Story and battle scenes still need gameplay checks.

## 0.1.119 · 2026-12-22

Local English test build. Review (`docs/review-0.1.119.md`) · Emulator checks (`work/ui/screens-0.1.119.json`)

- Import both English bitmap fonts and the optical spacing table from White Chapter 0.8.6. Apply pair spacing to large text boxes and animated dialogue.
- Update dialogue width checks and temporary previews. Test both hooks with all printable pairs and check 196 character positions across the first two narration pages in muted PCSX2.

## 0.1.118 · 2026-12-22

Local English test build. Review (`docs/review-0.1.118.md`) · Emulator checks (`work/ui/screens-0.1.118.json`)

- Center the four opening dedication lines by visible width, even out letter spacing and bring each pair of lines closer together. Keep the wording and reveal sequence.
- Verify all 184 positions and widths in muted PCSX2, then check the following narration and Options preview. Verify the reconstructed ISO and retain ten deltas.

## 0.1.117 · 2026-12-21

Local English test build. NPC text (`work/translation/en/cs_npc.en.json`) · Repairs labels (`work/translation/en/ui/repairs.en.json`)

- Add 276 English fields across 25 compiled script slots and correct the tense in 11744:000057.
- Translate 54 Repairs labels on six textures while preserving 79 portraits. Translate three war graph labels and reposition five existing labels.
- Check the opening through the classroom results in muted PCSX2 and verify ISO reconstruction. The full event routes and physical hardware remain untested.

## 0.1.116 · 2026-12-21

Local English test build. Review (`docs/review-0.1.116.md`) · Emulator checks (`work/ui/screens-0.1.116.json`)

- Translate 274 prompts and choices across 38 daily scripts and the R1 heading. Shorten 26 long command labels.
- Add 40 result surnames inside the existing font allocation and verify the lookup instructions, references and script block sizes.
- Test the classroom, relationship results and both End Day branches. Record the remaining NPC pronoun and graphical text. Verify ISO reconstruction and retain ten deltas.

## 0.1.115 · 2026-12-21

Local English test build. Review (`docs/review-0.1.115.md`) · Emulator checks (`work/ui/screens-0.1.115.json`)

- Localized the Daily Report calendar and checked all 28 weekday and weather combinations. Verified June 1 on both report pages.
- Confirmed Options spacing and the revised Change footer. Captured remaining Japanese in relationship results, commands, End Day, Repairs and War Status.
- Verified 199,526 targets and the reconstructed ISO.

## 0.1.114 · 2026-12-21

Local English test build. Review (`docs/review-0.1.114.md`) · Emulator checks (`work/ui/screens-0.1.114.json`)

- Added 100 surname and given-name pairs and their reading fields. The glossary records the original pronunciations.
- Checked 199,515 targets and all 200 loaded names in both title and dedication states. Verified the reconstructed ISO.
- Updated the walking tool to detect a stale or incomplete name table before sending buttons.

## 0.1.113 · 2026-12-21

Local English test build. Review (`docs/review-0.1.113.md`) · Emulator checks (`work/ui/screens-0.1.113.json`)

- Added English lettering in 36 places across 17 backgrounds. Surveyed all 397 BUFF files and identified four duplicate cinematic wrappers.
- Checked the karaoke and graduation banners, Kiyomasa statue, snack label and school papers in temporary PCSX2 previews. All five background buffers matched the ISO.
- Verified original palettes and 138 block boundaries. The diner signs still need a visit during gameplay.

## 0.1.112 · 2026-12-21

Local English test build. Review (`docs/review-0.1.112.md`) · Emulator checks (`work/ui/screens-0.1.112.json`)

- Translated all 33 hangar help topics and 31 panel labels. Adjusted food counters, armor labels and the Change footer.
- Added a disposable help preview and checked seven samples in muted PCSX2. The longest description used six lines.
- Verified 199,115 targets and the reconstructed xdelta. Review and remaining tests (`docs/review-0.1.112.md`).

## 0.1.111 · 2026-12-21

Local English test build. Review (`docs/review-0.1.111.md`) · Emulator checks (`work/ui/screens-0.1.111.json`)

- Translated 26 textures inside five battle bundles, including a second command strip and HUD. Checked all 173 pictures and original compressed block boundaries.
- Restored Options label spacing in four fixed slots and added checks for all 14 setting combinations.
- Verified both text speeds in an emulator replay, the cold-boot menu data, the built ISO and the reconstructed patch.

## 0.1.110 · 2026-12-21

Local English test build. Review (`docs/review-0.1.110.md`) · Emulator checks (`work/ui/screens-0.1.110.json`)

- Translated the campus map title and all 26 live destinations, 19 activity labels and the empty-inventory notice. Checked location IDs and geometry.
- Added the school timetable and Roll of the Fallen heading. Corrected the spacing beside the trait values and R1 button.
- Replayed the classroom and map, inspected both ends of the destination list and verified the revised status screens. Tested a pending Options fix separately in temporary RAM. Verified the ISO and delta reconstruction.

## 0.1.109 · 2026-12-21

Local English test build. Review (`docs/review-0.1.109.md`) · Emulator checks (`work/ui/screens-0.1.109.json`)

- Added 18 provisional supplemental surnames to the display lookup. Preserved all original actor data.
- Checked all 1,201 display entries and four hooks. Added a stale font check for builds sharing the same CRC and directory.
- Verified ten English lesson results, the classroom HUD and five character tabs during play. Located the untranslated map and tested a fix in temporary RAM. Verified the local ISO and xdelta3 reconstruction.

## 0.1.108 · 2026-12-21

Local English test build. Review (`docs/review-0.1.108.md`) · Emulator checks (`work/ui/screens-0.1.108.json`)

- Translated 37 hangar, battle and deployment strings. Added 49 display mappings for terrain, Genju, skills and roles while retaining the original identifiers.
- Verified 28 table references, the enemy lookup data and all new targets in the ISO and cold title memory.
- Checked the rebuild, xdelta reconstruction, opening route, seven temporary narration proofs and Options guide. The actual menu and combat contexts still require playtesting.

## 0.1.107 · 2026-12-21

Local English test build. Review (`docs/review-0.1.107.md`) · Emulator checks (`work/ui/screens-0.1.107.json`)

- Added 205 battle labels in 24 graphics for the HUD, briefing, orders, unit status, tactical markers, operations, battlefields and results.
- Added a HUD glossary, narrow command lettering, result banner shading and checks for the raw palette block in PARTS2.
- Checked the decoded graphics and original file allocations. Verified the clean build, patch reconstruction, muted opening route and Options illustration. Live combat fit remains open.

## 0.1.106 · 2026-12-21

Local English test build. Review (`docs/review-0.1.106.md`) · Emulator checks (`work/ui/screens-0.1.106.json`)

- Added English training results, Yavanet lettering, the award heading and two chapter title variants. Matched class abbreviations across the three strips.
- Kept the original 16 compressed block boundaries across the five new graphics. Restored the previous 35 atlas hashes and added address diagnostics to the guide preview.
- Verified the clean build, delta reconstruction, decoded graphics and muted opening and guide checks. The shopping and training screens still need live testing.

## 0.1.105 · 2026-12-21

Local English test build. Review (`docs/review-0.1.105.md`) · Emulator checks (`work/ui/screens-0.1.105.json`)

- Translated 170 labels across 20 graphics, including the main equipment and weapon stats, mood badges, supplies and bulletin notices.
- Added a texture survey, palette handling per cell, a panel glossary and checks on pixels outside the edited regions. Preserved the original two-sector results graphic allocation.
- Verified all 55 atlases, the clean rebuild, the xdelta, muted title and opening route and the Options guide. The review records changes to antialiasing in earlier graphics.

## 0.1.104 · 2026-12-21

Local English test build. Review (`docs/review-0.1.104.md`) · Emulator checks (`work/ui/screens-0.1.104.json`)

- Translated 231 equipment and weapon fields shared by 302 catalog records. Preserved the separate stat keys and star grades.
- Added an ISO and title-state check for all 906 references, numeric fields and lookup records.
- Verified the rebuild, delta, muted boot, opening route, nine equipment previews and Options guide. Actual equipment menus still need testing.

## 0.1.103 · 2026-12-21

Local English test build. Review (`docs/review-0.1.103.md`) · Emulator checks (`work/ui/screens-0.1.103.json`)

- Added 242 combat and hangar fields and a glossary of 15 battlefields. Checked the shared pilot and sniper text and preserved separate widgets for mission figures.
- Verified 73 native table pointers, three display-only upgrades and the loaded mission text in PCSX2. The final packing leaves 168 bytes in the mission pools and 1,508 in the font label bank.
- Clean rebuild and xdelta3 checks passed. Checked the Kurano opening, ten temporary previews and the Options guide. Live combat and console testing remain open.

## 0.1.102 · 2026-12-21

Local English test build. Review (`docs/review-0.1.102.md`) · Emulator checks (`work/ui/screens-0.1.102.json`)

- Translated 14 postwar outcomes and 76 related report, save, inventory and daily-life fields. Added Operation Silver Ring and Killing Maker to the glossary.
- Moved nine outcome strings inside existing ELF text allocations. Checked all 90 fields in a fresh title capture and verified the five neighboring card notices.
- Verified a clean rebuild, xdelta3 reconstruction, the Kurano opening, ten temporary previews and the Options guide. Actual endings and PS2 testing remain open.

## 0.1.101 · 2026-12-21

Local English test build. Review (`docs/review-0.1.101.md`) · Emulator checks (`work/ui/screens-0.1.101.json`)

- Added 134 English fields for saves, morning deliveries, plans, day-end reports, school announcements, travel and relationships.
- Repacked the 72 relationship labels inside the existing overlay. Checked all 108 references both on disc and in the running game. The debug controller rejects a stale daily overlay.
- Verified a clean rebuild, xdelta3 reconstruction, the Kurano opening, eight narration previews and the Options guide. No memory card writes tested.

## 0.1.100 · 2026-12-21

Local English test build. Review (`docs/review-0.1.100.md`) · Emulator checks (`work/ui/screens-0.1.100.json`)

- Translated 206 battle overlay fields, including 14 event pages, mission conditions, briefing controls, roles and support orders.
- Added an event assembler and checks for the original pointer table, name placement, untouched bytes, text bounds and duplicate objectives.
- Verified a clean rebuild and xdelta3 reconstruction, the Kurano opening, nine narration previews and the Options guide. Combat and PS2 hardware testing remain open.

## 0.1.99 · 2026-12-21

Local English test build. Review (`docs/review-0.1.99.md`) · Emulator checks (`work/ui/screens-0.1.99.json`)

- Translated the last 1,188 pilot messages in BMSGC64–72. All 10,145 battle records in the DBX inventory now have English targets. Tracked the separate narration and menus in the battle overlay.
- Updated the battle glossary, debug guide and guide preview. Checked the opening, nine sample exchanges and Options in muted PCSX2.
- Verified the clean rebuild and xdelta reconstruction. Retained one test ISO and ten patches.

## 0.1.98 · 2026-12-21

Local English test build. Review (`docs/review-0.1.98.md`) · Emulator checks (`work/ui/screens-0.1.98.json`)

- Translated 1,188 messages in BMSGC55–63, from Tomomi Tsujino to Eris Yamamoto. The battle inventory now has 8,957 of 10,145 fields in English.
- Checked the opening, nine temporary dialogue previews and the Options illustration in muted PCSX2. Updated the guide preview and debug notes for this capture.
- Verified the clean rebuild and xdelta reconstruction. Kept one test ISO and ten patches.

## 0.1.97 · 2026-12-21

Local English test build. Review (`docs/review-0.1.97.md`) · Emulator checks (`work/ui/screens-0.1.97.json`)

- Translated all 1,320 battle messages in BMSGC45–54, from Kaen Yuki to Hirokazu Takeda. The battle inventory now has 7,769 of 10,145 fields in English.
- Checked ten pilot previews, the opening and the Options guide in muted PCSX2. Updated the guide preview's state check and debug notes.
- Verified the clean rebuild and xdelta reconstruction. Retained the latest ISO and ten patches.

## 0.1.96 · 2026-12-21

Local English test build. Review (`docs/review-0.1.96.md`) · Emulator checks (`work/ui/screens-0.1.96.json`)

- Added 1,320 reviewed combat lines from BMSGC35–44. The audit now reports 6,449 battle messages and 194,294 total targets.
- Updated the guide replay for this version and added a repeated-name example to the debug guide.
- Verified the clean rebuild, xdelta reconstruction, muted cold boot, ten temporary dialogue previews and the Options illustration.

## 0.1.95 · 2026-12-21

Local English test build. Review (`docs/review-0.1.95.md`) · Emulator checks (`work/ui/screens-0.1.95.json`)

- Replaced the red Japanese title lettering with the English name in the disc font. Recorded the texture and screen positions.
- Added 660 reviewed battle messages from BMSGC30–34 and glossary entries for the Wendy System and Radiance. The audit now reports 5,129 battle messages and 192,974 total targets.
- Verified a clean rebuild, xdelta reconstruction, the title and opening on muted PCSX2, five text previews and the Options illustration.

## 0.1.94 · 2026-12-21

Local English test build. Review (`docs/review-0.1.94.md`) · Emulator checks (`work/ui/screens-0.1.94.json`)

- Added 1,320 reviewed messages from BMSGC20–29. The audit now counts 4,469 battle fields and 192,314 targets overall.
- Added the pilot vision to the battle glossary and updated the tutorial preview for this build.
- Verified the clean rebuild, xdelta reconstruction, muted opening route, ten temporary dialogue previews and the Options illustration.

## 0.1.93 · 2026-12-21

Local English test build. Review (`docs/review-0.1.93.md`) · Emulator checks (`work/ui/screens-0.1.93.json`)

- Translated and reviewed 1,320 more combat messages in BMSGC10–19. The audit covers 190,994 English targets, including 3,149 battle fields.
- Added 37 padded and four plain stat labels. Verified the classroom fix with the new `class_preview.py` replay tool.
- Checked the clean rebuild, xdelta reconstruction, muted cold boot, nine temporary dialogue samples and the Options illustration.

## 0.1.92 · 2026-12-21

Local English test build. Review (`docs/review-0.1.92.md`) · Emulator checks (`work/ui/screens-0.1.92.json`)

- Translated 1,327 character messages in BMSGC00–09 and 138 notifications, results and deployment messages. Resolved Hecatoncheir’s designation from the briefing. Extended extraction and the asset checks to 77 battle files.
- Verified 189,674 targets, a clean rebuild and delta reconstruction. The battle count is 1,829 of 10,145. An unconfirmed test file remains outside this count.
- Checked the opening through the first lesson and nine temporary message layouts. Identified three padded class result labels and tested a fix in RAM only. Added a directory check for older states to the controller tool.

## 0.1.91 · 2026-12-21

Local English test build. Review (`docs/review-0.1.91.md`) · Emulator checks (`work/ui/screens-0.1.91.json`)

- Added English for the 364 shared combat messages and a battle glossary (`work/glossary/battle.json`). The DBX parser and coverage audit now track all 10,007 message fields, including seven second speakers.
- Split the final Sony and Bandai credits after the old line touched the character art. Checked the new ending in the game’s staff scene. Rechecked the opening, seven sample messages in the narration window and the Options illustration in muted PCSX2.
- Verified 188,209 targets, a clean rebuild and xdelta reconstruction. The remaining 9,643 character battle lines, live combat display, native menus, HUD and graphical text need further work.

## 0.1.90 · 2026-12-21

Local English test build. Review (`docs/review-0.1.90.md`) · Emulator checks (`work/ui/screens-0.1.90.json`)

* Localized all 397 staff roll entries, including one cast line missed by the CP932 round-trip filter. Some staff name readings are provisional.
* Added a dedicated scroll parser, ISO validation and a PINE preview after protagonist selection. Verified the rebuild, delta and scroll through the return to narration. The copyright line touches the model.
* Identified 10,007 separate battle messages for translation across 74 DBX files.

## 0.1.89 · 2026-12-21

Local English test build. Review (`docs/review-0.1.89.md`) · Emulator checks (`work/ui/screens-0.1.89.json`)

* Revised 17 records for long names, pauses, clarity and fit. Restored the apology, the kiss and the on-screen star field.
* Added the roster and item model to the default layout check. The separate 20-W stress test still flags 154 cases. Updated the guide preview to find a moving background argument.
* Verified the full rebuild, delta and assets. Reached the dedication, checked nine narration previews and matched 20 Options tile samples.

## 0.1.88 · 2026-12-21

Local English test build. Review (`docs/review-0.1.88.md`) · Emulator checks (`work/ui/screens-0.1.88.json`)

* Translated the last 6,357 extracted dialogue rows and 16 compiled fields for dates, missed meetings, activities and farewells. All 174,336 extracted dialogue rows now have English targets. Menus, HUD, staff and artwork still need separate checks.
* Corrected five Saito speaker labels in the extractor. Checked substitutions, page height, all nine destination choices and seven ticket conditions.
* Verified the rebuild and delta, booted through the dedication, previewed nine date passages and checked the Options tutorial. Updated the guide tool to identify the background argument when more than one string object matches.

## 0.1.87 · 2026-12-21

Local English test build. Review (`docs/review-0.1.87.md`) · Emulator checks (`work/ui/screens-0.1.87.json`)

* Translated the TV menu, status, results, special prompts and all 17 broadcasts. Added 4,381 dialogue rows and 12 compiled fields. The dialogue audit covers 167,979 of 174,336 rows (96.35%). Only CS040 remains in that inventory.
* Added the TV serial glossary (`work/glossary/tv_serials.json`), a preview of the selected program and a page check that counts lines across source comments. Split one long passage in the Sea Parade March finale.
* Preserved both files’ original disc allocations. The live TV screen, broadcast scheduling, long-page rendering and physical PS2 still need testing.

## 0.1.86 · 2026-12-21

Local English test build. Review (`docs/review-0.1.86.md`) · Emulator checks (`work/ui/screens-0.1.86.json`)

* Translated all 7,043 rows of CS117 and CS045 and 34 compiled prompts and destination labels. Dialogue coverage is now 163,598 of 174,336 rows (93.84%). CS040 and CS130 remain.
* Corrected the displayed destination, missing guest and player refusals. Preserved the original ticket checks and background keys. Added a pause for Scipio’s invitation.
* Checked both 69-character name tables, the destination order and the packed script fields. Sunday outings and the updated menus still need live play and hardware testing.

## 0.1.85 · 2026-12-21

Local English test build. Review (`docs/review-0.1.85.md`) · Emulator checks (`work/ui/screens-0.1.85.json`)

* Translated 6,328 karaoke bar and 6,247 group karaoke rows, including invitations, songs, the King’s Game and balloon roulette. There are 17,781 dialogue rows left across four files.
* Translated 162 compiled fields. Added caller names, guest and paired speaker labels, participant checks and pauses for two-name results.
* Reallocated two sectors inside CSPCAQA while retaining its disc allocation and 16 decoded windows. Verified the packed data, the clean rebuild and xdelta reconstruction. Physical hardware and live karaoke branches still need tests.

## 0.1.84 · 2026-12-21

Local English test build. Review (`docs/review-0.1.84.md`) · Emulator checks (`work/ui/screens-0.1.84.json`)

* Translated the love triangle confrontation, second chances, breakups and Hara's special ending. Added 2,433 rows and seven menu fields. Dialogue coverage is 143,980 of 174,336 rows (82.59%).
* Added 130 choices assembled from the first rival's surname and corrected six references to a departed speaker for display. Checked 1,070 pages and four response captions.
* Verified a full rebuild, xdelta3 reconstruction, the muted PCSX2 opening and nine temporary narration previews. Live branches, menu rendering in the scene and real PS2 hardware remain untested. No release.

## 0.1.83 · 2026-12-21

Local English test build. Review (`docs/review-0.1.83.md`) · Emulator checks (`work/ui/screens-0.1.83.json`)

* Added 788 rumor and warning rows, 1,357 karaoke rows and nine compiled strings. Dialogue coverage is now 141,547 of 174,336 rows (81.19%).
* Bound the karaoke caller, translated the genre list and separated the display caption from the background lookup. Checked the five sound cues, Enka comparison and compiled block boundaries.
* Verified the rebuilt ISO, xdelta reconstruction, muted PCSX2 opening and nine temporary dialogue previews. Live branches, including the rumor warning speaker assignments, and real PS2 hardware still need testing. No release.

## 0.1.82 · 2026-12-20

Local English test build. Review (`docs/review-0.1.82.md`) · Emulator checks (`work/ui/screens-0.1.82.json`)

- Added 3,498 dialogue rows for flirting, working together and walking home, including the lullaby scene with Eris. Translated 15 compiled fields and generated 140 named work and home menu labels.
- Bound the caller's name in two animal invitations. Fixed the second name on two CS079 lines. Added a pause and checked 2,146 pages.
- Verified the image and xdelta3 reconstruction. Checked 960 labels in muted PCSX2, the opening, ten sample pages and the Options illustration. Live events and PS2 hardware still need testing.
- English targets cover 139,402 of 174,336 dialogue rows (79.96%). Another 34,934 rows remain in nine scripts. No release.

## 0.1.81 · 2026-12-20

Local English test build. Review (`docs/review-0.1.81.md`) · Emulator checks (`work/ui/screens-0.1.81.json`)

- Translated 4,240 rows covering walking together, fetching supplies, cheering someone up, gifts, trades and requests for items. Added 25 compiled strings and checked selection order against the dialogue.
- Restored one incomplete gift placeholder for display. Added 32 line wraps and six trade pauses for long names. All 2,465 pages passed the three-line check.
- Verified the full image and its xdelta3 reconstruction. Checked the opening, ten sample pages and the Options illustration through muted PCSX2 and PINE. Live interactions and real hardware remain untested.
- English targets now cover 135,904 of 174,336 extracted dialogue rows (77.96%). Another 38,432 remain in 12 scripts. No release.

## 0.1.80 · 2026-12-20

Local English test build. Review (`docs/review-0.1.80.md`) · Emulator checks (`work/ui/screens-0.1.80.json`)

* Added CS080 Sunday outings and CS082 dates, including 1,656 dialogue rows and Toshiro's alternate meeting instructions. Checked all 968 pages and both location substitutions.
* Verified the full rebuild and xdelta3 reconstruction. Tested the opening and nine temporary text previews in muted PCSX2. Fixed the tutorial preview's handling of duplicate pointers and verified all 20 samples from the Options illustration.
* English targets cover 131,664/174,336 extracted dialogue rows (75.52%). Another 42,672 rows remain in 18 scripts, plus UI and graphics. Live scheduling and physical hardware still need testing. No release.

## 0.1.79 · 2026-12-20

Local English test build. Review (`docs/review-0.1.79.md`) · Emulator checks (`work/ui/screens-0.1.79.json`)

* Added 5,120 strategy meeting rows, 35 compiled strings and five separate English menu headings. Added checks for paired names, agenda choices, votes and uniform orders.
* Verified the full rebuild and xdelta3 reconstruction. Reached the dedication in muted PCSX2 and checked ten temporary text previews and the Options illustration. The live meeting and physical PS2 still need testing.
* English targets cover 130,008/174,336 extracted dialogue rows (74.57%). Another 44,328 rows remain in 20 scripts, plus UI and graphics. No release.

## 0.1.78 · 2026-12-20

Local English test build. Review (`docs/review-0.1.78.md`) · Emulator checks (`work/ui/screens-0.1.78.json`)

* Added 600 CS064 dialogue rows, the generic socks fallback and 32 diagnostic gift categories. Bound the names in three animal replies and checked the 381 pages against the item and name glossaries.
* Added `python tools/audit.py --remaining`, expanded the stale-state checks in the controller tool and verified the opening in muted PCSX2. A complete rebuild and xdelta3 reconstruction both matched.
* English targets now cover 124,888/174,336 extracted dialogue rows (71.64%). Another 49,448 rows in 21 scripts remain, plus other UI and graphics. The live gift events and physical hardware still need testing. No release.

## 0.1.77 · 2026-12-20

Local English test build. Review (`docs/review-0.1.77.md`) · Emulator checks (`work/ui/screens-0.1.77.json`)

* Added 1,248 CS090 rows and six display fields. Repaired animal names, the direction of one threat and two counteroffer references. Kept the existing script offsets in the compiled archive.
* Checked 751 pages and 22 menu entries, verified the full rebuild against the image, reconstructed it with xdelta3 and checked the muted opening and nine sample pages. The live duel and real hardware remain untested.
* 124,288/174,336 dialogue rows (71.29%) have English targets. Another 50,048 in 22 scripts remain, plus other UI and graphics. No release.

## 0.1.76 · 2026-12-20

Local English test build. Review (`docs/review-0.1.76.md`) · Emulator checks (`work/ui/screens-0.1.76.json`)

* Added 2,290 CS139 lines and 16 bowling menu fields. Bound the animal caller before the partner invitation and checked the relocated script.
* Checked 1,044 pages, booted the muted ISO through June 1, inspected nine text previews and verified the Options lesson after fixing the background path search. Reconstructed the ISO from xdelta3.
* Dialogue coverage reached 123,040/174,336 (70.58%). Another 51,296 rows remain in 23 scripts, plus menus and graphical text. Live bowling still needs testing. No release.

## 0.1.75 · 2026-12-20

Local English test build. Review (`docs/review-0.1.75.md`) · Emulator checks (`work/ui/screens-0.1.75.json`)

* Translated 1,317 lunch rows, 1,540 bowling rows and nine meal selection fields. Added the caller name binding before the CS140 bowling invitation and kept the partner's separate name for the results.
* Checked 1,533 dialogue pages, 16 compiled archive block boundaries and all nine meal fields. Verified xdelta3 reconstruction and kept the newest ISO with patches 0.1.66 through 0.1.75.
* Dialogue coverage reached 120,750/174,336 (69.26%). There are 53,586 rows left across 24 files. No release.

## 0.1.74 · 2026-12-20

Local English test build. Review (`docs/review-0.1.74.md`) · Emulator checks (`work/ui/screens-0.1.74.json`)

* Translated all 1,581 CS100 breakup rows, including both viewpoints in the refusal ending. Checked the 11 participant bindings, seven sections, 71 page markers and 743 pages with long names.
* Added optional reuse of unchanged compressed files in incremental builds. Verified the result against a full repack and xdelta3 reconstruction. Kept the newest ISO and patches 0.1.65 through 0.1.74.
* Dialogue coverage is 117,893/174,336 (67.62%). There are 56,443 rows left across 26 files. No release.

## 0.1.73 · 2026-12-20

Local English test build. Review (`docs/review-0.1.73.md`) · Emulator checks (`work/ui/screens-0.1.73.json`)

* Translated 126 school and training menu fields and 540 label placements across 48 images. All 101 tutorial illustrations on disc have English labels.
* Restored three Circle icons, grouped squad names and added 26 pauses. Checked 2,465 existing dialogue rows for fit, 11 menu switches and 195 illustrated calls. Viewed 14 temporary previews in muted PCSX2. The five absent Animal Care backgrounds are still unlisted.
* Dialogue coverage remains 116,312/174,336 (66.72%). Verified xdelta3 reconstruction and kept patches 0.1.64 through 0.1.73. No release.

## 0.1.72 · 2026-12-20

Local English test build. Review (`docs/review-0.1.72.md`) · Emulator checks (`work/ui/screens-0.1.72.json`)

* Translated 857 label placements across all 53 combat guide illustrations found on the disc. Added a compact variable-width font and a compiler for tiled TIM2 backgrounds.
* Kept every palette, header, archive offset and compressed block boundary. Checked all 53 decoded textures and tested 15 with their guide dialogue in a temporary PCSX2 scene via PINE. Live combat UI, guide navigation and TV readability still need testing.
* Dialogue coverage remains 116,312/174,336 (66.72%). Verified xdelta3 reconstruction and kept patches 0.1.63 through 0.1.72. No release.

## 0.1.71 · 2026-12-20

Local English test build. Review and edited IDs (`docs/review-0.1.71.md`) · UI checks (`work/ui/screens-0.1.71.json`)

* Translated the combat guide's 1,637 dialogue rows and 61 compiled fields. Added a combat glossary (`work/glossary/combat.json`), verified nine choice menus and checked 726 pages including 135 individual button glyphs.
* Added a reader for all 53 combat lesson backgrounds on this disc. Indexed the original artwork and six unresolved references. Japanese text within the artwork still needs translation.
* Reached 116,312/174,336 dialogue rows (66.72%). The muted PCSX2 boot matched 820 labels and four hook sites. Check live guide navigation, input descriptions, extra pauses and the shorter archive member on physical hardware.
* Verified xdelta3 reconstruction and kept patches 0.1.62 through 0.1.71. No release.

## 0.1.70 · 2026-12-20

Local English test build. Review and edited IDs (`docs/review-0.1.70.md`) · Screen index (`work/ui/screens-0.1.70.json`)

* Added 3,978 dialogue rows in CS132, CS134, CS135 and CS023 plus 42 compiled fields. Covered individual and group dinners, restaurant choices, guest lists and Sunday plans.
* Corrected 14 substitutions at insertion and set the group dinner host. Tested all 69 character keys in the compiled guest lists. Extended compression search for oversized blocks while retaining the existing disc layout.
* Verified 114,675/174,336 dialogue records (65.78%). No new layout warnings. The muted PCSX2 title matched 820 display labels and four hook sites. Live payments, appointments and PS2 hardware remain unverified.
* Verified xdelta3 reconstruction and kept patches 0.1.61 through 0.1.70.

## 0.1.69 · 2026-12-20

Local English test build. Review and edited IDs (`docs/review-0.1.69.md`) · Title and layout samples (`work/ui/screens-0.1.69.json`)

* Translated 1,319 CS032 group lunch rows, 26 compiled menu fields and 38 dining labels and descriptions. Repaired six animal name substitutions on insertion.
* Added a guest-list interpreter for the compiled ISO script. Checked the full cast, three entry states and groups of up to five. Verified 820 display labels and four hook sites from a muted PCSX2 title capture.
* Reached 110,697/174,336 extracted dialogue rows (63.50%). All 167 existing layout warnings are outside this batch. Live selection, inventory effects and PS2 hardware remain unverified.
* Verified sections, endings, assets, the ISO audit and xdelta3 reconstruction. Retained patches 0.1.60 through 0.1.69.

## 0.1.68 · 2026-12-20

Local English test build. Review and edited IDs (`docs/review-0.1.68.md`) · Title and layout samples (`work/ui/screens-0.1.68.json`)

* Translated 529 CS033, 1,140 CS034 and 1,921 CS042 rows covering awkward chats, arguments, apologies and breakups. Added three local topic labels and restored two broken topic substitutions during insertion.
* Added three-line checks per speaker and expanded chat testing to 4,957 rows. Verified the cold boot and 783 labels through muted PCSX2 and PINE. Live branch selection and physical PS2 tests remain open.
* Reached 109,378/174,336 extracted dialogue rows (62.74%). The 167 existing layout warnings are outside the new scripts.
* Verified sections, endings, assets, the ISO audit and xdelta3 reconstruction. Retained patches 0.1.59 through 0.1.68.

## 0.1.67 · 2026-12-20

Local English test build. Review and edited IDs (`docs/review-0.1.67.md`) · Title and layout samples (`work/ui/screens-0.1.67.json`)

* Translated 600 CS001 and 767 CS035 chat rows, plus 103 compiled menu and topic entries. Kept the original topic keys for selection and comparisons.
* Added a read-only RAM check and chat samples to the page preview. Matched 783 labels and four hook sites, tested all 20 substitutions and inspected five temporary text windows in PCSX2. The live topic picker and physical PS2 still need testing.
* Reached 105,788/174,336 extracted dialogue rows (60.68%). No new width warnings. The earlier 167 remain.
* Verified sections, endings, assets, the ISO audit and xdelta3 reconstruction. Retained patches 0.1.58 through 0.1.67.

Local debug image · 3,284,795,392 bytes · PCSX2 active ELF CRC `3BF634DB`

SHA-256 `d18f6a00c204426155cdee22f32b3c5514a3f5319b2bc6868fd3aca8cafbcf7a`

## 0.1.66 · 2026-12-20

Local English test build. Review and edited IDs (`docs/review-0.1.66.md`) · Gameplay screenshots (`work/ui/screens-0.1.66.json`)

* Translated 412 inspection and TV guide rows and 30 compiled display strings. Added a TV title glossary (`work/glossary/tv_titles.json`) and corrected nine speaker cues.
* Fixed walking HUD placement. Verified Village Center and School Road in muted PCSX2 and measured both with `tools/hud_fit.py`. Selected the second English introduction option and continued homeroom.
* Reached 104,421/174,336 extracted dialogue rows (59.90%). The 167 previous layout warnings remain. Inspections, TV listings, other branches and physical hardware still need testing.
* Verified sections, endings, assets, ISO coverage and xdelta3 reconstruction. Retained patches 0.1.57 through 0.1.66.

Local debug image · 3,284,795,392 bytes · PCSX2 active ELF CRC `3BF634DB`

SHA-256 `f201faa0e90ae9ff393007a6f90ee75772120d6c72a8c51191f37bc1372055f5`

## 0.1.65 · 2026-12-20

Local English test build. Review and edited IDs (`docs/review-0.1.65.md`) · Live screenshots (`work/ui/screens-0.1.65.json`)

* Translated all 1,457 dialogue records in CS150, including regional briefings, Kaen's scenes, the island evacuation and Zengyo's orders. Corrected four local speaker annotations and added the briefing glossary (`work/glossary/briefings.json`).
* Tested Osako's first homeroom on the Stargazing route with Kurano. The introduction menu is still Japanese. Village Center and School Road extend past the right edge of the HUD.
* Dialogue coverage reached 104,009/174,336 (59.66%). All 167 existing dialogue width warnings are outside this script. The 34,816-byte member now occupies one compressed block. Physical PS2 compatibility remains untested.
* Verified sections, endings, assets, the image audit and xdelta3 reconstruction. The ten local patches span 0.1.56 through 0.1.65.

Local debug image · 3,284,795,392 bytes · PCSX2 active ELF CRC `1FF62491`

SHA-256 `5b23c32839c90bb03808c9dfc95029b08062610072c8d04da91eb33a03b5f038`

## 0.1.64 · 2026-12-20

Local English test build. Review (`docs/review-0.1.64.md`) · Edited IDs (`docs/edits-0.1.64.md`)

* Integrated 5,909 dialogue rows for joint study, training, skill lessons and group bowling. Revised 589 draft rows, including the instructor and skill in the learning notice.
* Added separate layout samples for learning and leveling up, and 13 line breaks for long names and skill labels. No new layout warnings. The 167 earlier warnings remain open.
* Verified the four rebuilt archive members and their directory entries. The executable is unchanged from 0.1.63. Dialogue coverage reached 102,552/174,336 (58.82%). Physical PS2 testing remains open.
* Reconstructed the image with xdelta3 and verified its SHA-256. Retained patches for 0.1.55 through 0.1.64.

Local debug image · 3,284,795,392 bytes · PCSX2 active ELF CRC `1FF62491`

SHA-256 `56531b98b39e521042569c71a657864f86ac0d9b50f340376f48b10b4f031c76`

## 0.1.63 · 2026-12-18

Local English test build. Review (`docs/review-0.1.63.md`)

* Translated 6,132 dialogue rows across CS013, CS043, CS070, CS152, and CS153 (unsolicited advice, sweet-talk, confessions, and the School Guide / trait guide videos).
* Added an automatic optimal LZSS (`vwf.compact`) fallback in `build.py` when fast compression exceeds a member's sector allocation (`CS153TXT.BIN` fits within 14,336 bytes). Zero new layout warnings across all 6,132 rows.
* Verified all localized assets, archive packing, and VCDIFF reconstruction. Dialogue coverage reached 96,643/174,336 (55.44%).

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `80FC5347`

SHA-256 `901a21253841b37870e1f102b60a5e0e5e2739004b71f7e59e7f262c91c15541`

## 0.1.62 · 2026-12-18

Local English test build. Review (`docs/review-0.1.62.md`)

* Translated 2,229 dialogue rows across CS056 and CS089 (sweet-talk/intimacy and intimidation/duels/wagers).
* Registered both members for deterministic multi-token wrapping in `hint_display.py` and added item/character sample tokens in `cs_actions.py`. Zero new layout warnings across all 2,229 rows.
* Verified all localized assets, archive packing, and VCDIFF reconstruction. Dialogue coverage reached 90,511/174,336 (51.92%).

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `80FC5347`

SHA-256 `3124eb328a4d8b0f87940ad8326b645bd8d8bcae35ef85de51b9d4b16b5fe319`

## 0.1.61 · 2026-12-17

Local English test build. Review (`docs/review-0.1.61.md`)

* Translated 4,616 dialogue rows across CS005, CS044, CS054, CS065, and CS092 (confession replies, dated group announcements, jealousy explosion, romantic intimacy, and cheering up).
* Registered multi-token wrapping in `hint_display.py` and date/character sample tokens in `cs_actions.py`. Zero new layout warnings across all 4,616 rows.
* Verified all localized assets, archive packing, and VCDIFF reconstruction. Surpassed 100,000 total targets (100,586) and 50% dialogue coverage (88,282/174,336, 50.64%).

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `80FC5347`

SHA-256 `a6a2e569b74bd9ad76b4cff98d36de2bfcd7731d64b89a5c2b2b76a0547a79a4`

## 0.1.60 · 2026-12-17

Local English test build. Review (`docs/review-0.1.60.md`)

* Translated 4,139 dialogue rows across CS027, CS036, CS106, CS107, and CS114 (cheering on/teasing, snide remarks, mediation requests, and walking to class/handmade gifts).
* Registered multi-token wrapping in `hint_display.py` and item/character sample tokens in `cs_actions.py`. Zero new layout warnings across all 4,139 rows.
* Verified all localized assets, archive packing, and VCDIFF reconstruction. Dialogue coverage reached 83,666/174,336 (47.99%).

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `80FC5347`

SHA-256 `e35658e5bc44847ad1cb9f8f1c20c978985b630ed2c292178656e5933a79763c`

## 0.1.59 · 2026-12-17

Local English test build. Review (`docs/review-0.1.59.md`)

* Translated 3,544 dialogue rows across CS011, CS101, CS102, CS110, and CS156 (cold-shoulder complaints, borrowing/repaying money, apologies/forgiveness, and asking where someone went).
* Registered multi-token wrapping in `hint_display.py` and yen/place sample tokens in `cs_actions.py`. Zero new layout warnings across all 3,544 rows.
* Verified all localized assets, archive packing, and VCDIFF reconstruction. Dialogue coverage reached 79,527/174,336 (45.62%).

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `80FC5347`

SHA-256 `997724d80e7bd3d4e72968f133217a412715cce2dd97a8d7e7c89ff31c77147f`

## 0.1.58 · 2026-12-17

Local English test build. Review (`docs/review-0.1.58.md`)

* Translated 1,995 dialogue rows across CS022, CS067, and CS088.
* Registered all three members for deterministic multi-token wrapping in `hint_display.py`. Zero new layout warnings across all 1,995 rows.
* Verified all localized assets, archive packing, and VCDIFF reconstruction. Dialogue coverage reached 75,983/174,336 (43.58%, under 100,000 remaining).

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `80FC5347`

SHA-256 `37ff1aac2ef3ad281f3de911b39a410867b5def612039ed43946076a099e675e`

## 0.1.57 · 2026-12-17

Local English test build. Review (`docs/review-0.1.57.md`)

* Translated 2,809 dialogue rows across CS062, CS074, CS086, CS087, and CS151 (single-status gossip, private talk, private-life and romantic-conduct warnings, and cemetery vows/cheering up).
* Registered all five members for deterministic multi-token wrapping in `hint_display.py`. Zero new layout warnings across all 2,809 rows.
* Verified all localized assets, archive packing, and VCDIFF reconstruction. Dialogue coverage reached 73,988/174,336 (42.44%).

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `80FC5347`

SHA-256 `14426b40a01d7fef3179525aea821ce31ddb5e516e8d77081cafabca27ce4e06`

## 0.1.56 · 2026-12-17

Local English test build. Review (`docs/review-0.1.56.md`)

* Translated 2,573 dialogue rows across CS016, CS039, CS063, CS073, and CS099 (watching someone, heartfelt praise, romantic gossip, hugging, and work-advice requests).
* Added deterministic multi-token line wrapping in `hint_display.py` for CS scripts with two or more runtime names. Zero new layout warnings across all 2,573 rows.
* Verified all localized assets, archive packing, and VCDIFF reconstruction. Dialogue coverage reached 71,179/174,336 (40.83%).

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `80FC5347`

SHA-256 `7d41a5dd2aead9496f7654bce4d9dde4a9461eb479f409e0d9bc90d6d0842fbf`

## 0.1.55 · 2026-12-17

Local English test build. Review (`docs/review-0.1.55.md`)

* Translated 2,353 dialogue rows across CS002, CS026, CS072, CS097, and CS098 (calling someone cute, asking what they're doing, kissing, and two advice-request scripts).
* Added controlled line wraps in `hint_display.py` for two-name narration lines. Zero new layout warnings across all 2,353 rows.
* Verified all localized assets, archive packing, and VCDIFF reconstruction. Dialogue coverage reached 68,606/174,336 (39.35%).

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `80FC5347`

SHA-256 `dddca9200b7cfea1cd52f26a1ab5b07e0ab21633faa253850b154761c4a2651b`

## 0.1.54 · 2026-12-17

Local English test build. Review (`docs/review-0.1.54.md`)

* Translated 1,805 dialogue rows across CS007, CS037, CS055, CS066, and CS071 (complaining about a disliked person, insults, comforting after a setback, asking if animals can talk, and blowing in someone's ear).
* Added three controlled line wraps in `hint_display.py` for two-name narration lines. Zero new layout warnings across all 1,805 rows.
* Verified all localized assets, archive packing, and VCDIFF reconstruction. Dialogue coverage reached 66,253/174,336 (38.00%).

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `80FC5347`

SHA-256 `4b6c06a0a9a3f4171420a401f8002ae14f6cc067246e7e03a56fb4dac2e4c952`

## 0.1.53 · 2026-12-16

Local English test build. Review (`docs/review-0.1.53.md`)

* Translated 32 compiled timetable and attended-class menu fields in CSPCAQA slot 126, preserving the internal PE cause keys.
* Translated 327 scare-reaction dialogue rows in CS009 (member 11737) and 164 map, sign, and UI area labels.
* Verified all localized assets, 16 compiled blocks, and VCDIFF reconstruction. Dialogue coverage reached 64,448/174,336 (36.97%).

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `80FC5347`

SHA-256 `64a955a660daa012427ff0f794bd4d3bd08724d02a849fc8a7eb64d9e0026bff`

## 0.1.52 · 2026-12-16

Local English test build. Review (`docs/review-0.1.52.md`) · Screen measurements (`work/ui/screens-0.1.52.json`)

* Translated 247 rows in CS105 and 42 compiled menu and result fields. Preserved the internal keys for skill and stat orders.
* Added walk.py for timed controller input, captures and checkpoints. Played through Kurano's first morning and checked 13 separate layout proofs. The training order branches still need a gameplay test.
* Verified the archive, cold boot and xdelta reconstruction. Retained the ten most recent local patches.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `80FC5347`

SHA-256 `b3378c47aef16a60bde45388f2385814d5e2a28194d00ea304e5cbd648b35aec`

## 0.1.51 · 2026-12-16

Local English test build. Review (`docs/review-0.1.51.md`) · Screen measurements (`work/ui/screens-0.1.51.json`)

* Translated 484 rows in CS024 and CS025 and the 20 compiled topics for three-way conversations. Preserved speaker assignments and separate human and animal endings.
* Verified 40 topic combinations, 899 sections, local reconstruction, a muted title boot and 17 temporary narration layouts.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `80FC5347`

SHA-256 `4c0b1d9dddf9cfb6e66d77680306c1a0a5d41ac3528025a4b63c822819edd102`

## 0.1.50 · 2026-12-16

Local English test build. Review (`docs/review-0.1.50.md`) · Screen measurements (`work/ui/screens-0.1.50.json`)

* Translated 729 rows of praise for training, combat and work in CS003, CS068 and CS112. Added nine line breaks to accommodate long names.
* Verified 899 sections, local reconstruction, a muted title boot and 18 temporary narration layouts.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `80FC5347`

SHA-256 `dd7e866bbaff922e94256d6f095be66cf12f6ad1cde04e5db81268ab5387603b`

## 0.1.49 · 2026-12-16

Local English test build. Review (`docs/review-0.1.49.md`) · Screen measurements (`work/ui/screens-0.1.49.json`)

* Translated 643 dialogue and menu rows in CS038, CS133 and CS103, including the meal choices, pre- and post-meal reactions and loan repayments.
* Verified 899 sections, local reconstruction, a muted title boot and 18 temporary narration layouts. Placed the repayment amount on its own line for long lender names.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `80FC5347`

SHA-256 `8f50073b1bf44c72bb2b967cd1a3a0754393a424fcc62520a079dba94bc63d61`

## 0.1.48 · 2026-12-16

Local English test build. Review (`docs/review-0.1.48.md`) · Screen measurements (`work/ui/screens-0.1.48.json`)

* Translated 664 responses to a home search, surveillance and news of a death in CS302–304.
* Verified 899 sections, local reconstruction, a muted title boot and 19 narration samples including all three widest lines. The preview tool now recognizes a line ending with a fullwidth ellipsis.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `80FC5347`

SHA-256 `8cd441d62ec8302b262132d104a488182c501bf9ef0fef8d35664a53ea024ff8`

## 0.1.47 · 2026-12-16

Local English test build. Review (`docs/review-0.1.47.md`) · Screen measurements (`work/ui/screens-0.1.47.json`)

* Translated 832 dialogue records across six scripts, including homesickness, fight mediation, the briefcase story, maintenance orders and reactions to calls and repeated questions.
* Verified 899 sections, speaker order, local reconstruction, a muted PCSX2 title boot and 18 temporary narration layouts. The routes still need live testing.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `80FC5347`

SHA-256 `742694ce506882ec048b57b624b108187226281c0dfe9e743f0ccb99fea85243`

## 0.1.46 · 2026-12-16

Local English test build. Review (`docs/review-0.1.46.md`) · Screen measurements (`work/ui/screens-0.1.46.json`)

* Translated all 489 item descriptions and 312 use results. Preserved the original lookup keys, breaks and stars.
* Rebuilt both compressed spans in place and verified the unchanged fields. Checked the title, 19 temporary layouts and xdelta reconstruction. Shop and inventory fit remain untested.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `80FC5347`

SHA-256 `35e964573baf92f80ad4db8188714da90d94f4b06b714f3c5b94bd4323bd2744`

## 0.1.45 · 2026-12-16

Local English test build. Review (`docs/review-0.1.45.md`) · Screen measurements (`work/ui/screens-0.1.45.json`)

* Added 437 item names to the existing 52, plus a glossary for all 489. Preserved item data. The new lookup uses space recovered by losslessly repacking the 24 px font.
* Verified all 8,128 glyphs in CPU tests, 1,803 lookup cases, all 899 script sections and local delta reconstruction. Tested three original item keys through the cast heading in muted PCSX2. Actual inventory layout, battle and hardware remain untested.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `80FC5347`

SHA-256 `c9d9e3b7450717f39335b2b128f33408fa08e6cff66fe116e27a569d338f849c`

## 0.1.44 · 2026-12-16

Local English test build. Review (`docs/review-0.1.44.md`) · Screen measurements (`work/ui/screens-0.1.44.json`)

* Translated 386 programming, stat, skill and study fields, 180 skill guide and training messages and 27 craft names. Preserved 31 inventory and actor references that shared menu text.
* Tested all 899 script sections, cold boot and fifteen temporary narration layouts. Verified the local delta. Actual menu fit, choices, battle and physical hardware remain untested.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `8E7F82DD`

SHA-256 `442f9aaf5dfc6bb75230d28cc44ec89aaec6d013f6797427eda35ea826cfc75f`

## 0.1.43 · 2026-12-16

Local English test build. Review (`docs/review-0.1.43.md`) · Screen measurements (`work/ui/screens-0.1.43.json`)

* Translated all 489 labels in the two fixed CS interaction banks. Verified every script ID and all bytes outside the text fields.
* Translated 598 rows across 59 short CS scripts, including Eris at the window, the mail-order store, the lab, class results, training help, hospital visits and gift handoffs.
* Added substitution tests and 14 controlled line wraps. Verified 899 sections, the xdelta reconstruction, a muted cold boot and 21 temporary previews. Dialogue coverage reached 60,342/174,336 (34.61%).

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `45A92701`

SHA-256 `6dd0bcd846664f9ff8bcc58a048fe3d584025239bd5a5de138ae2446b535dd03`

## 0.1.42 · 2026-12-16

Local English test build. Review (`docs/review-0.1.42.md`) · Screen measurements (`work/ui/screens-0.1.42.json`)

* Translated 1,721 dialogue rows about crushes, preferences and personal opinions, plus 42 runtime answers. Dialogue coverage is 59,744 of 174,336 rows.
* Added a compiled CS script reader, checked all 43 answer variants, and kept the original 16 compressed block boundaries. Verified xdelta reconstruction, a muted cold boot and 16 temporary layout previews.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `45A92701`

SHA-256 `206df7d2a3ac1d480001cb2a78284d4b34cc7531fedffafa09defd9ce97346e6`

## 0.1.41 · 2026-12-16

Local English test build. Review (`docs/review-0.1.41.md`) · Screen measurements (`work/ui/screens-0.1.41.json`)

* Translated flattery and well-being conversations including the eight separate scripts used by Chie's event. Added 2,372 dialogue targets, bringing dialogue to 58,023 of 174,336 rows.
* Added packed and standalone comparison checks and measured long names in the dialogue renderer. Verified all 15 layout previews, cold boot and xdelta reconstruction.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `45A92701`

SHA-256 `e2bf1fce3b70215e3eacd41b4933503d1706039aca41d67161ee5e580cb22c1d`

## 0.1.40 · 2026-12-16

Local English test build. Review (`docs/review-0.1.40.md`) · Screen measurements (`work/ui/screens-0.1.40.json`)

* Added 536 dialogue rows and 71 fields across telescope defense, Wakamiya, Tanoue, Zengyo, Serie and Chie. Added full spoken ranks for Wakamiya.
* Checked the character event inventory, the literal menu labels and six paired response captions. All 899 section tests passed. Verified xdelta reconstruction and 15 muted PCSX2 previews.
* Reached 55,651 of 174,336 dialogue rows (31.92%). Added a comparison tool for the two CS topics with standalone copies and corrected the recorded CRC for 0.1.38 and 0.1.39.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `45A92701`

SHA-256 `e6669831f9fbcdb3396c05da280d04d4a64930e9e4387c551c14b03c72e9783d`

## 0.1.39 · 2026-12-16

Local English test build. Review (`docs/review-0.1.39.md`) · Screen measurements (`work/ui/screens-0.1.39.json`)

* Added all 682 Ueda and Suzuki dialogue rows, including Gourmet Hunter and the date, and ten fields across three choices.
* Checked the name binding, choice caption reset and substituted player name. Added story and cooking terms to the glossary.
* Verified all 899 section checks and the xdelta reconstruction. The audit counts 55,115 of 174,336 dialogue rows translated.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `45A92701`

SHA-256 `c21b9847aad3774d5021df84c73ff99a581c99fe3c9895d28341b28698b6362c`

## 0.1.38 · 2026-12-16

Local English test build. Review (`docs/review-0.1.38.md`) · Screen measurements (`work/ui/screens-0.1.38.json`)

* Added 540 dialogue rows and 27 menu fields for Takeda, Takigawa and Tsujino, including the shrine scene and song. Dialogue reached 54,433/174,336 (31.22%).
* Mapped 12 additional speaker names across 70 calls. Verified 890 quoted actor arguments against the original and kept the display table within its existing space.
* Passed all 899 section checks, reconstructed the disc from xdelta and reached the title menu on a muted PCSX2 cold boot. The added labels changed the CRC.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `45A92701`

SHA-256 `6bb5f6c975276811bdf1ad449d705001b9bb6f58c1733af63b3dcdbb2d8dfa09`

## 0.1.37 · 2026-12-16

Local English test build. Review (`docs/review-0.1.37.md`) · Screen measurements (`work/ui/screens-0.1.37.json`)

* Added 219 dialogue rows and nine selection fields for Tajima, taking dialogue coverage to 53,893/174,336 (30.91%).
* Spelled out both percentages in Shima's joke. PCSX2 showed every letter on the corrected page. The builder now rejects unrecognized percent controls and the fit check fails on unresolved dialogue substitutions.
* Verified the patch reconstruction, all 899 section checks and a muted cold boot.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `048D99C4`

SHA-256 `6142a8206fc38ed459a1a6ce4ce3dc11f5fccbcf625f28aa2f155b0ab4d394a5`

## 0.1.36 · 2026-12-16

Local English test build. Review (`docs/review-0.1.36.md`) · Screen measurements (`work/ui/screens-0.1.36.json`)

* Added 634 dialogue rows and 63 fields for Shinoyama, Setoguchi, Shima and Ryuzoji. Dialogue coverage reached 53,674/174,336 (30.79%).
* Added a long name sample for Shinoyama and checked Shima's fictional model name against Alfa System's English spelling.
* Verified the patch reconstruction, 899 sections and a muted cold boot. Thirteen narration previews passed. Shima's percentages in 12826 lost characters in the fourteenth test case and need correction.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `048D99C4`

SHA-256 `831a84f1aa1b9e44a08786d0e072e5e08699a2fc33c05e5ba6803205834be368`

## 0.1.35 · 2026-12-16

Local English test build. Review (`docs/review-0.1.35.md`) · Screen measurements (`work/ui/screens-0.1.35.json`)

* Added 680 dialogue rows, 99 choice fields and five event captions. The audit counts 53,040 of 174,336 dialogue rows in English.
* Checked all 69 given names for Sara's last question, the original Spirit Hand award key and 15 event captions separately from telescope choices.
* All 899 section checks passed. Verified xdelta reconstruction, muted PCSX2 cold boot and 14 temporary narration previews. The 167 earlier layout warnings remain.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `048D99C4`

SHA-256 `2196593f78ef558af373a47ca0bfa230ac7546b2b9b908522bcbcf61f86708b8`

## 0.1.34 · 2026-12-16

Local English test build. Review (`docs/review-0.1.34.md`) · Screen measurements (`work/ui/screens-0.1.34.json`)

* Added 596 dialogue rows and 47 choice fields for Ono and Osako. Included both endings of the proposal scene and updated the glossary.
* Corrected the classification of a proposal heading. The dialogue audit now counts 52,360 of 174,336 rows. Restored the missing 0.1.32 CRC from its screenshot record.
* All 899 section tests passed. Reconstructed the ISO from xdelta and checked a cold boot and 14 narration previews in muted PCSX2. The 167 earlier layout warnings remain open.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `048D99C4`

SHA-256 `1a3967b53462f58ac961e771395904c8a6ce092dc4fa6d374e4bfb8d89b52203`

## 0.1.33 · 2026-12-16

Local English test build. Review (`docs/review-0.1.33.md`) · Screen measurements (`work/ui/screens-0.1.33.json`)

* Added 737 dialogue rows and 102 choice fields for Mori, Nagano, Saito, Noel, Noguchi and Nozomi.
* Completed the 69 roster profiles. Checked the speaker assignments in Noguchi's dream and the conditions for his Trust quest.
* Rebuilt the image from xdelta, cold-booted it in muted PCSX2 and checked 14 narration previews. The audit now counts 51,764 translated dialogue rows.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `048D99C4`

SHA-256 `991015d388d5e54788dead31942e2a7416737aedff7a235c527299eae9f82f7b`

## 0.1.32 · 2026-12-16

Local English test build. Review (`docs/review-0.1.32.md`) · Screen measurements (`work/ui/screens-0.1.32.json`)

* Added 623 dialogue rows, 66 choice fields and two forms of address for Miyako, Kurano, Ishizu, Kudo, swimsuit events and civilians. The dialogue audit counts 51,027 of 174,337 rows.
* Used first names for one four-person line, kept civilian speaker keys intact and verified the R1 icon in PCSX2. Added two cast profiles and glossary entries.
* Passed 899 section checks and verified the xdelta reconstruction. The 167 earlier layout warnings remain.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `3D9A3D90`

SHA-256 `fff4c1a23dad8f15023e17b738420b1a050b78e2c8876027ae9bcef17ad7531a`

## 0.1.31 · 2026-12-16

Local English test build. Review (`docs/review-0.1.31.md`) · Screen measurements (`work/ui/screens-0.1.31.json`)

* Added 618 dialogue rows and 123 choice fields for Mai, Matsuo, Mibuya, Miki and shared events. The dialogue audit now counts 50,404 of 174,337 rows.
* Added the joint singing caption, Gringam, Kenji Gen and Poi-Poi to the English terminology. Checked the music note and letter spacing in PCSX2.
* Verified the disc, 899 checks and patch reconstruction. Captured the title and 14 temporary text previews.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `BC74C69F`

SHA-256 `16f561b00a5b164c5c70bd47dd83152d7ddd42ca78c9592e46d8754ffd960ef1`

## 0.1.30 · 2026-12-16

Local English test build. Review (`docs/review-0.1.30.md`) · Screen measurements (`work/ui/screens-0.1.30.json`)

* Added 662 dialogue rows and 102 menu fields across Otsuka, Ko Kojima, Kozeki and shared events involving Matsuo, Ono, Osako, Takeda, Eris and Tanoue.
* Added the two automatic event scripts to the build and independent byte comparisons. Tested both new speaker substitutions with a long player name.
* Verified reconstruction, 899 section checks, cold boot and 13 sample pages in muted PCSX2.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `1B39C3BD`

SHA-256 `6a64904e25302adcd02356d8fcbcb556dbb70f5b9ff946ce64071e33ea8b7d6c`

## 0.1.29 · 2026-12-16

Local English test build. Review (`docs/review-0.1.29.md`) · Screen measurements (`work/ui/screens-0.1.29.json`)

* Added 721 dialogue rows for character unlocks, Hikaru, Ishizuka, Huang, Iwasaki and Kaen, plus 63 menu fields and an inventory label.
* Kept a malformed speaker header intact, checked the automatic Ishizuka choices and added a full-name preview for Kaen's last scene.
* Verified xdelta reconstruction, 899 section checks, a muted cold boot and 11 temporary layout previews. Added a read-only conversation index for comparing speakers.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `1B39C3BD`

SHA-256 `a74af8c53357bbb74236907548733bf21bbe6dd992b9a46d1ac5150f7d89e7e6`

## 0.1.28 · 2026-12-16

Local English test build. Review (`docs/review-0.1.28.md`) · Screen measurements (`work/ui/screens-0.1.28.json`)

* Translated 889 dialogue rows and 90 menu fields for Eiri, Eris, Fukazawa, Gen and Hara. The audit counts 48,403 dialogue rows translated and 125,935 remaining.
* Translated both cookie item names through the existing display lookup. Added tests for both inventory keys, the item award and expanded name widths.
* Passed 899 section checks and reviewed 12 layout previews in muted PCSX2. Actual event playback, inventory changes and physical hardware remain unverified.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `374C1034`

SHA-256 `468dc0f14c2339f110f1b86c08b6cc917234812e593eeb57d1fed0c008052464`

## 0.1.27 · 2026-12-16

Local English test build. Review (`docs/review-0.1.27.md`) · Screen measurements (`work/ui/screens-0.1.27.json`)

* Added 665 dialogue rows and 156 menu fields for Ami, Atsushi, Azusa and Chie, including both versions of the reunion. The audit now counts 47,514 translated dialogue rows and 126,824 remaining.
* Added four display labels and tests for the original portrait keys. Updated the width checks and renderer previews to use the correct name binding for each scene.
* Verified 899 sections, the character scripts and the reconstructed image. Native event timing, the portrait switch, actual menu widths and physical hardware are still unverified.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `5B25487D`

SHA-256 `d6606945545bb2ebb65bd7d0bf164c07dc636217bf46accb7318d4364414b699`

## 0.1.26 · 2026-12-16

Local English test build. Review (`docs/review-0.1.26.md`) · Screen measurements (`work/ui/screens-0.1.26.json`)

* Added 490 dialogue rows and 491 menu fields for character roles, first impressions, classroom invitations, Shimashima's exchange and Akane's story.
* Verified 19 character text files, 65 scripts and 899 section tests. Reclassified four speaker headers. Overall dialogue coverage is 46,849 of 174,338 candidates.
* Checked the title and ten sample pages in muted PCSX2, including long names and all six wrestling move labels. Verified xdelta reconstruction.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `EE3736B9`

SHA-256 `42c86d826750c5897f0612fdf1964109feb006b14dceeb68d7a2dd0245212000`

## 0.1.25 · 2026-12-16

Local English test build. Review (`docs/review-0.1.25.md`) · Screen measurements (`work/ui/screens-0.1.25.json`)

* Translated the final 682 dialogue rows across the everyday topics and 93 fields in the homeroom menus. Added Genju glossary entries.
* Verified all 14,746 everyday dialogue rows, 58 homeroom label comparisons and 899 section tests. Overall dialogue coverage is 46,359 of 174,342 candidates.
* Checked the title and six pages in muted PCSX2, including the L1 icon for Look. Verified reconstruction of the local ISO from the original and the new xdelta.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `EE3736B9`

SHA-256 `dd19ce532bd2c8d33800c1e4d84e4580bc38993748c70dbbf4f779515fe22df5`

## 0.1.24 · 2026-12-16

Local English test build. Review (`docs/review-0.1.24.md`) · Screen measurements (`work/ui/screens-0.1.24.json`)

* Added 2,309 dialogue rows for friendship, affection, trust and dating. Updated the glossary for Koga and the White Socks Brigade.
* Verified 63 everyday topics, 14,064 dialogue rows and the 899 section checks. Total dialogue coverage is 45,677 of 174,342 rows.
* Cold-booted the image in muted PCSX2, inspected ten narration previews and verified xdelta reconstruction.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `EE3736B9`

SHA-256 `1e8aa3285b4bcc8dd1302b638d9f6fed7f3fa791a4dc60ea221d6b9e2c954336`

## 0.1.23 · 2026-12-16

Local English test build. Review (`docs/review-0.1.23.md`) · Screen measurements (`work/ui/screens-0.1.23.json`)

* Added 1,305 dialogue rows for the remaining five awards and 316 greetings. The image now includes 51,610 translation targets, including 43,368 dialogue rows.
* Added token checks for `%A` and two screen tests with a 20-character actor name. Also checked the musical note and the widest modeled line in each new script.
* Verified all 899 section tests, a muted PCSX2 boot, and full xdelta reconstruction.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `EE3736B9`

SHA-256 `40dfdb3338912419bb21c36e073c4dd152f2db4679de223fba4669877a1e6f5f`

## 0.1.22 · 2026-12-16

Local English test build. Review (`docs/review-0.1.22.md`) · Screen measurements (`work/ui/screens-0.1.22.json`)

* Added 2,789 lines across the first twelve award conversations. The image now includes 49,989 translation targets, including 41,747 dialogue rows.
* Updated the Order of the Golden Samurai help label and glossary to preserve the dialogue's comparison with knights.
* Separated an irregular speaker header in GH_040 from dialogue. The checker now verifies its original bytes in the image. All 899 section tests passed and xdelta3 reproduced the full image.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `EE3736B9`

SHA-256 `2a2199182feacbc4fd511513b7bc818f2cd5092e7d191a8a661434c493ab004c`

## 0.1.21 · 2026-12-16

Local English test build. Review (`docs/review-0.1.21.md`) · Screen measurements (`work/ui/screens-0.1.21.json`)

* Added 2,535 dialogue rows in GH_022 through GH_033. These include morale, arrogance, diligence, investigation, love, friendship, jealousy, shunning, neglect, ill health and fear.
* Added Suzuki Fantasia, Ei-chan, Ovas and the recurring sword motif to the glossary. Cross-referenced all 17 award names to their status records. Ovas is provisional.
* Verified the local delta and 7,345 everyday conversation rows. The audit now counts 47,200 targets including 38,958 dialogue rows.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `EE3736B9`

SHA-256 `a6c80fa6e6d6da657ecf57781066d2720732cd7a4c726ce486048e6284fecb21`

## 0.1.20 · 2026-12-16

Local English test build. Review (`docs/review-0.1.20.md`) · Screen measurements (`work/ui/screens-0.1.20.json`)

* Added 2,415 dialogue rows across GH_011 through GH_021. The new conversations cover promotion, the swim, the school trip, Christmas, Sundays, hospital discharge, rejection, hostility, suspension and distrust.
* Clarified Hara's line about tuning up the machines and added two story terms to the glossary. Rastaroros is provisional.
* Verified 4,810 everyday conversation rows in the image and reconstructed the local ISO from its delta. The audit counts 44,665 targets, including 36,423 dialogue rows.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `EE3736B9`

SHA-256 `965535e9cbbcabafeebc8c8e8501acc0602eb985161ee9c482e06650687694cb`

## 0.1.19 · 2026-12-16

Local English test build. Review (`docs/review-0.1.19.md`) · Screen measurements (`work/ui/screens-0.1.19.json`)

* Added 2,395 lines of everyday dialogue, including all five campaign situations from a strong lead through near defeat.
* Added full comparison of GH dialogue, speaker and event order. Omit development comments to keep each member within its existing sectors.
* Verified 42,250 English targets, including 34,008 dialogue rows. Verified cold boot, ten typesetting samples and full xdelta reconstruction. No live campaign or physical PS2 test.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `EE3736B9`

SHA-256 `b69fee9fe5bb14a81d768053435c81eb4fc8e7d15bc2447bf926ae083d1f379e`

## 0.1.18 · 2026-12-16

Local English test build. Review (`docs/review-0.1.18.md`) · Screen measurements (`work/ui/screens-0.1.18.json`)

* Translated 1,972 lines and 108 event fields for the exams, distance swim, both school trip variants, two swimming days and beach stargazing.
* Added display copies for event names and split the five-person roster over two lines. Added checks for cast keys, school event statements and sample variable expansion.
* Verified 39,855 English targets, including 31,613 dialogue rows. Checked the title, eleven sample pages and a full xdelta reconstruction. Live events and hardware remain untested.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `EE3736B9`

SHA-256 `a63bb4a8a2769960161365f5e5cd548791ab4b1b4ad12039051534e08f6394b3`

## 0.1.17 · 2026-12-16

Local English test build. Review (`docs/review-0.1.17.md`) · Screen measurements (`work/ui/screens-0.1.17.json`)

* Added 759 Stargazing side conversation rows and 24 two-option menus, plus the War Record timeout, terminal messages and 138 cinematic fields.
* Added reversible English aliases for four event variables and checked all compiled scene commands against the source.
* Verified the local delta, booted muted PCSX2 and reviewed nine sample pages. Live substitution, centered scenes and console playback need testing.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `EE3736B9`

SHA-256 `ce985b766af9a23f1f841d4c87a713e1c5193a8698b3b04b789d4234283a8f01`

## 0.1.16 · 2026-12-16

Local English test build. Review (`docs/review-0.1.16.md`) · Screen measurements (`work/ui/screens-0.1.16.json`)

* Added 3,340 War Record rows, 58 objective and choice fields, 21 epilogue lines and seven role and item labels.
* Extended the exact-match display lookup to event strings and wrapped five three-name notices. The 3,521 modeled variable rows now fit the measured width.
* Verified the local delta, booted muted PCSX2 and checked twelve sample pages. Live branch coverage and physical hardware remain untested.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `EE3736B9`

SHA-256 `8b29e1bdd4d53ce1dae8647e2b3f6b5d4dbfb42ed9e78bce27bef0aec390d8d6`

## 0.1.15 · 2026-12-15

Local English test build. Review (`docs/review-0.1.15.md`) · Screen measurements (`work/ui/screens-0.1.15.json`)

* Translated 142 rows across 21 hint files, three Romcom scene labels, five battle conditions and three quest messages.
* Mapped quest and location keys for display. Added inline wrapping and a standalone test for the lookup instructions.
* Verified 899 section tests, 561 simulated lookups, the muted title boot and six layout samples.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `38D31693`

SHA-256 `16425c326aaa7034bc23d31ddf4368b562cb1fcedbbbb72131fb5c7facd7f8a4`

## 0.1.14 · 2026-12-15

Local English test build. Review (`docs/review-0.1.14.md`) · Screen measurements (`work/ui/screens-0.1.14.json`)

* Added 6,089 Romcom lines covering letters, quest requests, memories, weddings, graduation and alternate endings.
* Translated seven decisions, 19 objective headings, five item names and three Priest labels. Added quest name substitution checks and the memory glossary.
* Verified the muted title boot, eleven layout samples, 899 section tests and all 649 new dynamic dialogue rows with modeled values.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `AB3D3F84`

SHA-256 `d519ca9721c7c2020dfaeefcdea68607521ab1dfb72954360523719240f56c5a`

## 0.1.13 · 2026-12-15

Local English test build. Review (`docs/review-0.1.13.md`) · Screen measurements (`work/ui/screens-0.1.13.json`)

* Added 1,499 dialogue targets, 12 fields in four choices and two objective headings. Covered the Lesser Deity, confessions and misunderstandings.
* Corrected double quotes in both ASCII sizes. Verified the same metrics, 135 packed dialogue files, 86 command files, 36 timers and 37 headings. Verified 0.1.12 from xdelta and retired 0.1.2.
* Cold-booted the title and inspected eight samples including the same notebook page as 0.1.12. Four earlier three-name lines still need live checks.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `23622094`

SHA-256 `9d92e811b59042fc52711ba50641f8c0f03b591d7fad4ef0231d5222afbe322e`

## 0.1.12 · 2026-12-15

Local English test build. Review (`docs/review-0.1.12.md`) · Screen measurements (`work/ui/screens-0.1.12.json`)

* Added 1,499 dialogue rows, 56 fields in 16 choices, ten Objective headings and four item names. Kept the five original lost-item keys for inventory.
* Verified 118 packed dialogue members, 80 command files, 34 timers and 35 headings. Verified reconstruction of 0.1.11 and retired 0.1.1.
* Cold-booted the title and inspected seven layout samples. Both ends of quotations use the same closing glyph. Four earlier three-name lines still need live checks.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `23622094`

SHA-256 `47861e4f9ee46f867927d64389e08b93f21cec85b802eb8b799d257aa9f21421`

## 0.1.11 · 2026-12-15

Local English test build. Review (`docs/review-0.1.11.md`) · Screen measurements (`work/ui/screens-0.1.11.json`)

* Added 1,947 dialogue targets in 20 Romcom events, 51 fields in 17 decisions, four Objective headings and ten labels. Kept the original item, location and character keys.
* Verified 94 packed dialogue files, 58 command files, 24 timers and 25 headings. Verified 0.1.10 from its xdelta and retired 0.1.0 under the ten-patch limit.
* Cold-booted the title and checked seven layout samples. Fixed a false timeout on the final music note. Four three-person lines still need live checks.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `BCE79653`

SHA-256 `4c7afe0b55a1d041c5bd8389c61b08df1eebf5aecc4f62879105e9634bb67c8b`

## 0.1.10 · 2026-12-15

Local English test build. Review (`docs/review-0.1.10.md`) · Screen measurements (`work/ui/screens-0.1.10.json`)

* Added 2,373 dialogue targets for romantic advice and lost property, 35 fields in 11 decisions, five objective headings and three accessory labels. Kept original item keys for inventory operations.
* Verified 74 packed dialogue members, 43 command members, 20 timers and 21 headings. Archived 0.1.9 as a verified xdelta. Added preview and hash checks for retiring patches after the tenth previous version.
* Cold-booted the title. Six samples fit the narration window. Live decisions, item handling, story branches and physical PS2 compatibility remain unverified.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `E67EB62D`

SHA-256 `4c98d7bed76e57eb827d56d951201ea8559dfe1d361615be4270d02dc9ed4df8`

## 0.1.9 · 2026-12-15

Local English test build. Review (`docs/review-0.1.9.md`) · Screen measurements (`work/ui/screens-0.1.9.json`)

* Added 1,547 dialogue targets in nine Romcom files, six Objective headings, three decisions and 12 display labels. Added a glossary for the six visitors and five accessories.
* Kept the inventory database intact. Verified 67 packed dialogue files and 36 command scripts. Archived 0.1.8 as a verified xdelta.
* Cold-booted the new image. Five sample pages fit the narration window. Live handoff, substitutions and three-person notices need playtesting.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `06E80339`

SHA-256 `28012f0848ba04cdf600e99c991b58fc849e49a19e5e18e2d8b2cc9052804553`

## 0.1.8 · 2026-12-15

Local English test build. Review (`docs/review-0.1.8.md`) · Screen measurements (`work/ui/screens-0.1.8.json`)

* Added 1,555 targets in 14 Romcom files, 35 fields in nine decisions and ten Objective headings. Revised three rows in 5AD for long names.
* Added a check for mission timers, headings and the widths of substituted names. Verified 58 packed dialogue files and 28 event files, archived 0.1.7 as a verified xdelta and cold-booted 0.1.8.
* Six narration samples fit the emulator window, including both revised full-name lines. Live event branches and name buffers still need testing.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `6D4DD28D`

SHA-256 `b0c5400ab43081e5f2881a0e5f9496ec036a4c4fde139039f1623d141f6c2e5f`

## 0.1.7 · 2026-12-15

Local English test build. Review (`docs/review-0.1.7.md`) · Screen measurements (`work/ui/screens-0.1.7.json`)

* Added 2,132 targets in four Romcom rivalry scenes and 30 fields in ten two-way decisions. Adjusted the objective columns on six Romcom and War Record panels.
* Verified all 44 packed dialogue files and 13 event files. Added surname, address and full-name samples to the narration tool. One double-name line is too wide under the full-name assumption.
* Archived and verified the 0.1.6 xdelta against the original. Cold-booted the 0.1.7 debug image in PCSX2.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `6D4DD28D`

SHA-256 `97353818ec4e132dc221b3b38db5bfd9b5709c08999600a83731a83f2af41c8b`

## 0.1.6 · 2026-12-15

Local English test build. Review (`docs/review-0.1.6.md`) · Screen measurements (`work/ui/screens-0.1.6.json`)

* Added 2,444 dialogue targets, six choice fields and nine quest terms for Romcom scenes covering jealousy, the engagement, mission leads, timed objectives and a camping trip.
* Added an emulator-only story preview and checks for the original event commands and quest keys. Verified 40 packed dialogue files, nine changed event files and the 0.1.5 archive delta.
* Cold-booted the image. Used a temporary title state to check all three story descriptions, cast selection and the start of Romcom. Inspected four sample pages separately. The mission events still need a playthrough.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `6D4DD28D`

SHA-256 `e6e9956144a6866a2726b103eda730c4bee542d840a47abc6b021039111fd988`

## 0.1.5 · 2026-12-15

Local English test build. Review (`docs/review-0.1.5.md`) · Narration proofs (`work/ui/screens-0.1.5.json`)

* Added 765 targets in 12 Romcom encounter scripts including 21 unused speaker slots. Added Chiezo to the glossary.
* Added a forward comparison of packed dialogue sections and speaker indices. Extended name preview and layout checks for the three cast roles.
* Verified all 25 edited packed dialogue files, inspected four temporary narration pages and archived 0.1.4 as a verified original-relative xdelta. The Romcom route has yet to be played.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `6D4DD28D`

SHA-256 `811480bcd38c1c4eba10433c11c0e4877717554b6e2912e413861d2a6a4be9aa`

## 0.1.4 · 2026-12-15

Local English test build. Review (`docs/review-0.1.4.md`) · Screen measurements (`work/ui/screens-0.1.4.json`)

* Added 672 trait fields, seven rank names and eight thoughts. Added six grade labels across two textures. The build includes 11,005 text targets and 282 graphical label entries.
* Fixed the sex field and wrapped status help at 248 pixels. Verified both character status layouts and a two-line help popup on a cold boot.
* Updated the narration preview and reload tools for the new display table. Checked the Stargazing opening and a three-line Romcom typesetting sample.
* Verified disc and section checks and archived 0.1.3 as a verified original-relative xdelta.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `6D4DD28D`

SHA-256 `576de6b35ad19b6b39d0c47eca66345ee5626431f9c16250d90f0331c2aec265`

## 0.1.3 · 2026-12-15

Local English test build. Review (`docs/review-0.1.3.md`) · Screen measurements (`work/ui/screens-0.1.3.json`)

* Added 1,051 text targets across the War Record and Romcom introductions, character histories, announcements, postgame results and Great Ending. Standardized the collective plural Shimashima in three earlier rows.
* Compiled 276 graphical label entries into 310 placements across 33 indexed textures. Added atlas previews, sectioned event argument support, asset validation and a controller poll threshold for debug captures.
* Verified the disc, all 17 sections of the four changed choice files and the D-04 script structure. Cold-booted through the title, transfer prompt, Stargazing selection, cast and status menus. Found a wrapped sex field and a clipped trait help description. War Record and Romcom were unavailable on the test card.
* Archived 0.1.2 as a verified original-relative xdelta.

Local debug image · 3,284,795,392 bytes · PCSX2 CRC `412198CC`

SHA-256 `ce50db2e1fb61fba72956983ad1eb056801fc4f685eb6d62d0d995c4b055d3d8`

## 0.1.2 · 2026-12-15

Local English test build. Review and remaining issues (`docs/review-0.1.2.md`) · Screen measurements (`work/ui/screens-0.1.2.json`)

* Added 1,765 English fields across two ending dialogue files, 64 choice menus and status help. The total is now 9,267 English targets.
* Expanded glossary entries for places, skills and story terms. Added ending argument previews, event-label checks and estimates for the help window.
* Added history and incremental build tools. Reconstructed 0.1.1 from its xdelta with the original SHA-256. Advanced the test image by changing four archive members and their four directory records.
* Verified the image, cold-booted to the English title menu in muted PCSX2 and checked three narration samples using a copied state. The ending routes, status help, choice boxes and physical PS2 still need direct testing.

Local debug image `work/output/Ao-0.1.2.iso` · 3,284,795,392 bytes · PCSX2 CRC `412198CC`

SHA-256 `ce84a8d474ac7ed74afe5a963f0c977c7e9fbeb39c35dca0a4151878e2c095b6`

## 0.1.1 · 2026-12-15

Local English test build. Review and remaining issues (`docs/review-0.1.1.md`) · Screen measurements (`work/ui/screens-0.1.1.json`)

* Added 1,744 English targets. Completed all 1,002 text rows in TU_001 through TU_008 and all 845 in GT_MOON_001, including rows from 0.1.0. Added 24 tutorial captions and 58 Stargazing choice, caption and text fragments.
* Added a narration preview using a copy of the saved state and checks for all four roster variants. Applied line breaks to the long variants after reproducing a clipped line.
* Expanded the glossary and reconciled all 69 character records with the original CHR tables. Kept the game's internal names, age values, gender fields and original byte offsets for reference.
* Verified the patched bytes and decoded members, scanned the built image, then cold-booted through Mizuho Kurano's June 1 introduction and dedication in muted PCSX2. Tested representative text in a copied narration window. Native tutorial and Moon events, other routes and physical PS2 hardware still need testing.
* Retained version 0.1.0 as an xdelta against the original Japanese ISO. Decoded it and verified its SHA-256 before removing the previous test ISO.

Local debug image `work/output/Ao-0.1.1.iso` · 3,284,795,392 bytes · PCSX2 CRC `412198CC`

SHA-256 `7d736f7678fdd24c5fe42114c02592d5e4af0cb506e07b8385dbe353568892fb`

## 0.1.0 · 2026-12-15

First local English test image for SCPS-15110. No public release.

* Extracted 13,560 GPOPACK1 members, the game executable and both overlays. Indexed 292,200 text candidates and added a post-build scan.
* Added English dictionaries for 5,734 source IDs, including 217 dialogue rows. Started character, address and terminology glossaries. See the review ledger (`docs/review.md`) for exact coverage and outstanding work.
* Added proportional ASCII rendering, adjusted the two original font sheets and corrected fixed spacing in the timed opening. Preserved character lookup keys through display substitutions after a failed direct name replacement.
* Added archive compression, section offset rebuilding, token checks, English-only export, dialogue slice viewing and width estimates.
* Added isolated muted PCSX2 controls, capture and state tools, renderer tracing, a cast heading preview and a restricted pre-scene reload. Recorded screen measurements (`work/ui/screens.json`).
* Compared the entire image with the original plus the planned writes. Verified every rebuilt archive entry by decoding it. Passed in-memory section tests on 433 packed scripts with 899 sections and 715 temporary substitutions. Tested selected opening screens in PCSX2. See compatibility risks (`docs/formats.md#hardware-and-compatibility`).

Local debug image `work/output/Ao-0.1.0.iso` · 3,284,795,392 bytes · PCSX2 CRC `412198CC`

SHA-256 `3963e96d71d303d4bd63a5c56485afa50e7d9f54fbe7475101ba5ec6c7512446`

