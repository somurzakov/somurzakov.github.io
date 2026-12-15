#!/usr/bin/env python3
"""Build the static site in site/ into _site/.

Usage:
  python build.py            build the site
  python build.py --drafts   also build posts in site/drafts/
  python build.py --serve    build, then serve on http://localhost:8000 (implies --drafts)

Languages: the first code in config.yaml `languages` is the main language, served at the root.
Every other language is served under /<code>/. A translation of `about.md`, `data/cv.yaml`,
`data/home.yaml` or a post sits next to the original with the language code before the extension:
`about.ru.md`, `data/cv.ru.yaml`, `posts/2026-12-14-my-post.ru.md`. Interface text is in
`site/i18n.yaml`.
"""

from __future__ import annotations

import argparse
import datetime as dt
import functools
import hashlib
import http.server
import math
import re
import shutil
import socketserver
from dataclasses import dataclass, field
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

import jinja2
import markdown
import yaml
from pygments.formatters import HtmlFormatter

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "site"
OUT = ROOT / "_site"

# Filled in by build(): language codes (main one first) and interface text per language.
LANGS: list[str] = ["en"]
I18N: dict[str, dict] = {}
MD_EXTENSIONS = ["fenced_code", "codehilite", "tables", "footnotes", "attr_list", "toc", "smarty"]
MD_CONFIG = {"codehilite": {"css_class": "highlight", "guess_lang": False}}


def md(text: str) -> str:
    return markdown.markdown(text or "", extensions=MD_EXTENSIONS, extension_configs=MD_CONFIG)


def md_inline(text: str) -> str:
    """Markdown for a single line: no wrapping <p>."""
    html = markdown.markdown(str(text or ""), extensions=["smarty"])
    return re.sub(r"^<p>(.*)</p>$", r"\1", html.strip(), flags=re.S)


# --------------------------------------------------------------------------- languages

def prefix(lang: str) -> str:
    """URL prefix for a language: "" for the main one, "/ru" for Russian."""
    return "" if lang == LANGS[0] else f"/{lang}"


def long_date(d: dt.date, lang: str) -> str:
    t = I18N[lang]
    return t["date_long"].format(d=d.day, mon=t["months_long"][d.month - 1], y=d.year)


def split_lang(path: Path) -> tuple[str, str]:
    """'2026-12-14-post.ru' -> ('2026-12-14-post', 'ru'); no code -> main language."""
    stem, _, code = path.stem.rpartition(".")
    if stem and code in LANGS[1:]:
        return stem, code
    return path.stem, LANGS[0]


def localized(path: Path, lang: str) -> Path:
    """about.md -> about.ru.md. Falls back to the main-language file (with a warning)."""
    if lang == LANGS[0]:
        return path
    p = path.with_name(f"{path.stem}.{lang}{path.suffix}")
    if p.exists():
        return p
    print(f"warning: no {lang} translation of {path.relative_to(SRC)}; using {LANGS[0]}")
    return path


# --------------------------------------------------------------------------- posts

@dataclass
class Post:
    title: str
    date: dt.date
    slug: str
    body_html: str
    summary: str = ""
    tags: list[str] = field(default_factory=list)
    reading_minutes: int = 1
    standalone: bool = False  # .html post: published as its own full page
    raw_html: bool = False  # body is HTML (standalone page, or a fragment shown in the post template)
    image: str = ""  # optional wide header image under the title, also used as og:image
    image_alt: str = ""
    lang: str = "en"

    @property
    def tag_links(self) -> list[tuple[str, str]]:
        names = I18N[self.lang].get("tags") or {}
        return [(names.get(t, t), f"{prefix(self.lang)}/blog/category/{slugify(t)}/") for t in self.tags]

    @property
    def url(self) -> str:
        return f"{prefix(self.lang)}/blog/{self.slug}/"

    @property
    def date_human(self) -> str:
        return long_date(self.date, self.lang)


FRONT_MATTER = re.compile(r"^---\s*\n(.*?)\n---\s*\n(.*)$", re.S)


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")


