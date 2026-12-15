#!/usr/bin/env python3
"""Check that a translated post keeps every link and number of the original.

Usage: ~/repos/venv/bin/python tools/check_translation.py site/posts/<original>.md site/posts/<original>.ru.md

Number formats are normalized first (862,800 / 862 800 -> 862800, 8,3 -> 8.3), so local
formatting is fine. A number glued to a word (for example "$32 000-й") can show up as a
false difference; check those by eye.
"""
import re
import sys
from collections import Counter

URL = r"https?://[^\s)\"'<>]+"


def body(text: str) -> str:
    return re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S)


def urls(text: str) -> Counter:
    return Counter(re.findall(URL, text))


def numbers(text: str) -> Counter:
    text = re.sub(URL, " ", text)
    text = re.sub(r"(?<=\d)[   ](?=\d{3}\b)", "", text)
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)
    text = re.sub(r"(?<=\d),(?=\d)", ".", text)
    return Counter(re.findall(r"\d+(?:\.\d+)?", text))


def main() -> int:
    original, translation = (body(open(p, encoding="utf-8").read()) for p in sys.argv[1:3])
    ok = True
    for name, fn in (("links", urls), ("numbers", numbers)):
        missing, extra = dict(fn(original) - fn(translation)), dict(fn(translation) - fn(original))
        print(f"{name}: missing {missing or '-'}; extra {extra or '-'}")
        ok &= not missing and not extra
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
