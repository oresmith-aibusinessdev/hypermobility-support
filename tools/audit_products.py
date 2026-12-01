#!/usr/bin/env python3
"""Audit which pages discuss a product category but have no affiliate product.

Read-only. Reads page copy in site-copy/drafts/*.json and the PRODUCTS dict in
site-build-tooling/build_multipage.py. Writes .tmp/product_gaps.md and prints a summary.

It does NOT pick products or touch Amazon (Amazon blocks automated access).
Product choice and verification stay manual: see workflows/match_products.md.
"""
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAFTS = os.path.join(ROOT, "site-copy", "drafts")
BUILD = os.path.join(ROOT, "site-build-tooling", "build_multipage.py")
OUT = os.path.join(ROOT, ".tmp", "product_gaps.md")

# keyword -> product category. Matched against section headings and body text.
CATEGORIES = {
    "compression garments": r"compression (garment|stocking|tights|sock|binder)|abdominal binder",
    "braces / splints / supports": r"\b(brace|bracing|splint|orthos[ie]s|support sleeve|kinesiology tape)\b",
    "footwear / insoles": r"\b(insole|orthotic|footwear|stability shoe|running shoe)\b",
    "pillows / seating": r"\b(pillow|cervical pillow|lumbar support|ergonomic (chair|seat))\b",
    "resistance bands / strength gear": r"resistance band|\bexercise ball\b",
    "heat / cold / TENS": r"\b(heating pad|heat therapy|TENS|ice pack)\b",
    "sleep aids": r"\b(weighted blanket|mattress|sleep mask)\b",
    "supplements / diet": r"\b(supplement|magnesium|vitamin|electrolyte|omega-3|probiotic)\b",
}


def load_pages():
    pages = []
    for f in sorted(glob.glob(os.path.join(DRAFTS, "*_final.json"))):
        data = json.load(open(f))
        for p in data if isinstance(data, list) else [data]:
            if isinstance(p, dict) and p.get("slug"):
                pages.append(p)
    return pages


def products_by_slug():
    src = open(BUILD).read()
    block = src.split("PRODUCTS = {", 1)[1].split("\n}\n", 1)[0]
    found = {}
    current = None
    for line in block.splitlines():
        m = re.match(r'^    "([a-z0-9-]+)": \[', line)
        if m:
            current = m.group(1)
            found[current] = []
        n = re.search(r'"name": "([^"]+)"', line)
        if n and current:
            found[current].append(n.group(1))
    return found


def page_text(p):
    parts = [p.get("title", ""), p.get("intro", "")]
    for s in p.get("sections", []):
        body = s.get("body", [])
        parts += [s.get("heading", "")] + (body if isinstance(body, list) else [str(body)])
    return "\n".join(x for x in parts if isinstance(x, str))


def main():
    pages = load_pages()
    have = products_by_slug()
    rows = []
    for p in pages:
        text = page_text(p)
        hits = [c for c, rx in CATEGORIES.items() if re.search(rx, text, re.I)]
        rows.append((p["slug"], p.get("title", ""), hits, have.get(p["slug"], [])))

    gaps = [r for r in rows if r[2] and not r[3]]
    covered = [r for r in rows if r[3]]
    quiet = [r for r in rows if not r[2] and not r[3]]

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        fh.write("# Product gap report\n\n")
        fh.write(f"{len(pages)} pages scanned. {len(covered)} have products, "
                 f"{len(gaps)} discuss a product category but have none, "
                 f"{len(quiet)} mention none.\n\n")
        fh.write("## Gaps (discuss a category, no product yet)\n\n")
        for slug, title, hits, _ in gaps:
            fh.write(f"- `{slug}`: {title}\n  - categories: {', '.join(hits)}\n")
        fh.write("\n## Covered\n\n")
        for slug, title, hits, names in covered:
            fh.write(f"- `{slug}`: {'; '.join(names)}\n")
    print(open(OUT).read().split("## Covered")[0])
    print(f"Full report: {OUT}")


if __name__ == "__main__":
    main()
