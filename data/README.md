# Data

Three collections, one JSON document per line: `items.jsonl` (137), `bosses.jsonl` (26) and `places.jsonl` (22). `soulsdb load` puts them into
MongoDB unchanged and turns them into nodes and relationships for Neo4j.

Only facts are stored: names, types, numbers and links. The sources also contain descriptions from the game and from a fan wiki. The build reads
them to find out where an item lies, but does not save them.

## Sources

| Data | File | Licence |
|---|---|---|
| bosses | [danielpmonteyro/soulsborne](https://github.com/danielpmonteyro/soulsborne/blob/748a35ba5faf135dd71234c474ffc9466732d9f8/dark-souls-1/bossData.json) | MIT, stated in its readme |
| items | [ThomasLincoln/Souls_API](https://github.com/ThomasLincoln/Souls_API/blob/e98dd8aa298434d2280e3cfe1a72b5ba57206f6b/src/database/seeds/items.js) | ISC, stated in `package.json` |

`python -m soulsdb build` downloads both files at these commits, checks their sha256 and makes the collections again. The places are the 22
places where the bosses are fought. Other areas, for example Blighttown, have no document.

Dark Souls is a trademark of its owners. This is a fan project, not affiliated with FromSoftware or Bandai Namco.

## Links between items and places

The source describes in a sentence where an item can be found. The build looks for names of places in these sentences, and the result was compared with
the text for every link:

| Links | Found | Correct | Wrong | Missed | Precision | Recall |
|---|---|---|---|---|---|---|
| coursework | 190 | 163 | 27 | 21 | 0.858 | 0.886 |
| current rule, before corrections | 200 | 184 | 16 | 0 | 0.920 | 1.000 |
| in `items.jsonl` | 184 | 184 | | | | |

Three things went wrong in the coursework:

| Cause | Wrong links | Missed links |
|---|---|---|
| shifted row | 11 | 11 |
| place mentioned in passing | 15 | |
| other spelling | 1 | 10 |

- **A shifted row.** In the item list the text for the Large Ember appears twice and the item itself is missing. The texts of the next 15 items therefore belong
  to the item one row higher. The build moves the texts back. The text for the Cage Key was
  overwritten in the source, so this item has no place.
- **Places mentioned in passing.** "By the lift to Undead Parish" is not in Undead Parish. The links of this kind are listed with a reason in
  [`link_corrections.csv`](link_corrections.csv) and removed. The list has 16 rows. One of them, Twin Humanities in the Tomb of the Giants,
  was not in the coursework: the current rule found it after the spelling was added.
- **Other spellings.** "Tomb of Giants" and "Undead Asylum" were not recognised. "Northern Undead Asylum (Return)" was read as the first visit,
  so one link led to the wrong place.

The recall of 1.000 is measured on the same texts that were used to improve the rule, so it says nothing about other texts. "Correct" means that the link agrees with the
source. Nobody checked the source against the game.

`submitted_links.csv` holds the links from the coursework, `link_quality.json` the numbers from both tables. `SHA256SUMS` has the checksums of the
three collections, the build writes it and a test compares them.
