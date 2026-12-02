# terminal-jekyll-theme

Jekyll remote theme for my GitHub Pages project sites, with the same look as
[francoatmega.io](https://francoatmega.io): 7-bit ASCII, paper and ink palette,
IBM Plex Mono.

- ASCII art header of each page, figlet `standard` font, generated at build time
- subtitle of each page (`subtitle`, `description` or the site description)
- `+====` rules and `== SECTION ====` headings, each followed by a fixed prompt:
  `guest@francoatmega:~$ cat <section>.txt`
- `[01]` numbered lists, `->` bullet lists, CRT code blocks, dashed tables,
  links and buttons styled like the main site
- footer `(c) 2009-<year> francoatmega` and the visitors counter, read from
  `/api/stats` (only when served from francoatmega.io, nothing is tracked)

No menu, nothing interactive.

## Usage

1. In the project repo, `_config.yml`:

   ```yaml
   remote_theme: francoatmega/terminal-jekyll-theme
   plugins:
     - jekyll-remote-theme
   ```

2. Add `.github/workflows/pages.yml`:

   ```yaml
   name: Pages

   on:
     push:
       branches: [main]
     workflow_dispatch:

   permissions:
     contents: read
     pages: write
     id-token: write

   concurrency:
     group: pages
     cancel-in-progress: false

   jobs:
     pages:
       uses: francoatmega/terminal-jekyll-theme/.github/workflows/pages.yml@main
   ```

3. Settings -> Pages -> Source: **GitHub Actions**.

Every push regenerates the headers, so new pages get theirs automatically.

## Page options

Front matter, all optional:

| key        | what it does                                          |
| ---------- | ----------------------------------------------------- |
| `title`    | page title, also the ASCII header text                |
| `ascii`    | header text when it should differ from the title      |
| `subtitle` | line under the header (falls back to `description`)   |

Without front matter the header uses the first Markdown heading, then the
site title. Titles are uppercased and kept 7-bit clean (accents and emoji are
dropped).

## Files

- `_layouts/default.html`: header, sections, footer
- `assets/css/style.css`: the whole look
- `scripts/ascii_headers.py`: writes `_data/ascii_headers.json` (needs `pyfiglet`)
- `.github/workflows/pages.yml`: reusable build and deploy workflow

Run the generator locally:

```sh
pip install pyfiglet
python scripts/ascii_headers.py --source path/to/site
```

When the site is built without the workflow (deploy from a branch), pages fall
back to a plain text header.
