# Bookle 📚

A cozy, funny shelving puzzle. Every book on the returns cart has a wish ("Top shelf. I like to look down on people."). The shelves have exactly enough room, so every book matters. Make them all happy 💖.

Play it at https://bookle.dicele.io

## Run locally

Open `index.html` in a browser. To keep your saves, serve the folder (browsers block storage on `file://`/`data:` pages in some setups):

```bash
python -m http.server 8417
```

Then go to http://localhost:8417.

## Languages

English and German. The game picks German when the browser is set to German; the EN/DE switch on the start screen (and the EN/DE button in the top bar) changes it any time. German texts live in `i18n-de.js`. English stays the reference: saves and `dailies.js` keep the English titles and lines, and German book titles and lines are mapped onto them, so switching never changes a puzzle or your progress.

## Modes

- **Daily Bookle**: three seeded puzzles per day, the same for everyone: 🌱 Easy (2×4 shelf, 6 books, one wish each), 🌿 Medium (3×4, 10 books) and 🌳 Hard (3×5, 12 books, the original Daily). Fewer moves earn a better title, and you can share each result. The streak counts days: one on-time solve of any level keeps it going.
- **📅 Calendar**: every Daily so far, with a ✓ and your title on each solved day. Past days can be played late; they get a ✓ but never change your streak.
- **My Library**: endless days. The shelves grow from 2×3 to 4×6, books get pickier (two wishes, then Legendary books with a glowing gold seal), and you earn 💧 ink for upgrades: snack jar, lamp, fern, fairy lights, a library cat, a rug, a disco ball and a golden bookmark.

## Things to collect

- **96 books** in the Bookdex, plus golden editions of Legendary books
- **24 bookmark charms** (common to legendary) from perfect days and solved Dailies
- **26 stickers** for things like combos, streaks, witnessing a sneeze or a tantrum

## How puzzles work

Books care about their row, their column, their left and right neighbors, the slot above or below, the decor next to them, or who else is on their shelf. Each puzzle is built from a real solved arrangement, so every puzzle can be solved, and the Hint button uses that arrangement.

Grumpy books don't stay quiet: they complain, argue with neighbors, sneeze at the cat, get a rain cloud and eventually throw a tantrum. Happy books bop to the music, and a perfect shelf starts a dance party.

## Daily puzzles are frozen

Dailies are generated once and stored in `dailies.js` (Hard), `dailies-medium.js` and `dailies-easy.js` (one line per day, currently #1 to #500, until March 2028). The game loads them from there, so later changes to the generator, titles or lines never change a puzzle someone already played. The file is append-only:

```bash
python tools/dailies.py extend --to 600   # add days #501-#600 for all three levels
python tools/dailies.py check             # fail if any committed day changed
```
