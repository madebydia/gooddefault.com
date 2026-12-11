#!/usr/bin/env python3
"""Check affiliate links in source content.

Rules:
- Every Amazon product link (amazon.com/dp/... or /gp/product/...) must carry
  the affiliate tag ``tag=gooddefault-20``. Amazon image CDN URLs
  (m.media-amazon.com) are exempt.
- No amzn.to shortlinks anywhere in content or layouts — they hide the tag.
  Direct URLs are the convention.

Exits 1 listing every violation, 0 when clean.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
TAG = "gooddefault-20"

# Source dirs scanned (content + layouts; data CSVs also carry affiliate URLs).
SCAN_DIRS = ("content", "layouts", "data")
# Text extensions scanned; anything else (images, binary) skipped.
TEXT_EXTS = {".md", ".html", ".csv", ".json", ".txt", ".toml", ".yml", ".yaml", ".js", ".css", ".svg"}
# The hook template that matches amazon URL prefixes is not a link; exempt it.
EXEMPT_FILES = ("layouts/_default/_markup/render-link.html",)

AMAZON_URL = re.compile(r"https?://[^\s)\"'<>\]]+", re.I)
PRODUCT_LINK = re.compile(r"https?://(?:www\.)?amazon\.com/(?:dp/|gp/product/)", re.I)
SHORTLINK = re.compile(r"https?://(?:www\.)?amzn\.to/", re.I)
IMAGE_CDN = re.compile(r"https?://(?:[a-z0-9-]+\.)?m\.media-amazon\.com/", re.I)
HAS_TAG = re.compile(r"[?&]tag=" + re.escape(TAG) + r"(?:[&\s)\"'<>\],;]|$)")


def iter_files() -> list[Path]:
    files: list[Path] = []
    for d in SCAN_DIRS:
        base = REPO_ROOT / d
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if not path.is_file() or path.suffix.lower() not in TEXT_EXTS:
                continue
            if str(path.relative_to(REPO_ROOT)) in EXEMPT_FILES:
                continue
            files.append(path)
    return sorted(files)


def collect_errors() -> list[str]:
    errors: list[str] = []
    shortlink_count = 0
    product_count = 0

    for path in iter_files():
        rel = path.relative_to(REPO_ROOT)
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for url in AMAZON_URL.findall(line):
                if IMAGE_CDN.match(url):
                    continue
                if SHORTLINK.match(url):
                    shortlink_count += 1
                    errors.append(f"{rel}:{lineno}: amzn.to shortlink (tags get hidden): {url}")
                elif PRODUCT_LINK.match(url):
                    product_count += 1
                    if not HAS_TAG.search(url):
                        errors.append(
                            f"{rel}:{lineno}: Amazon product link missing tag={TAG}: {url}"
                        )

    if errors:
        print(f"Affiliate link check failed ({len(errors)} violations):\n")
        for error in errors:
            print(f"- {error}")
        return 1

    print(
        f"Affiliate link check passed: {product_count} Amazon product links all carry "
        f"tag={TAG}; {shortlink_count} amzn.to shortlinks."
    )
    return 0


def main() -> int:
    errors = collect_errors()
    if errors:
        print(f"Affiliate link check failed ({len(errors)} violations):\n")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"Affiliate link check passed: no violations.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
