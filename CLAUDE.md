# CLAUDE.md: context for future development sessions

**Story & Art**: private shelves for stories people watch, read or play. Three types: film or show, written work, game.
Each shelf has a theme its owner chooses (fantasy, space operas, anime and manga). License: MIT.

## Hard rules

- **This repo is public.** Never commit a real person's shelf, reviews or family details, in files, tests,
  screenshots or commit messages. Use made-up titles, like `SAMPLE` in `docs/app.html`.
- **No outside requests** from the app. Don't loosen the Content-Security-Policy in `docs/app.html`.
- **An AI's answer never changes stars, reviews or an existing title's status**, and nothing applies without approval.
- Escape all user, backup and AI text with `esc()`. Every backup goes through `clean()`.
- No cover art, logos or character images.

## Layout

- `docs/` is served by GitHub Pages. `docs/index.html` is the website, `docs/app.html` is the whole app.
- In the app: `clean()` validates and upgrades data, `commit()` changes the open shelf and `commitLib()`
  the set of shelves (both save, with undo), `draw()` renders,
  `pack()` fits names inside Venn regions, `prompt()` / `readAnswer()` / `planFrom()` handle the AI steps.
- `sharePack()` builds a file for friends. It must leave out reviews and dates unless the owner ticks the box.
  `SITE` in the same section holds the app's public address.
- Bookmarks are `place`, `unit` and `part`. `autoUnit()` picks the usual unit from the type and format, and `setMark()` saves.
  An AI never sets them, and `sharePack()` always leaves them out.
- `heard()` decides whether a title gets music and sound stars.
- `twins()` finds titles that share a title or story world; `others()` lists the other types a story exists in.
- `docs/DATA-FORMAT.md` describes the data. If a stored field changes, bump `version` and convert old data in `clean()`.

## Working here

- Usability standards: sortable columns, type-to-filter lists, everything usable on a phone.
- Run `python tests/ui_test.py` before each commit; `--screenshots` refreshes `docs/images`.
- The owner and AI agents working under his direction push to `main` once all tests pass. Everyone else uses pull
  requests.
