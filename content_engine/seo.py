"""SEO field generation with hard character-limit enforcement."""

from __future__ import annotations

import re

from .models import GeneratedContent, Product, SeoFields

TITLE_MAX = 60
META_MAX = 155


def build_seo(product: Product, content: GeneratedContent) -> SeoFields:
    """Derive SEO metadata, enforcing storefront character limits."""
    title = _truncate(f"{product.brand} {product.name} | {product.category}", TITLE_MAX)
    meta = _truncate(content.sections.get("Overview", product.name), META_MAX)
    slug = _slugify(f"{product.brand} {product.name}")
    keywords = _dedupe([*product.keywords, product.brand.lower(), product.category.lower()])
    return SeoFields(title=title, meta_description=meta, slug=slug, keywords=keywords)


def _truncate(text: str, limit: int) -> str:
    """Trim to ``limit`` characters on a word boundary, no trailing punctuation."""
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    cut = text[:limit]
    if " " in cut:
        cut = cut[: cut.rfind(" ")]
    return cut.rstrip(" ,.|-—")


def _slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def _dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        key = item.lower()
        if key not in seen:
            seen.add(key)
            out.append(item)
    return out
