# June 2 through the first battle

Local test build 0.1.122 for SCPS-15110. Portable PCSX2 ran muted on PINE port 28153, with final ELF CRC 3B5F374C. See the [capture index](../work/ui/screens-0.1.122.json).

## Route and scope

Kurano, Stargazing. On June 2, continue Osako's conversation, enter Homeroom, watch Nagano's promotion and attend the strategy meeting. End Day and Next Day advanced the calendar to June 7. This route skips optional interactions. The alarm led to the Yase River breakthrough mission. Inspect the briefing, Organize and equipment menus. Start the mission, open the tactical map, head north and confirm the breakthrough.

The first run ended in Major Defeat. The game reported 27% enemy losses, no friendly losses and 20% moved. Only Kurano crossed. Continue through Leader Results, Platoon Results, Statistics and War Update to Next Day. A different outcome or squad may expose additional text.

## Checks and implementation

- Reviewed the school lines against their Japanese meaning, edited the officer's tone and proofread the event in context. Kept the existing rank abbreviation and removed a duplicate period.
- Table 11906 uses the existing briefing converter for Homeroom. Screen 13501 now uses Yes and No. Each vote has a separate count. Sheet 2187 uses 42 pixels of each 74-pixel cell for Area and Goal. The packed briefing copy uses the same cells.
- The equipment menu and the result boxes need separate display lookups. The latter copies English before measuring the reveal length. Radio arguments need pointers that survive substitution. The radio path returns a resident dictionary pointer on a hit and retains the supplied pointer otherwise.
- The map uses 168 by 24 pixel TIM2 images filed under FACE_NML. Matched the resident Plain bitmap to member 1827. Reviewed the source sheets and applied the equipment and enemy glossary across 1676 through 1840. Only a subset appears in this mission. Uncommon model names and readings still need review in other missions.
- The test used live PINE input and checkpoint replays. tools/june_replay.py applies changed disc bytes to matched local 0.1.121 states and checks the resident overlay, directory and font. Start before the screen is constructed. Restoring an already composed message retains the old text. Useful checkpoints include b09, i05, ab11, ak03 and au01.
- tools/battle_walk.py 127 0 120 --apply holds the left stick up for 120 polls. It temporarily redirects two controller reads in debug RAM and restores them on exit. These controller edits are absent from the ISO.

## Hardware

The changes fit existing disc allocations and use existing EE RAM. New call sites and code in ELF padding, dictionary pointers, additional string temporaries and texture sampling remain unverified on a physical PS2. The local test disc contains debug controls. No public release was made.

## Final replay

The replay from deployment ended in Major Defeat with 8% enemy losses, 0% allied losses and 20% moved. The Broken Weapons panel also appeared. The last checkpoint is a local PCSX2 state. The memory card was left unchanged.

Asset checks covered 258 atlases, 969 physical label placements and 32 embedded textures. The text check covered 200,144 entries. xdelta3 reconstructed the ISO with SHA-256 `fde7a99c3a96a041904c3af60986d3d2dd0a98484800b342330afcfaab4f310e`.

- [Homeroom](../work/ui/20261223_192844_787232_june_vhome05.png)
- [Promotion](../work/ui/20261223_192949_779406_june_vnag04.png)
- [Officer leaves](../work/ui/20261223_193010_002075_june_vbye00.png)
- [Vote totals](../work/ui/20261223_193250_166735_june_vvote05.png)
- [Area and goal](../work/ui/20261223_193345_689143_june_vinfo05.png)
- [Combat Unit](../work/ui/20261223_193347_573688_june_vinfo06.png)
- [Formation](../work/ui/20261223_193350_220191_june_vinfo07.png)
- [Equipment](../work/ui/20261223_193052_505658_june_vmenu05.png)
- [Plain and map title](../work/ui/20261223_194115_361381_june_vterrain03.png)
- [Radio surname](../work/ui/20261223_193407_460879_june_vradio04.png)
- [Breakthrough confirmation](../work/ui/20261223_194331_418438_june_vpass01.png)
- [Mission outcome](../work/ui/20261223_194346_532213_june_vdone01.png)
- [Leader and enemies](../work/ui/20261223_194350_949887_june_vdone03.png)
- [Platoon names](../work/ui/20261223_194353_189853_june_vdone04.png)
- [Grade spacing](../work/ui/20261223_194355_305415_june_vdone05.png)
- [Broken weapons](../work/ui/20261223_194358_332032_june_vdone06.png)
- [War result](../work/ui/20261223_194400_531340_june_vdone07.png)
- [War message](../work/ui/20261223_194414_493772_june_vpost02.png)
- [Next Day](../work/ui/20261223_194437_794610_june_vreturn00.png)
