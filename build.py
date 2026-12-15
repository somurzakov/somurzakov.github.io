#!/usr/bin/env python3
"""Build the static site in site/ into _site/.

Usage:
  python build.py            build the site
  python build.py --drafts   also build posts in site/drafts/
  python build.py --serve    build, then serve on http://localhost:8000 (implies --drafts)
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

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "June", "July", "Aug", "Sept", "Oct", "Nov", "Dec"]
MD_EXTENSIONS = ["fenced_code", "codehilite", "tables", "footnotes", "attr_list", "toc", "smarty"]
MD_CONFIG = {"codehilite": {"css_class": "highlight", "guess_lang": False}}


def md(text: str) -> str:
    return markdown.markdown(text or "", extensions=MD_EXTENSIONS, extension_configs=MD_CONFIG)


def md_inline(text: str) -> str:
    """Markdown for a single line: no wrapping <p>."""
    html = markdown.markdown(str(text or ""), extensions=["smarty"])
    return re.sub(r"^<p>(.*)</p>$", r"\1", html.strip(), flags=re.S)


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

    @property
    def tag_links(self) -> list[tuple[str, str]]:
        return [(t, f"/blog/category/{slugify(t)}/") for t in self.tags]

    @property
    def url(self) -> str:
        return f"/blog/{self.slug}/"

    @property
    def date_human(self) -> str:
        return f"{MONTHS[self.date.month - 1]} {self.date.day}, {self.date.year}"


FRONT_MATTER = re.compile(r"^---\s*\n(.*?)\n---\s*\n(.*)$", re.S)


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")


def load_post(path: Path, allow_draft: bool = False) -> Post | None:
    text = path.read_text(encoding="utf-8")
    m = FRONT_MATTER.match(text)
    if not m:
        raise SystemExit(f"{path}: missing front matter (--- title/date --- block at the top)")
    meta, body = yaml.safe_load(m.group(1)) or {}, m.group(2)
    if meta.get("draft") and not allow_draft:
        return None
    date = meta.get("date")
    name_date = re.match(r"(\d{4}-\d{2}-\d{2})-(.+)$", path.stem)
    if date is None and name_date:
        date = name_date.group(1)
    if isinstance(date, str):
        date = dt.date.fromisoformat(date)
    if not isinstance(date, dt.date) or "title" not in meta:
        raise SystemExit(f"{path}: front matter needs 'title' and 'date' (YYYY-MM-DD)")
    slug = meta.get("slug") or (name_date.group(2) if name_date else path.stem)
    raw_html = path.suffix == ".html"
    # .html posts are full pages unless the front matter says `layout: post`,
    # in which case the body is an HTML fragment rendered inside post.html.
    standalone = raw_html and meta.get("layout") != "post"
    text_only = re.sub(r"<(script|style)\b.*?</\1>|<[^>]+>", " ", body, flags=re.S) if raw_html else body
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
    )


def load_posts(include_drafts: bool) -> list[Post]:
    def found(folder: str) -> list[Path]:
        return sorted(f for f in (SRC / folder).glob("*") if f.suffix in (".md", ".html"))

    files = [(f, False) for f in found("posts")]
    if include_drafts:
        files += [(f, True) for f in found("drafts")]
    posts = [p for p in (load_post(f, d) for f, d in files) if p]
    slugs = [p.slug for p in posts]
    dupes = {s for s in slugs if slugs.count(s) > 1}
    if dupes:
        raise SystemExit(f"Duplicate post slugs: {', '.join(sorted(dupes))}")
    return sorted(posts, key=lambda p: p.date, reverse=True)


# --------------------------------------------------------------------------- CV

def fmt_date(value) -> str:
    if value is None or value == "":
        return ""
    if isinstance(value, dt.date):
        return f"{MONTHS[value.month - 1]} {value.year}"
    s = str(value).strip()
    if s.lower() == "present":
        return "Present"
    if re.fullmatch(r"\d{4}-\d{2}(-\d{2})?", s):
        y, mth = s.split("-")[:2]
        return f"{MONTHS[int(mth) - 1]} {y}"
    return s


def date_range(entry: dict) -> str:
    if entry.get("date"):
        return fmt_date(entry["date"])
    start, end = fmt_date(entry.get("start_date")), fmt_date(entry.get("end_date"))
    return f"{start} – {end}" if start and end else start or end


def section_title(key: str) -> str:
    return key.replace("_", " ").title() if key == key.lower() else key


def load_cv() -> dict:
    data = yaml.safe_load((SRC / "data" / "cv.yaml").read_text(encoding="utf-8"))["cv"]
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
                    "when": date_range(e),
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
                    "when": date_range(e),
                    "bullets": [md_inline(h) for h in e.get("highlights") or []],
                })
            elif "label" in e:
                items.append({"kind": "skill", "label": md_inline(e["label"]), "html": md_inline(e.get("details", ""))})
            elif "name" in e:
                items.append({
                    "kind": "entry",
                    "title": md_inline(e["name"]),
                    "where": md_inline(e.get("location", "")),
                    "when": date_range(e),
                    "html": md_inline(e.get("summary", "")),
                })
            elif "number" in e or "bullet" in e:
                items.append({"kind": "text", "html": md_inline(e.get("number") or e.get("bullet"))})
        sections.append({"title": section_title(key), "id": re.sub(r"[^a-z0-9]+", "-", key.lower()).strip("-"), "items": items})
    return {"name": data.get("name", ""), "headline": data.get("headline", ""), "sections": sections}


# --------------------------------------------------------------------------- feed

def atom_feed(config: dict, posts: list[Post]) -> str:
    base = config["url"].rstrip("/")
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
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>{xml_escape(config['title'])}</title>
  <link href="{base}/"/>
  <link rel="self" href="{base}/feed.xml"/>
  <id>{base}/</id>
  <updated>{ts(updated)}</updated>
  <author><name>{xml_escape(config['author'])}</name></author>{entries}
</feed>
"""


