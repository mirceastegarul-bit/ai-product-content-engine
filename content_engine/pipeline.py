"""End-to-end pipeline: load catalogue, generate, derive SEO, evaluate, report."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .evaluator import evaluate
from .generator import generate
from .models import EvalResult, GeneratedContent, Product, SeoFields
from .seo import build_seo

Row = tuple[Product, GeneratedContent, SeoFields, EvalResult]


def load_catalog(path: Path) -> list[Product]:
    """Load products from a JSON catalogue file."""
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return [
        Product(
            sku=item["sku"],
            name=item["name"],
            brand=item["brand"],
            category=item["category"],
            attributes=item.get("attributes", {}),
            keywords=item.get("keywords", []),
        )
        for item in raw
    ]


def process(product: Product, mode: str = "mock") -> tuple[GeneratedContent, SeoFields, EvalResult]:
    """Run one product through generation, SEO, and evaluation."""
    content = generate(product, mode=mode)
    seo = build_seo(product, content)
    result = evaluate(product, content, seo)
    return content, seo, result


def render_report(rows: list[Row]) -> str:
    """Render a markdown evaluation report for a batch."""
    scores = [r.score for *_, r in rows]
    avg = round(sum(scores) / len(scores)) if scores else 0
    passing = sum(s >= 90 for s in scores)
    lines = [
        "# Content Evaluation Report",
        "",
        f"**Products:** {len(rows)}  |  **Average score:** {avg}/100  |  "
        f"**Passing (>= 90):** {passing}/{len(rows)}",
        "",
        "| SKU | Product | Score | Failed checks |",
        "| --- | --- | --- | --- |",
    ]
    for product, _content, _seo, result in rows:
        failed = ", ".join(c.name for c in result.failed) or "—"
        lines.append(
            f"| {product.sku} | {product.brand} {product.name} | {result.score}/100 | {failed} |"
        )
    lines += ["", "## Detail", ""]
    for product, _content, seo, result in rows:
        lines.append(f"### {product.sku} — {product.brand} {product.name} ({result.score}/100)")
        lines.append(f"- **Title** ({len(seo.title)} chars): {seo.title}")
        lines.append(f"- **Meta** ({len(seo.meta_description)} chars): {seo.meta_description}")
        lines.append(f"- **Slug**: `{seo.slug}`")
        for check in result.checks:
            mark = "✅" if check.ok else "❌"
            lines.append(f"  - {mark} `{check.name}` ({check.weight}) — {check.detail}")
        lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    """CLI: generate + evaluate a whole catalogue, write content and a report."""
    parser = argparse.ArgumentParser(description="Generate and evaluate product content.")
    parser.add_argument("catalog", type=Path, help="Path to the catalogue JSON file")
    parser.add_argument("--out", type=Path, default=Path("reports"), help="Output directory")
    parser.add_argument("--mode", choices=["mock", "llm"], default="mock", help="Generation mode")
    args = parser.parse_args(argv)

    products = load_catalog(args.catalog)
    args.out.mkdir(parents=True, exist_ok=True)

    rows: list[Row] = []
    content_out: dict[str, dict] = {}
    for product in products:
        content, seo, result = process(product, mode=args.mode)
        rows.append((product, content, seo, result))
        content_out[product.sku] = {
            "sections": content.sections,
            "seo": {
                "title": seo.title,
                "meta_description": seo.meta_description,
                "slug": seo.slug,
                "keywords": seo.keywords,
            },
            "score": result.score,
        }

    (args.out / "content.json").write_text(json.dumps(content_out, indent=2), encoding="utf-8")
    (args.out / "eval_report.md").write_text(render_report(rows), encoding="utf-8")
    avg = round(sum(r.score for *_, r in rows) / len(rows)) if rows else 0
    print(f"Processed {len(rows)} products · avg score {avg}/100 · report -> {args.out / 'eval_report.md'}")


if __name__ == "__main__":
    main()
