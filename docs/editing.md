# Editing the English patch

Use a clean Japanese SCPS-15110 ISO. Compare its SHA-256 with the [README](../README.md) before extracting. Work on a private local copy and leave the extracted files under work/source.

## First build

Install 64-bit Python 3.10 or newer, Pillow and Node.js 20 or newer. Keep assertions enabled. From the repository root, run

```sh
python -m pip install Pillow
python tools/gpo.py --write
python tools/corpus.py --write
```

Extraction creates a local archive catalog, unpacked game files and source rows. Find an ID in work/source/rows.json and look up that ID under work/translation/en. The English exports end in .en.json. In a public checkout, edit those exports directly. If you also have a private working file with the same name minus .en, the working file takes precedence. Update that file and run python tools/strip_jp.py --write before committing.

## Review a change

Compare the English against the Japanese in context. Check who speaks, who acts and whether the line has a condition or a time limit. Read the exchange aloud for voice and clarity. Proofread the final line, including punctuation and substitutions. Preserve each ID and all control codes. For UI labels, compare the available space in work/ui with the visible text in the game.

```sh
python tools/build.py --write
python tools/check.py --sections --endings --assets
```

The player build goes to work/output/Ao-0.8.0.iso. Use a separate output copy when experimenting. The checks cover text, script structure and rebuilt assets. They cannot verify every branch or visual alignment. Retest the affected screen on the rebuilt image and record the route. Keep console images, extracted Japanese scripts, save states and local test builds out of Git.

Historical replay utilities reference local snapshots and version-specific debug builds. The release ISO has no virtual controller hook.
