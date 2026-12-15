# CLAUDE.md

Personal site of Sultan Omurzakov: bio, CV and blog. `build.py` turns `site/` into static HTML in `_site/`,
and GitHub Actions deploys it on every push to `main`. See `README.md` for the layout and how to write a post.

## Commands

Python always runs from the venv at `~/repos/venv/` (never create another one).

- Build: `./build.sh`
- Preview with drafts: `./build.sh --serve` (http://localhost:8000), or the `site` entry in `.claude/launch.json`
- Draw a header image: `~/repos/venv/bin/python tools/heroes/<script>.py site/static/img/<slug>-hero.png` (needs Pillow, already in the venv)

## Every blog post needs these before it is pushed

1. A TLDR at the top (see below).
2. A header image with alt text (see below).
3. A Humanizer pass over the post's prose (see below).
4. A clean `./build.sh`, and a look at the post in the preview at desktop and mobile widths.

This applies to new posts and to any later change to a post's text.

## TLDR

Put it first in the post body, right after the front matter.

- Markdown post: `> **TLDR:** ...` as one blockquote paragraph.
- HTML post with `layout: post`: `<blockquote><p><strong>TLDR:</strong> ...</p></blockquote>` placed before the post's own
  wrapper, so it is a direct child of the page's `.prose` block and gets the site's blockquote style.

How to write it:

- 3 to 5 sentences, about 60 to 120 words. One paragraph, no bullets.
- Lead with the post's main claim. Then the one or two facts or numbers that carry it, then what the reader should
  conclude or do. A reader who stops after the TLDR should still get the argument.
- Use only claims, numbers, names and dates that are already in the post, and keep the post's hedges: if the post says
  "reportedly", "by Anthropic's account" or "my default", the TLDR says so too. Never add a new fact, figure or link.
- Don't copy the front matter `summary` or the first paragraph word for word. The summary is a one-line teaser for the
  index; the TLDR is the whole argument in brief.
- Write in the author's voice (first person is fine), plain words, no em dashes. Spell out an acronym the first time.
- After writing it, check every number in it against the post.

## Header image

Each post has one wide, original illustration under the title. It is also the post's `og:image` for link previews.

Front matter:

```yaml
image: /assets/img/<slug>-hero.png
image_alt: 'What the picture shows, including any text in it.'
```

Quote `image_alt` with single quotes when it contains a colon (YAML breaks otherwise), and double any single quote
inside it (`''`). The template renders the image as wide as the post column (48rem); `build.py` handles `og:image`.

How to make one:

- Draw it with a Pillow script in `tools/heroes/<slug>.py` that takes the output path as its only argument, and save the
  PNG to `site/static/img/<slug>-hero.png`. Start from one of the existing scripts:
  - `feature_request.py`: tiles flowing into a panel, with text labels
  - `role_mining.py`: grids of cells and math symbols
  - `fx_windfall.py`: icons (bank facades) and a stream of symbols
- Size 2400 × 1000 px (12:5). Draw at 2× and downsample with LANCZOS for smooth edges. Keep the file under about 400 KB.
- Show the post's central idea or mechanism as one simple visual metaphor that a reader gets in a couple of seconds:
  startups turning into checkbox features, a matrix factored into two smaller ones, money flowing past sanctioned banks.
- Style, shared by all posts:
  - flat shapes with rounded corners, no gradients, photos, textures or 3D
  - background sand `(239, 233, 223)`, primary navy `(20, 45, 85)`, empty or neutral cells `(226, 218, 204)`
  - accents from `(217, 115, 78)` orange, `(226, 176, 74)` ochre, `(108, 154, 139)` sage, `(79, 124, 172)` blue,
    `(181, 100, 140)` plum, `(138, 111, 176)` violet; red `(180, 35, 24)` only for "blocked" or "bad"
  - text in Helvetica Neue (`/System/Library/Fonts/HelveticaNeue.ttc`, index 1 bold, 0 regular), in muted grey
    `(93, 100, 112)` or navy
  - leave a margin of at least about 80 px, and keep the composition roughly centered
- Text: optional, at most a few short labels. The image shows at about 664 to 768 px wide, so a label needs at least
  44 px (titles 60 px) at full size to stay readable.
- Don't use logos, trademarks, real people, product screenshots or another site's illustration style. Don't draw
  something that looks like a data chart unless it really plots the post's own numbers.
- Check the result: open the PNG, then look at the post in the preview at desktop and mobile widths. Write `image_alt` to
  describe what the picture shows, including its labels.

## Humanizer pass before pushing

Before pushing any new or changed post to the remote, run the Humanizer skill (`humanizer:humanizer`, from the
Humanizer plugin) on the post file and apply its rewrite.

- Run it on the whole post, the TLDR included. Code, tables of data, YAML front matter and link targets stay as they are.
- Keep every fact, number, date, name, quote and link exactly. Only wording and structure change.
- Check that: extract URLs and numbers from the post before and after the pass and diff them. They must match.
- Keep the author's first-person voice. Hedges that are in the sources stay.
- Rebuild and look at the post again after the pass.

## Commits and pushes

- Commit or push only when Sultan asks.
- Commits carry only Sultan's authorship. Never add a `Co-Authored-By: Claude` trailer or any other Claude or AI
  attribution to commit messages or PR descriptions.
- `main` deploys straight to the live site, so a push publishes.
