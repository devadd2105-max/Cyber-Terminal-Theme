# Cyber Terminal Theme

The shared look for my cybersecurity projects: a terminal window in the navy, royal blue and yellow of my [portfolio site](https://devadd2105-max.github.io/). One JSON file per project becomes a GitHub Pages site and a matching README banner.

Built by Balamurugan **Devadarshan**.

## Use it on a project

```bash
# in the project's folder, with this repo next to it
python ../Cyber-Terminal-Theme/kit/build.py site.json . --readme README.md
```

That writes:

| File | What it is |
|---|---|
| `index.html` | The project page, served by GitHub Pages from the repo root |
| `assets/terminal.css` | The shared stylesheet, copied from `kit/terminal.css` |
| `assets/banner.svg` | A terminal-window banner with the project name, tagline and techniques |
| `.nojekyll` | Tells Pages to serve the files as they are |
| `README.md` | Gets the banner and a link row at the top, between `terminal-header` marker comments, so running it again replaces it |

Standard library only. Start from `example/site.json`.

## site.json

| Key | Meaning |
|---|---|
| `name`, `slug`, `repo` | Display name, folder-style name for the prompt (`~/log-lens`), and `owner/repo` |
| `tagline`, `banner_tagline` | One line under the name; the banner's version can be shorter |
| `summary` | Two or three sentences under the tagline, also used as the page description |
| `chips` | ATT&CK technique IDs and tools; the first five go on the banner |
| `stats` | Metric cards: `value`, `label`, optional `note` |
| `sections` | Each has an `id`, a `title` and `blocks` |

Block types: `p` (paragraph), `table` (`head`, `rows`, optional `num` for number columns), `code` (lines starting `$ ` get a yellow prompt, `#` lines are comments), `log` (items with a `tag` of `ok`, `warn` or `info` and a short `label` such as LIMIT or PASS), and `callout`. Text can use `` `code` ``, `**bold**` and `[label](https://link)`.

## The palette

| Role | Colour |
|---|---|
| Background | `#060b1f` night navy (the portfolio's dark mode) |
| Panels | `#0b1330`, `#101a42`, lines `#27387a` |
| Royal blue | `#1236d6` (the portfolio's brand blue), `#8aa0ff` for blue text |
| Yellow | `#fdc500` and `#ffd84a` |
| Text | `#e8edff`, muted `#b6c2ef` |
| Fonts | Manrope for text, the system monospace for headings, prompts and code |

Headings read like shell commands (`$ results`), results sit in metric cards, and limits are tagged lines in a log, so every project shows its honest limits the same way.