def read_post(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    m = FRONT_MATTER.match(text)
    if not m:
        raise SystemExit(f"{path}: missing front matter (--- title/date --- block at the top)")
    return yaml.safe_load(m.group(1)) or {}, m.group(2)


# Front matter a translation takes from the original when it doesn't set it itself.
INHERITED = ("date", "slug", "layout", "categories", "tags", "image", "image_alt", "draft")


def load_post(path: Path, allow_draft: bool = False, meta: dict | None = None, body: str | None = None,
              lang: str | None = None) -> Post | None:
    if meta is None:
        meta, body = read_post(path)
    stem, file_lang = split_lang(path)
    lang = lang or file_lang
    if meta.get("draft") and not allow_draft:
        return None
    date = meta.get("date")
    name_date = re.match(r"(\d{4}-\d{2}-\d{2})-(.+)$", stem)
    if date is None and name_date:
        date = name_date.group(1)
    if isinstance(date, str):
        date = dt.date.fromisoformat(date)
    if not isinstance(date, dt.date) or "title" not in meta:
        raise SystemExit(f"{path}: front matter needs 'title' and 'date' (YYYY-MM-DD)")
    slug = meta.get("slug") or (name_date.group(2) if name_date else stem)
    raw_html = path.suffix == ".html"
    # .html posts are full pages unless the front matter says `layout: post`,
    # in which case the body is an HTML fragment rendered inside post.html.
    standalone = raw_html and meta.get("layout") != "post"
    text_only = re.sub(r"<(script|style)\b.*?</\1>", " ", body, flags=re.S)  # inline charts aren't reading time
    if raw_html:
        text_only = re.sub(r"<[^>]+>", " ", text_only)
    words = len(re.findall(r"\w+", text_only))
    tags = list(meta.get("categories") or []) + list(meta.get("tags") or [])
    return Post(
        title=meta["title"],
        date=date,
        slug=slug,
        body_html=body if raw_html else md(body),
        summary=meta.get("summary", ""),
        tags=list(dict.fromkeys(str(t) for t in tags)),
        reading_minutes=max(1, math.ceil(words / 230)),
        standalone=standalone,
        raw_html=raw_html,
        image=meta.get("image", ""),
        image_alt=meta.get("image_alt", ""),
        lang=lang,
    )


def load_posts(include_drafts: bool) -> dict[str, list[Post]]:
    """Posts per language. A translation inherits date, slug, categories and image from its original."""
    def found(folder: str) -> list[Path]:
        return sorted(f for f in (SRC / folder).glob("*") if f.suffix in (".md", ".html"))

    files = [(f, False) for f in found("posts")]
    if include_drafts:
        files += [(f, True) for f in found("drafts")]
    originals = {}  # (folder, stem, suffix) -> front matter of the main-language file
    for f, _ in files:
        stem, lang = split_lang(f)
        if lang == LANGS[0]:
            originals[(f.parent, stem, f.suffix)] = read_post(f)[0]
    posts: dict[str, list[Post]] = {lang: [] for lang in LANGS}
    for f, allow in files:
        stem, lang = split_lang(f)
        meta, body = read_post(f)
        if lang != LANGS[0]:
            base = originals.get((f.parent, stem, f.suffix))
            if base is None:
                raise SystemExit(f"{f}: translation without an original ({stem}{f.suffix})")
            meta = {**{k: base[k] for k in INHERITED if k in base}, **meta}
            if "date" not in meta and (d := re.match(r"(\d{4}-\d{2}-\d{2})-", stem)):
                meta["date"] = d.group(1)
        post = load_post(f, allow, meta, body, lang)
        if post:
            posts[lang].append(post)
    for lang, items in posts.items():
        slugs = [p.slug for p in items]
        dupes = {s for s in slugs if slugs.count(s) > 1}
        if dupes:
            raise SystemExit(f"Duplicate {lang} post slugs: {', '.join(sorted(dupes))}")
        items.sort(key=lambda p: p.date, reverse=True)
    main = {p.slug for p in posts[LANGS[0]]}
    for lang in LANGS[1:]:
        missing = sorted(main - {p.slug for p in posts[lang]})
        if missing:
            print(f"warning: no {lang} translation of: {', '.join(missing)}")
    return posts


# --------------------------------------------------------------------------- CV

def fmt_date(value, lang: str = "en") -> str:
    if value is None or value == "":
        return ""
    months = I18N[lang]["months_short"]
    if isinstance(value, dt.date):
        return f"{months[value.month - 1]} {value.year}"
    s = str(value).strip()
    if s.lower() == "present":
        return I18N[lang]["present"]
    if re.fullmatch(r"\d{4}-\d{2}(-\d{2})?", s):
        y, mth = s.split("-")[:2]
        return f"{months[int(mth) - 1]} {y}"
    return s


def date_range(entry: dict, lang: str = "en") -> str:
    if entry.get("date"):
        return fmt_date(entry["date"], lang)
    start, end = fmt_date(entry.get("start_date"), lang), fmt_date(entry.get("end_date"), lang)
    return f"{start} – {end}" if start and end else start or end


def section_title(key: str, lang: str = "en") -> str:
    named = (I18N[lang].get("cv_sections") or {}).get(key)
    if named:
        return named
    return key.replace("_", " ").title() if key == key.lower() else key


def load_cv(lang: str = "en") -> dict:
    """The CV in one language. A translation (data/cv.ru.yaml) keeps the English section keys."""
    path = localized(SRC / "data" / "cv.yaml", lang)
    data = yaml.safe_load(path.read_text(encoding="utf-8"))["cv"]
    sections = []
    for key, entries in (data.get("sections") or {}).items():
        items = []
        for e in entries:
            if isinstance(e, str):
                items.append({"kind": "text", "html": md_inline(e)})
            elif "company" in e:
                items.append({
                    "kind": "job",
                    "title": md_inline(e["company"]),
                    "subtitle": md_inline(e.get("position", "")),
                    "where": e.get("location", ""),
                    "when": date_range(e, lang),
                    "bullets": [md_inline(h) for h in e.get("highlights") or []],
                })
            elif "institution" in e:
                degree = e.get("degree", "")
                area = e.get("area", "")
                items.append({
                    "kind": "job",
                    "title": md_inline(e["institution"]),
                    "subtitle": md_inline(", ".join(x for x in (degree, area) if x)),
                    "where": e.get("location", ""),
                    "when": date_range(e, lang),
                    "bullets": [md_inline(h) for h in e.get("highlights") or []],
                })
            elif "label" in e:
                items.append({"kind": "skill", "label": md_inline(e["label"]), "html": md_inline(e.get("details", ""))})
            elif "name" in e:
                items.append({
                    "kind": "entry",
                    "title": md_inline(e["name"]),
                    "where": md_inline(e.get("location", "")),
                    "when": date_range(e, lang),
                    "html": md_inline(e.get("summary", "")),
                })
            elif "number" in e or "bullet" in e:
                items.append({"kind": "text", "html": md_inline(e.get("number") or e.get("bullet"))})
        sections.append({"title": section_title(key, lang), "id": re.sub(r"[^a-z0-9]+", "-", key.lower()).strip("-"), "items": items})
    return {"name": data.get("name", ""), "headline": data.get("headline", ""), "sections": sections}


def load_home(lang: str) -> dict:
    """Selected work and the personal line on the home page (data/home.yaml)."""
    data = yaml.safe_load(localized(SRC / "data" / "home.yaml", lang).read_text(encoding="utf-8"))
    return {
        "work": [{"title": md_inline(w["title"]), "html": md_inline(w["text"])} for w in data.get("work") or []],
        "outside": md_inline(data.get("outside", "")),
    }


# --------------------------------------------------------------------------- feed

def atom_feed(config: dict, posts: list[Post], lang: str) -> str:
    base = config["url"].rstrip("/")
    home = f"{base}{prefix(lang)}/"
    title = I18N[lang]["feed_title"]
    updated = max((p.date for p in posts), default=dt.date.today())
    def ts(d: dt.date) -> str:
        return dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc).isoformat()
    entries = "".join(
        f"""
  <entry>
    <title>{xml_escape(p.title)}</title>
    <link href="{base}{p.url}"/>
    <id>{base}{p.url}</id>
    <updated>{ts(p.date)}</updated>
    <summary>{xml_escape(p.summary)}</summary>
    <content type="html">{xml_escape(p.summary if p.raw_html else p.body_html)}</content>
  </entry>"""
        for p in posts[:20]
    )
    return f"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="{lang}">
  <title>{xml_escape(title)}</title>
  <link href="{home}"/>
  <link rel="self" href="{home}feed.xml"/>
  <id>{home}</id>
  <updated>{ts(updated)}</updated>
  <author><name>{xml_escape(config['author'])}</name></author>{entries}
