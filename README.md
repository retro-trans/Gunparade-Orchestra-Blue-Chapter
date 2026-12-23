# Gunparade Orchestra Blue Chapter — translation project

Gunparade Orchestra Blue Chapter is a fan translation into English for the Japanese PlayStation 2 disc SCPS-15110.

![Blue Chapter English translation patch](docs/social.png)

## Contribute

Help proofread dialogue and test menus, battles and alternate routes. Join the [Retro translation Discord](https://discord.gg/nZBZfTDfCP) or [report a problem](https://github.com/retro-trans/Gunparade-Orchestra-Blue-Chapter/issues). Include your version, character, in-game date, steps and a screenshot when possible. Leave game files out of reports.

## Play it

[Download v0.8.0](https://github.com/retro-trans/Gunparade-Orchestra-Blue-Chapter/releases/tag/v0.8.0) for English dialogue, battle messages, menus, tutorials and map graphics.

### Apply

In [Retro Trans](https://github.com/retro-trans/retro-trans-tools), choose **Automatic**, select your clean Japanese ISO and choose **Latest**. Save the English image under a new name. Keep the original for future patches.

| Platform | Edition or DLC | Required input | Patch |
| --- | --- | --- | --- |
| PS2 | Japan · SCPS-15110 | Original ISO, 3,284,795,392 bytes | [GPO-Blue-v0.8.0.xdelta](https://github.com/retro-trans/Gunparade-Orchestra-Blue-Chapter/releases/download/v0.8.0/GPO-Blue-v0.8.0.xdelta) |

For manual installation, verify the ISO against the [build manifest](https://github.com/retro-trans/Gunparade-Orchestra-Blue-Chapter/releases/download/v0.8.0/BUILD-MANIFEST.json) and the patch against [SHA256SUMS.txt](https://github.com/retro-trans/Gunparade-Orchestra-Blue-Chapter/releases/download/v0.8.0/SHA256SUMS.txt). With xdelta3 on your PATH and the clean copy named `SCPS-15110.iso`, run

```sh
xdelta3 -d -s SCPS-15110.iso GPO-Blue-v0.8.0.xdelta GPO-Blue-English.iso
```

| ISO | SHA-256 |
| --- | --- |
| Original | `fa567c276ca5d5956bc09abffaba24222e6962e9c951edc904b041a37a6e21a8` |
| English | `58fe2c1bc5acf2bba04ef55d1123bd2e27a88b9736b43bf179768ebd227fad01` |

This first public release has one full patch. Earlier 0.1.x test images are unsupported inputs. Save compatibility across builds has not been established.

## Check the translation

[Review the June playthrough](docs/review-0.1.122.md) for screenshots from the classroom through the first battle. These captures show the development build. The public patch omits its virtual controller hooks.

## Translate it

Start with the [editing guide](docs/editing.md). Work from your own disc and change the English value under an existing ID. Keep the ID, game commands and substitution tokens intact.

## What is here

| Path | Purpose |
| --- | --- |
| [tools](tools) | Extraction, font, graphics and ISO build scripts |
| [English targets](work/translation/en) | Text and sprite labels keyed by ID |
| [Glossaries](work/glossary) | Names and terminology |
| [UI](work/ui) | Layouts, measurements and selected captures |
| [Changelog](CHANGELOG.md) | Public and development build history |

## Using these tools

Use 64-bit Python 3, Node.js and Pillow. Keep one clean Japanese ISO at the repository root. Run the following from that folder, editing the English targets after extraction.

```sh
python tools/gpo.py --write
python tools/corpus.py --write
python tools/build.py --write
python tools/check.py --sections --endings --assets
```

## Do not sell this

Keep this fan patch free. Supply your own copy of the game and share the patch only. The game and its artwork belong to their respective rights holders.

## Credits

**pow** leads the project. Codex assisted with extraction, translation, editing, tooling and playtesting. The editorial workflow covers accuracy, character voice and final proofreading. Human review is ongoing. English letter spacing and punctuation draw on [White Chapter](https://github.com/retro-trans/Gunparade-Orchestra-White-Chapter). Testing used PCSX2 and PINE. Retro Trans and xdelta3 provide patch installation. The preview uses the [Japanese cover](https://github.com/xlenore/ps2-covers/blob/main/covers/default/SCPS-15110.jpg).

## Status

English targets cover all 174,336 extracted dialogue rows and 10,145 inventoried battle messages. These counts exclude text rendered directly by the game and text in artwork. Some routes, menu combinations and alternate battle outcomes remain untested. Physical PS2 testing is pending. See the [changelog](CHANGELOG.md) for build details.
