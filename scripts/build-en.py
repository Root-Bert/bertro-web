#!/usr/bin/env python3
"""Writes en/index.html, the English page, from index.html (the German one).

In index.html every `data-en="…"` is its element's English text and every `data-en-<attr>="…"`
the English value of `<attr>`. The structured data (JSON-LD) gets its few English words here.

It also keeps sitemap.xml's <lastmod> right: next to each one is a fingerprint of the page as
served, and when a page no longer matches its fingerprint its <lastmod> becomes today.

    python3 scripts/build-en.py           write en/index.html, update sitemap.xml
    python3 scripts/build-en.py --check   fail if either is not what index.html makes
"""
import datetime
import hashlib
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'index.html'
TARGET = ROOT / 'en' / 'index.html'
SITEMAP = ROOT / 'sitemap.xml'
DE_URL = 'https://bertro.dev/'
EN_URL = 'https://bertro.dev/en/'

# The structured data's German, in English.
JSON_LD = {
    '"url": "https://bertro.dev/",\n        "inLanguage": "de",':
        '"url": "https://bertro.dev/en/",\n        "inLanguage": "en",',
    '"description": "Full-Stack-Entwickler in Berlin. Gestaltet und baut Software, die den Menschen als Benutzer in den Mittelpunkt stellt.",':
        '"description": "Full-stack developer in Berlin. Designs and builds software that puts the people who use it at the centre.",',
    '"jobTitle": "Full-Stack-Entwickler",': '"jobTitle": "Full-stack developer",',
}

# An opening tag and its attributes (a value-less attribute keeps having none).
TAG = re.compile(r'<([a-zA-Z][\w-]*)((?:\s+[^\s=>/][^\s=>]*(?:="[^"]*")?)*)\s*(/?)>', re.S)
ATTR = re.compile(r'\s+([^\s=>/][^\s=>]*)(?:="([^"]*)")?', re.S)


def english_tag(match):
    """The opening tag with its English attribute values; `data-en` text is handled before."""
    name, attrs, closing = match.group(1), match.group(2), match.group(3)
    pairs = [(m.group(1), m.group(2)) for m in ATTR.finditer(attrs)]
    if not any(key.startswith('data-en') for key, _ in pairs):
        return match.group(0)
    english = {key[len('data-en-'):]: value for key, value in pairs if key.startswith('data-en-')}
    out = [(key, english.pop(key, value)) for key, value in pairs if not key.startswith('data-en')]
    out += english.items()  # an English attribute the German element does not have
    rendered = ''.join(f' {key}' if value is None else f' {key}="{value}"' for key, value in out)
    return f'<{name}{rendered}{" /" if closing else ""}>'


def build(source: str) -> str:
    page = source
    # Text first: each element with `data-en` gets it as its whole content (they hold only text).
    text = re.compile(
        r'(<(?P<tag>[a-zA-Z][\w-]*)\b[^>]*?\sdata-en="(?P<en>[^"]*)"[^>]*>)(?P<de>.*?)(</(?P=tag)\s*>)',
        re.S,
    )

    def swap(match):
        if '<' in match.group('de'):
            raise SystemExit(f'data-en on an element with elements inside: {match.group(1)[:80]}')
        return match.group(1) + match.group('en') + match.group(5)

    page = text.sub(swap, page)
    page = TAG.sub(english_tag, page)
    for german, english in JSON_LD.items():
        if page.count(german) != 1:
            raise SystemExit(f'not exactly once in index.html: {german[:60]}')
        page = page.replace(german, english)
    page = page.replace(
        '<!-- The German page. en/index.html is made from it by scripts/build-en.py: every `data-en` is the\n'
        '     element\'s English text, every `data-en-<attribute>` the attribute\'s English value. -->',
        '<!-- Made by scripts/build-en.py from index.html: change that one, then run the script. -->',
    )
    if 'data-en' in page:
        raise SystemExit('a data-en is left over')
    return page


def fingerprint(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:16]


def sitemap(source: str, pages: dict, today: str) -> str:
    """sitemap.xml with each page's fingerprint, and today as <lastmod> where it changed."""
    for url, data in pages.items():
        entry = re.compile(
            r'(<loc>' + re.escape(url) + r'</loc>\s*<lastmod>)([\d-]+)(</lastmod>)( <!-- sha256 (\w+) -->)?'
        )
        found = entry.findall(source)
        if len(found) != 1:
            raise SystemExit(f'not exactly one <loc> with <lastmod> in sitemap.xml: {url}')
        stored = found[0][4]
        new = fingerprint(data)

        def update(match):
            # No fingerprint yet: record it, keep the date.
            date = today if stored and stored != new else match.group(2)
            return f'{match.group(1)}{date}{match.group(3)} <!-- sha256 {new} -->'

        source = entry.sub(update, source)
    return source


def main():
    page = build(SOURCE.read_text())
    pages = {DE_URL: SOURCE.read_bytes(), EN_URL: page.encode()}
    current = SITEMAP.read_text()
    if '--check' in sys.argv:
        if not TARGET.exists() or TARGET.read_text() != page:
            sys.exit('en/index.html is out of date: run python3 scripts/build-en.py')
        # A changed page changes the sitemap only through its fingerprint; the date never matters here.
        if sitemap(current, pages, today='') != current:
            sys.exit('sitemap.xml is out of date: run python3 scripts/build-en.py')
        print('en/index.html and sitemap.xml are up to date')
        return
    TARGET.parent.mkdir(exist_ok=True)
    TARGET.write_text(page)
    print(f'wrote {TARGET.relative_to(ROOT)}')
    updated = sitemap(current, pages, today=datetime.date.today().isoformat())
    if updated != current:
        SITEMAP.write_text(updated)
        print(f'wrote {SITEMAP.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
