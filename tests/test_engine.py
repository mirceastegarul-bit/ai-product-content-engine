"""Tests for the content engine."""

from content_engine import build_seo, evaluate, generate, process
from content_engine.models import GeneratedContent, Product
from content_engine.seo import META_MAX, TITLE_MAX

SAMPLE = Product(
    sku="T-1",
    name="Ceramic Pour-Over Dripper",
    brand="Maris",
    category="Pour-Over Dripper",
    attributes={"Material": "ceramic", "Size": "1-4 cups"},
    keywords=["pour-over dripper", "ceramic dripper"],
)


def test_mock_generation_is_deterministic():
    assert generate(SAMPLE) == generate(SAMPLE)
    assert set(generate(SAMPLE).sections) == {
        "Overview",
        "Features",
        "Why you'll love it",
        "In the box",
    }


def test_seo_respects_char_limits():
    big = Product(sku="T-2", name="X" * 80, brand="Y" * 40, category="Z" * 40, keywords=["k"])
    seo = build_seo(big, generate(big))
    assert len(seo.title) <= TITLE_MAX
    assert len(seo.meta_description) <= META_MAX
    assert seo.slug == seo.slug.lower()


def test_evaluator_flags_hype_words():
    product = Product(sku="T-3", name="Grinder", brand="Acme", category="Grinder", keywords=["grinder"])
    hyped = GeneratedContent(
        sku="T-3",
        sections={
            "Overview": "The best amazing revolutionary grinder.",
            "Features": "- weight: 2 kg",
            "Why you'll love it": "a solid grinder",
            "In the box": "1x grinder",
        },
    )
    result = evaluate(product, hyped, build_seo(product, hyped))
    assert not next(c for c in result.checks if c.name == "no_hype_words").ok


def test_weights_sum_to_100_and_clean_output_scores_high():
    _content, _seo, result = process(SAMPLE)
    assert result.total == 100
    assert result.score >= 90


def test_evaluator_catches_keyword_missing_from_title():
    # primary keyword ("coffee scale") is not in the title -> keyword_in_title fails
    product = Product(
        sku="T-4",
        name="Precision Pocket Scale",
        brand="Vela",
        category="Kitchen Scale",
        attributes={"Resolution": "0.1 g"},
        keywords=["coffee scale"],
    )
    content, seo, result = process(product)
    assert not next(c for c in result.checks if c.name == "keyword_in_title").ok
    assert result.score < 100
