"""Content generation: a deterministic offline mock, or a real Claude call.

The mock lets the whole pipeline run and be tested without an API key. The
``llm`` mode shows the real integration and produces higher-quality prose.
"""

from __future__ import annotations

import os
import textwrap

from .models import GeneratedContent, Product

SECTION_ORDER = ["Overview", "Features", "Why you'll love it", "In the box"]


def generate(
    product: Product,
    mode: str = "mock",
    model: str = "claude-sonnet-4-6",
) -> GeneratedContent:
    """Generate marketing copy for a product.

    Args:
        product: the product to describe.
        mode: ``"mock"`` for deterministic offline output (default), or ``"llm"``
            to call the Anthropic API (requires ``ANTHROPIC_API_KEY``).
        model: the Claude model id used in ``"llm"`` mode.

    Returns:
        The generated, sectioned content.
    """
    if mode == "llm":
        return _generate_llm(product, model)
    return _generate_mock(product)


def _generate_mock(product: Product) -> GeneratedContent:
    """Build readable, deterministic copy from the product's attributes."""
    features = "\n".join(f"- {key}: {value}" for key, value in product.attributes.items())
    article = "an" if product.category[:1].lower() in "aeiou" else "a"
    overview = (
        f"The {product.brand} {product.name} is {article} {product.category.lower()} "
        f"designed for people who care about the details of every cup — "
        f"dependable, well-built, and easy to live with."
    )
    why = (
        f"A dependable pick for anyone who cares about {product.primary_keyword}, "
        f"it delivers consistent results without the fuss."
    )
    in_box = f"1x {product.brand} {product.name}, quick-start guide, 12-month warranty."
    return GeneratedContent(
        sku=product.sku,
        sections={
            "Overview": overview,
            "Features": features,
            "Why you'll love it": why,
            "In the box": in_box,
        },
    )


def _generate_llm(product: Product, model: str) -> GeneratedContent:
    """Call Claude to write the copy."""
    try:
        from anthropic import Anthropic
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise RuntimeError(
            "llm mode needs the 'anthropic' package: pip install 'ai-product-content-engine[llm]'"
        ) from exc

    client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    message = client.messages.create(
        model=model,
        max_tokens=700,
        messages=[{"role": "user", "content": _build_prompt(product)}],
    )
    return GeneratedContent(sku=product.sku, sections=_parse_sections(message.content[0].text))


def _build_prompt(product: Product) -> str:
    attrs = "\n".join(f"- {key}: {value}" for key, value in product.attributes.items())
    return textwrap.dedent(
        f"""\
        Write e-commerce product copy. Use these exact section headers, each on
        its own line, followed by the text:
        Overview, Features, Why you'll love it, In the box.

        Rules: be factual and on-brand, avoid hype words (best, amazing,
        revolutionary). Mention the primary keyword "{product.primary_keyword}"
        naturally in the body.

        Product: {product.brand} {product.name} ({product.category})
        Attributes:
        {attrs}
        """
    )


def _parse_sections(text: str) -> dict[str, str]:
    """Split a Claude response into the expected sections."""
    sections: dict[str, str] = {}
    current: str | None = None
    buffer: list[str] = []
    for line in text.splitlines():
        header = line.strip().rstrip(":")
        if header in SECTION_ORDER:
            if current:
                sections[current] = "\n".join(buffer).strip()
            current, buffer = header, []
        elif current:
            buffer.append(line)
    if current:
        sections[current] = "\n".join(buffer).strip()
    return sections
