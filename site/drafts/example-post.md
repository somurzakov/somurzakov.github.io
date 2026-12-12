---
title: Example post (template)
date: 2026-12-11
summary: One sentence that appears on the blog index and in link previews.
tags: [authorization, opa]
draft: true   # draft: true keeps it off the live site. Delete this line to publish.
---

This file shows the post format. Copy it to `site/posts/YYYY-MM-DD-your-slug.md`,
change the front matter above, and write in Markdown.

## A section heading

Regular paragraphs, **bold**, *italic*, [links](https://example.com) and `inline code`.

```rego
package authz

default allow := false

allow if input.user.role == "admin"
```

| Column | Another |
|---|---|
| Tables | work too |

> Block quotes for callouts.