</feed>
"""


# --------------------------------------------------------------------------- build

def build(include_drafts: bool = False) -> None:
    config = yaml.safe_load((SRC / "config.yaml").read_text(encoding="utf-8"))
    LANGS[:] = config.get("languages") or ["en"]
    I18N.clear()
    I18N.update(yaml.safe_load((SRC / "i18n.yaml").read_text(encoding="utf-8")))
    for lang in LANGS:
        if lang not in I18N:
            raise SystemExit(f"site/i18n.yaml has no '{lang}' section")
    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(SRC / "templates"),
        autoescape=jinja2.select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    # Short content hash for the stylesheet URL, so browsers fetch the new CSS
    # whenever it changes instead of reusing a cached copy.
    css_version = hashlib.sha256((SRC / "static" / "style.css").read_bytes()).hexdigest()[:10]
    env.globals.update(site=config, year=dt.date.today().year, css_version=css_version,
                       languages=[(lang, I18N[lang]) for lang in LANGS])

    posts = load_posts(include_drafts)

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(SRC / "static", OUT / "assets")
    # Files served as-is at the site root (e.g. search-engine verification files)
    if (SRC / "root").is_dir():
        shutil.copytree(SRC / "root", OUT, dirs_exist_ok=True)
    css = HtmlFormatter(style="friendly").get_style_defs(".highlight")
    dark_fmt = HtmlFormatter(style="github-dark")
    # Dark highlighting follows the theme switch (data-theme on <html>); the media
    # query covers readers without JavaScript.
    dark = dark_fmt.get_style_defs('[data-theme="dark"] .highlight')
    dark_nojs = dark_fmt.get_style_defs(":root:not([data-theme]) .highlight")
    (OUT / "assets" / "pygments.css").write_text(
        css + "\n" + dark + "\n@media (prefers-color-scheme: dark) {\n" + dark_nojs + "\n}\n", encoding="utf-8"
    )

    base = config["url"].rstrip("/")
    sitemap: list[str] = []

    def render(template: str, lang: str, path: str, alternates: dict[str, str] | None = None, **ctx) -> None:
        """Render one page. `path` is the language-neutral URL path ("/blog/"); `alternates`
        maps each language that has this page to its URL (default: every language)."""
        url = prefix(lang) + path
        if alternates is None:
            alternates = {l: prefix(l) + path for l in LANGS}
        t = I18N[lang]
        ctx.update(
            lang=lang, t=t, L=prefix(lang),
            # Language menu: the same page in each language, or that language's home page.
            lang_links=[(l, I18N[l], alternates.get(l, prefix(l) + "/")) for l in LANGS],
            hreflangs=[(l, base + u) for l, u in alternates.items()],
            x_default=base + alternates[LANGS[0]] if LANGS[0] in alternates else None,
        )
        if path != "/404.html":
            ctx.setdefault("canonical", base + url)
            sitemap.append(url)
        dest = OUT / (url.lstrip("/") + ("index.html" if url.endswith("/") else ""))
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(env.get_template(template).render(**ctx), encoding="utf-8")

    by_slug: dict[str, dict[str, Post]] = {}
    for lang in LANGS:
        for post in posts[lang]:
            by_slug.setdefault(post.slug, {})[lang] = post

    for lang in LANGS:
        t = I18N[lang]
        cv = load_cv(lang)
        about_html = md(localized(SRC / "about.md", lang).read_text(encoding="utf-8"))
        lp = posts[lang]
        render("home.html", lang, "/", page="home", about_html=about_html, posts=lp[:4], cv=cv,
               home=load_home(lang))
        render("cv.html", lang, "/cv/", page="cv", cv=cv, title=t["cv_title"])
        render("blog.html", lang, "/blog/", page="blog", posts=lp, title=t["blog_title"])
        for post in lp:
            alternates = {l: p.url for l, p in by_slug[post.slug].items()}
            if post.standalone:
                write_standalone(post, config)
                sitemap.append(post.url)
            else:
                render("post.html", lang, f"/blog/{post.slug}/", alternates, page="blog", post=post, title=post.title)
        categories: dict[str, list[Post]] = {}
        for post in lp:
            for tag in post.tags:
                categories.setdefault(tag, []).append(post)
        for tag, tagged in categories.items():
            name = (t.get("tags") or {}).get(tag, tag)
            cat_path = f"/blog/category/{slugify(tag)}/"
            alternates = {l: prefix(l) + cat_path for l in LANGS if any(tag in p.tags for p in posts[l])}
            render("blog.html", lang, cat_path, alternates, page="blog",
                   posts=tagged, category=name, title=t["category_title"].format(tag=name))
        feed = OUT / prefix(lang).lstrip("/") / "feed.xml"
        feed.parent.mkdir(parents=True, exist_ok=True)
        feed.write_text(atom_feed(config, lp, lang), encoding="utf-8")
    # GitHub Pages serves one 404 page for the whole site, in the main language.
    render("404.html", LANGS[0], "/404.html", page="404", title=I18N[LANGS[0]]["not_found_title"])

    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{base}{u}</loc></url>\n" for u in sitemap)
        + "</urlset>\n",
        encoding="utf-8",
    )
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    counts = ", ".join(f"{len(posts[l])} {l}" for l in LANGS)
    print(f"Built posts ({counts}) into {OUT.relative_to(ROOT)}/")


BACK_BAR = (
    '<nav style="font:14px/1.4 system-ui,-apple-system,sans-serif;padding:10px max(5vw,16px);'
    'border-bottom:1px solid rgba(128,128,128,.3);display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap">'
    '<a href="{home}" style="color:inherit;font-weight:600;text-decoration:none">{site}</a>'
    '<span><a href="{blog}" style="color:inherit">{back}</a> · {date}{cats}</span></nav>'
)


def write_standalone(post: Post, config: dict) -> None:
    """Publish a full-HTML post as-is, with a slim bar linking back to the site."""
    t, L = I18N[post.lang], prefix(post.lang)
    cats = "".join(f' · <a href="{u}" style="color:inherit">{n}</a>' for n, u in post.tag_links)
    bar = BACK_BAR.format(home=L + "/", site=t["site_title"], blog=L + "/blog/", back=t["all_posts_back"],
                          date=post.date_human, cats=cats)
    html, n = re.subn(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + bar, post.body_html, count=1)
    if not n:
        raise SystemExit(f"{post.slug}: standalone post has no <body> tag")
    dest = OUT / post.url.lstrip("/") / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html, encoding="utf-8")


def serve(port: int = 8000) -> None:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", port), handler) as httpd:
        print(f"Serving on http://localhost:{port}  (Ctrl+C to stop)")
        httpd.serve_forever()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--drafts", action="store_true", help="include posts in site/drafts/")
    ap.add_argument("--serve", action="store_true", help="serve on localhost:8000 after building")
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args()
    build(include_drafts=args.drafts or args.serve)
    if args.serve:
        serve(args.port)
