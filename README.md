# 13th Age 2E Character Sheets

**To use the sheet, start in the [13th Age 2E Character Sheets folder on Google Drive](https://drive.google.com/drive/folders/1DZTmuf8IzaTWofYfK-axAHYpbRKMoGW4)**: open the template and choose **File > Make a copy**. The [GitHub repository](https://github.com/freiheit/13th-age-character-sheets) tracks how it's made. The sheets themselves are only links there (the `.url` files).

Google Sheets character sheets for **13th Age 2nd Edition**. The sheet does the arithmetic and keeps track of what you've used. It shows what to roll, and you roll however your group does.

## What's here

| Item | What it is |
|---|---|
| **13th Age 2E Character Sheet (template v5.1)** | The blank template. **File > Make a copy** to start a character, then read its *Start here* tab. |
| **Pregens/** | Ready-to-play characters. *Pelgrane* has the publisher's 2E pregenerated builds at levels 1 and 10 (level 10 with full magic item loadouts), *Freiheit Jedi Monk* has a Jedi-inspired monk at every level from 1 to 10, and *Rows to copy* has ready-made power and item rows for your own character. See the README in that folder. |
| **Archive/** | Older versions kept for reference: the 1E sheet that inspired this one, templates v1 to v5, and the pregens on templates v2 to v5, in one folder per template version. Use the v5.1 template for new characters. |
| **Development/** | How the sheet was made: changelog, requirements, specs, design rules, build scripts and every surviving version of the sheet's script. For anyone who wants to build their own version. See the README in that folder. |
| **Testing/** | Unfinished drafts, when there are any. Don't build a character on these. |

## The tabs

| Tab | What it's for |
|---|---|
| **Start here** | What to do for each common task, what the colors mean, links |
| **Character** | Abilities, class, attack types, class resources, bonuses, notes |
| **Items** | Magic items and attunement, one-use items, gear and gold |
| **Powers** | Everything you can use: powers, spells, talents, feats |
| **Battle** | The one tab you need in a fight |
| **Arc and level** | Full heal-up, incremental advances, level up, and a log of what the sheet did |

## Features

- **2E rules**: defenses, HP, recoveries, attack and damage come from class, level and ability scores, at every tier.
- **Damage and healing**: type a number under Damage or Heal, `15/2` for half, or `=60` to set your HP. Damage rounds down and healing rounds up. Temp HP goes first. Recoveries heal the average, or the total you rolled.
- **One Battle list**: attacks, powers and magic item powers in one place, each with its roll and its use boxes. End battle and Full heal-up bring the right uses back.
- **Bonuses and conditions that end on time**: at the end of the battle, the start or end of your turn, your next hit, or the end of an attack cycle. Conditions apply their own penalties.
- **Class resources**: Ki, Bravado, Momentum and so on. A power whose usage says `1 Ki` spends one when you tick it.
- **Follow-ups**: rows under a power for what happens on a hit, a miss, an odd roll or an even hit.
- **Magic items**: tier bonuses, the attunement limit, and a finder for items in the *Gamemaster's Guide*.
- **Your own formulas**: a bonus can be a formula, such as "+2 while staggered", and everything important has a name (`STR_MOD`, `LEVEL`, `HP_CUR`).

The tick boxes use a small Apps Script that copies with the sheet. Google may ask you to allow it the first time. If the boxes do nothing, see *Script setup* on the *Start here* tab.

## Links

- Blog post about how and why I made these sheets: https://freiheit.wtf/2026/12/thing-i-did-gsheets-13th-age-2e-character-sheets/
- Pelgrane's 2E pregenerated character builds (blog series): https://pelgranepress.com/?s=%2213th%20Age%202e%20Pregenerated%20Character%20Builds%22
- 13th Age 2E (Pelgrane Press): https://pelgranepress.com/13th-age-second-edition/
- 13th Age 2E SRD (free rules reference, the nine core classes): https://pelgranepress.com/files/13th_Age/13th_Age_2e_System_Reference_Document_V2_0_Letter.pdf
- 13 True Ways (monk and other extra classes): https://pelgranepress.com/product/13-true-ways/
- Converting 13 True Ways classes to 2E (Pelgrane): https://pelgranepress.com/2025/07/31/converting-13-true-ways-classes-to-13th-age-2e/
- 13th Age 1E SRD (older rules): https://www.13thagesrd.com/
- Dice roller bot for Discord: https://github.com/freiheit/MvKDiceBot (13th Age rolls and escalation die tracking)

## Credits

- **13th Age** was designed by Rob Heinsoo and Jonathan Tweet and is published by **Pelgrane Press**. Rules text referenced on these sheets (page numbers like HH68 point to the *Heroes' Handbook*, GMG to the *Gamemaster's Guide*) belongs to Pelgrane. Buy the books; these sheets don't replace them.
- The pregenerated builds are by **Jay Godden**, from Pelgrane's *13th Age 2E Pregenerated Character Builds* blog series. Each pregen sheet links its original post.
- Some of the Jedi Monk's talents and forms are from *Dark Alleys & Twisted Paths*, © 2019 **Kinoko Games**, a third-party book: https://www.drivethrurpg.com/en/product/295925
- Sheet design and scripting: freiheit, built with help from Claude (Anthropic).

This is an unofficial fan project and is not affiliated with or endorsed by Pelgrane Press.

This character sheet project uses trademarks and/or copyrights owned by Fire Opal Media Inc., which are used under the Fire Opal Media Inc., [13th Age Community Use Policy](https://pelgranepress.com/2020/11/09/13th-age-community-use-policy/). We are expressly prohibited from charging you to use or access this content. This character sheet project is not published, endorsed, or specifically approved by Fire Opal Media.

The permission in that policy is personal to freiheit and doesn't pass on with the CC license. If you publish your own version, follow the policy yourself: keep it free, include the notice with your project's name in it, and tell Pelgrane Press or Fire Opal Media about it.

---

The sheet design, formulas, scripts and these notes are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) (full text in `LICENSE`). 13th Age content, including the pregenerated builds, belongs to Pelgrane Press. To view a copy of this license, visit https://creativecommons.org/licenses/by-nc-sa/4.0/
