#!/usr/bin/env python3
"""Check SOURCES.md against the shipped files.

Usage: python tools/check_sources.py

Prints the number of URLs found in skills/, agents/, README.md and docs/ that are missing from
SOURCES.md (must be 0), plus the rows that still say "not reviewed", local paths and e-mail
addresses in SOURCES.md. Exit code 1 on any problem. Stdlib only; changes nothing.
"""
import os
import re
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL_RE = re.compile(r'https?://[^\s<>\)\]"\'`|,;]+', re.I)
DROP = {'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'ref', 'fbclid', 'si', 'feature', 't', 'gclid'}


def clean(url):
    url = url.rstrip('.,;:!?*_\\')
    if url.count('(') < url.count(')'):
        url = re.sub(r'[)\]}]+$', '', url)
    return url.rstrip('\u2026')


def norm(url):
    """One form per page: https, no www, no .git suffix, youtu.be folded into youtube.com/watch, no fragment, tracking parameters or trailing slash."""
    p = urllib.parse.urlsplit(clean(url))
    host = p.netloc.lower()
    host = host[4:] if host.startswith('www.') else host
    query = urllib.parse.parse_qsl(p.query, keep_blank_values=True)
    if host == 'youtu.be':
        return 'https://www.youtube.com/watch?v=' + p.path.strip('/')
    if host in ('youtube.com', 'm.youtube.com'):
        q = dict(query)
        if p.path == '/watch' and 'v' in q:
            return 'https://www.youtube.com/watch?v=' + q['v']
        if p.path == '/playlist' and 'list' in q:
            return 'https://www.youtube.com/playlist?list=' + q['list']
        host = 'www.youtube.com'
    query = [(k, v) for k, v in query if k.lower() not in DROP]
    path = re.sub(r'\.git$', '', p.path.rstrip('/')) if p.path != '/' else ''
    out = 'https://' + host + path
    return out + ('?' + urllib.parse.urlencode(query) if query else '')


def urls_in(text):
    return {norm(u) for u in URL_RE.findall(text)}


def read(path):
    with open(path, encoding='utf-8', errors='replace') as f:
        return f.read()


def shipped_files():
    for base in ('skills', 'agents', 'docs'):
        for dirpath, _, names in os.walk(os.path.join(ROOT, base)):
            for name in names:
                yield os.path.join(dirpath, name)
    yield os.path.join(ROOT, 'README.md')


def main():
    sources = read(os.path.join(ROOT, 'SOURCES.md'))
    listed = urls_in(sources)
    missing = {}
    for path in shipped_files():
        if not os.path.isfile(path):
            continue
        for url in urls_in(read(path)):
            if url not in listed:
                missing.setdefault(url, []).append(os.path.relpath(path, ROOT))
    print('URLs in SOURCES.md: %d' % len(listed))
    print('Shipped URLs missing from SOURCES.md: %d' % len(missing))
    for url, files in sorted(missing.items()):
        print('  %s  (%s)' % (url, ', '.join(sorted(set(files)))))
    bad = 0
    for label, rx in (('rows marked "not reviewed"', r'not reviewed'),
                      ('local paths or session ids', r'[A-Za-z]:\\|/Users/|\bses_[a-z0-9]{8,}'),
                      ('e-mail addresses', r'[\w.+-]+@[\w-]+\.[\w.]+')):
        hits = re.findall(rx, sources)
        print('%s: %d' % (label, len(hits)))
        bad += len(hits)
    return 1 if missing or bad else 0


if __name__ == '__main__':
    sys.exit(main())
