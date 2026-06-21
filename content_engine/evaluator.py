"""Quality evaluation: score generated output against a rubric.

This is the point of the project. Generating copy is easy; knowing whether it
is good enough to publish is the hard part. Each check carries a weight and the
weights sum to 100, so the result reads directly as a 0-100 score.
"""

from __future__ import annotations

from .models import Check, EvalResult, GeneratedContent, Product, SeoFields
from .seo import META_MAX, TITLE_MAX

REQUIRED_SECTIONS = ["Overview", "Features", "Why you'll love it", "In the box"]
HYPE_WORDS = ["best", "amazing", "revolutionary", "world-class", "cutting-edge", "ultimate"]
META_MIN = 110
TITLE_MIN = 20


def evaluate(product: Product, content: GeneratedContent, seo: SeoFields) -> EvalResult:
    """Run every rubric check and return a scored result (weights sum to 100)."""
    body = content.body.lower()
    checks = [
        _required_sections(content),
        _title_length(seo),
        _meta_length(seo),
        _keyword_in_title(product, seo),
        _keyword_in_body(product, body),
        _attributes_covered(product, body),
        _no_hype(body),
        _slug_safe(seo),
    ]
    return EvalResult(sku=product.sku, checks=checks)


def _required_sections(content: GeneratedContent) -> Check:
    missing = [s for s in REQUIRED_SECTIONS if not content.sections.get(s)]
    return Check(
        "required_sections",
        not missing,
        20,
        "all sections present" if not missing else f"missing: {', '.join(missing)}",
    )


def _title_length(seo: SeoFields) -> Check:
    ok = TITLE_MIN <= len(seo.title) <= TITLE_MAX
    return Check("title_length", ok, 15, f"{len(seo.title)} chars (target {TITLE_MIN}-{TITLE_MAX})")


def _meta_length(seo: SeoFields) -> Check:
    ok = META_MIN <= len(seo.meta_description) <= META_MAX
    return Check("meta_length", ok, 15, f"{len(seo.meta_description)} chars (target {META_MIN}-{META_MAX})")


def _keyword_in_title(product: Product, seo: SeoFields) -> Check:
    kw = product.primary_keyword.lower()
    ok = kw in seo.title.lower()
    return Check("keyword_in_title", ok, 10, f"'{kw}' {'found' if ok else 'missing'} in title")


def _keyword_in_body(product: Product, body: str) -> Check:
    kw = product.primary_keyword.lower()
    ok = kw in body
    return Check("keyword_in_body", ok, 10, f"'{kw}' {'found' if ok else 'missing'} in description")


def _attributes_covered(product: Product, body: str) -> Check:
    values = [str(v).lower() for v in product.attributes.values() if v]
    hits = sum(1 for v in values if v in body)
    ok = not values or hits >= max(1, len(values) // 2)
    return Check("attributes_covered", ok, 15, f"{hits}/{len(values)} attribute values referenced")


def _no_hype(body: str) -> Check:
    found = [w for w in HYPE_WORDS if w in body]
    return Check("no_hype_words", not found, 10, "clean" if not found else f"hype: {', '.join(found)}")


def _slug_safe(seo: SeoFields) -> Check:
    ok = bool(seo.slug) and seo.slug.replace("-", "").isalnum() and seo.slug == seo.slug.lower()
    return Check("slug_url_safe", ok, 5, seo.slug)
