#!/usr/bin/env python3
"""Generates sitemap.xml. Not shipped as a build step — run manually
(`python3 _gen_sitemap.py`) whenever a page is added, removed, or its
noindex status changes. Excludes pages marked noindex in their own
_gen_*.py page() call (thin/utility pages: ydelse, reference,
tak-for-din-henvendelse). When a new blog post is published via
_gen_blog.py, add its slug here too, as "blog/<slug>".

lastmod is derived automatically from each page's own git history
(the date of its last commit) — not hand-maintained, so it never
goes stale. Run this *after* committing a page's changes, not before,
so the date reflects the commit that's actually landing."""
import datetime, os, subprocess
from _generate import SITE_URL, ROOT

# Keep in sync with the noindex=True pages in _gen_misc1.py / _gen_misc2.py.
SLUGS = [
    "",  # homepage
    "akupunktoeren-baggrund-og-uddannelse",
    "akupunktur",
    "astma",
    "blog",
    "blog/hvad-koster-akupunktur",
    "book-akupunktur",
    "fjernhealing",
    "galleri",
    "healing",
    "hoefeber",
    "hormonforstyrrelser",
    "hoved-og-nakke",
    "idraets-skader",
    "iris-analyse",
    "kontakt",
    "kursus-i-skovhealing-og-meditation",
    "posturologi",
    "priser",
    "privatlivspolitik",
    "referencer",
    "ryg-og-bevaegeapparat",
    "smerter-og-spaendinger",
    "tinnitus",
]


def lastmod_for(slug):
    rel_path = f"{slug}/index.html" if slug else "index.html"
    abs_path = os.path.join(ROOT, rel_path)
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%ad", "--date=format:%Y-%m-%d", "--", rel_path],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout.strip()
    except subprocess.CalledProcessError:
        out = ""
    if out:
        return out
    # Untracked/new file: fall back to its mtime, else today.
    if os.path.exists(abs_path):
        return datetime.date.fromtimestamp(os.path.getmtime(abs_path)).isoformat()
    return datetime.date.today().isoformat()


urls = "\n".join(
    f"  <url><loc>{SITE_URL}/{slug}/</loc><lastmod>{lastmod_for(slug)}</lastmod></url>" if slug
    else f"  <url><loc>{SITE_URL}/</loc><lastmod>{lastmod_for(slug)}</lastmod></url>"
    for slug in SLUGS
)

xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urls}
</urlset>
'''

with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write(xml)
print(f"wrote sitemap.xml with {len(SLUGS)} URLs")
