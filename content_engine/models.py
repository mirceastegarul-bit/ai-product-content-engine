"""Domain models for the content engine."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Product:
    """A catalogue product to generate content for."""

    sku: str
    name: str
    brand: str
    category: str
    attributes: dict[str, str] = field(default_factory=dict)
    keywords: list[str] = field(default_factory=list)

    @property
    def primary_keyword(self) -> str:
        """The keyword the listing should rank for."""
        return self.keywords[0] if self.keywords else self.name.lower()


@dataclass(frozen=True)
class GeneratedContent:
    """Marketing copy produced for a product, split into named sections."""

    sku: str
    sections: dict[str, str]

    @property
    def body(self) -> str:
        """The full description as one plain-text block."""
        return "\n\n".join(f"{title}\n{text}" for title, text in self.sections.items())


@dataclass(frozen=True)
class SeoFields:
    """SEO metadata derived from a product and its content."""

    title: str
    meta_description: str
    slug: str
    keywords: list[str]


@dataclass(frozen=True)
class Check:
    """A single quality check applied during evaluation."""

    name: str
    ok: bool
    weight: int
    detail: str


@dataclass(frozen=True)
class EvalResult:
    """The scored result of evaluating one product's generated output."""

    sku: str
    checks: list[Check]

    @property
    def earned(self) -> int:
        """Weight of all passing checks."""
        return sum(c.weight for c in self.checks if c.ok)

    @property
    def total(self) -> int:
        """Total weight available."""
        return sum(c.weight for c in self.checks)

    @property
    def score(self) -> int:
        """Score from 0 to 100."""
        return round(100 * self.earned / self.total) if self.total else 0

    @property
    def failed(self) -> list[Check]:
        """Checks that did not pass."""
        return [c for c in self.checks if not c.ok]
