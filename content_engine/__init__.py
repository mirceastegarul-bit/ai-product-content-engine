"""AI product-content engine: generate, SEO-optimise, and *evaluate* listing copy.

The headline feature is the evaluator: every generated listing is scored against
a rubric before it is trusted, so quality is measured, not assumed.
"""

from .evaluator import evaluate
from .generator import generate
from .models import Check, EvalResult, GeneratedContent, Product, SeoFields
from .pipeline import load_catalog, process, render_report
from .seo import build_seo

__all__ = [
    "Product",
    "GeneratedContent",
    "SeoFields",
    "EvalResult",
    "Check",
    "generate",
    "build_seo",
    "evaluate",
    "process",
    "load_catalog",
    "render_report",
]
__version__ = "0.1.0"