# --------------------------------------------------------------------------- build

def build(include_drafts: bool = False) -> None:
    config = yaml.safe_load((SRC / "config.yaml").read_text(encoding="utf-8"))
    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(SRC / "templates"),
        autoescape=jinja2.select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    # Short content hash for the stylesheet URL, so browsers fetch the new CSS
    # whenever it changes instead of reusing a cached copy.
    css_version = hashlib.sha256((SRC / "static" / "style.css").read_bytes()).hexdigest()[:10]
    env.globals.update(site=config, year=dt.date.today().year, css_version=css_version)

    posts = load_posts(include_drafts)
    cv = load_cv()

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

    def render(template: str, dest: str, **ctx) -> None:
        # Canonical URL for every real page (not the 404), so search engines index one address.
        if dest != "404.html":
            ctx.setdefault("canonical", config["url"].rstrip("/") + "/" + dest.removesuffix("index.html"))
        path = OUT / dest
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(env.get_template(template).render(**ctx), encoding="utf-8")

    about_html = md((SRC / "about.md").read_text(encoding="utf-8"))
    render("home.html", "index.html", page="home", about_html=about_html, posts=posts[:5], cv=cv)
    render("cv.html", "cv/index.html", page="cv", cv=cv, title="CV")
    render("blog.html", "blog/index.html", page="blog", posts=posts, title="Blog")
    for post in posts:
        if post.standalone:
            write_standalone(post)
        else:
            render("post.html", f"blog/{post.slug}/index.html", page="blog", post=post, title=post.title)
    categories: dict[str, list[Post]] = {}
    for post in posts:
        for tag in post.tags:
            categories.setdefault(tag, []).append(post)
    for tag, tagged in categories.items():
        render("blog.html", f"blog/category/{slugify(tag)}/index.html", page="blog",
               posts=tagged, category=tag, title=f"Category: {tag}")
    render("404.html", "404.html", page="404", title="Not found")
    (OUT / "feed.xml").write_text(atom_feed(config, posts), encoding="utf-8")
    base = config["url"].rstrip("/")
    urls = ["/", "/cv/", "/blog/"] + [p.url for p in posts] + [f"/blog/category/{slugify(t)}/" for t in categories]
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{base}{u}</loc></url>\n" for u in urls)
        + "</urlset>\n",
        encoding="utf-8",
    )
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Built {len(posts)} post(s) into {OUT.relative_to(ROOT)}/")


BACK_BAR = (
    '<nav style="font:14px/1.4 system-ui,-apple-system,sans-serif;padding:10px max(5vw,16px);'
    'border-bottom:1px solid rgba(128,128,128,.3);display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap">'
    '<a href="/" style="color:inherit;font-weight:600;text-decoration:none">{site}</a>'
    '<span><a href="/blog/" style="color:inherit">← All posts</a> · {date}{cats}</span></nav>'
)


def write_standalone(post: Post) -> None:
    """Publish a full-HTML post as-is, with a slim bar linking back to the site."""
    config = yaml.safe_load((SRC / "config.yaml").read_text(encoding="utf-8"))
    cats = "".join(f' · <a href="{u}" style="color:inherit">{t}</a>' for t, u in post.tag_links)
    bar = BACK_BAR.format(site=config["title"], date=post.date_human, cats=cats)
    html, n = re.subn(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + bar, post.body_html, count=1)
    if not n:
        raise SystemExit(f"{post.slug}: standalone post has no <body> tag")
    dest = OUT / "blog" / post.slug / "index.html"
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
