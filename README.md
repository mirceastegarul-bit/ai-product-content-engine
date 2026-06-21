# AI Product-Content Engine

Generate, SEO-optimise, and **evaluate** e-commerce product copy from a structured catalogue. Pure Python, runs offline out of the box, with an optional Claude path for real generation.

The point of this project is the **evaluator**. Generating product copy with an LLM is easy; knowing whether it's good enough to publish — right length, on-brand, keyword-aligned, free of hype — is the hard part. This engine scores every listing against a rubric *before* you trust it.

> **Synthetic data only.** The catalogue is a fictional specialty-coffee range. Nothing here is client work.

## What it does

```
catalogue.json
     │
     ▼
  generate  ──▶  SEO fields  ──▶  evaluate  ──▶  eval_report.md
 (Claude or      (title/meta/      (8 weighted     (per-product
  offline mock)   slug/keywords,    checks,         0–100 scorecard)
                  char limits)      sum to 100)
```

1. **Generate** — section-structured copy (Overview, Features, Why you'll love it, In the box). Deterministic offline mock by default; `--mode llm` calls Claude.
2. **SEO** — title (≤60 chars), meta description (≤155), URL slug, keywords — limits *enforced*, not hoped for.
3. **Evaluate** — eight weighted checks: required sections, title/meta length, primary keyword in title and body, attribute coverage, hype-word penalty, URL-safe slug.
4. **Report** — a markdown scorecard for the whole batch.

## Quickstart

No dependencies needed for the offline path:

```bash
python -m content_engine data/sample_catalog.json --out reports
# Processed 5 products · avg score 98/100 · report -> reports/eval_report.md
```

Real generation with Claude:

```bash
pip install -e '.[llm]'
export ANTHROPIC_API_KEY=sk-ant-...
python -m content_engine data/sample_catalog.json --mode llm
```

## Sample output

From [`reports/sample_eval_report.md`](reports/sample_eval_report.md):

| SKU | Product | Score | Failed checks |
| --- | --- | --- | --- |
| CFE-1001 | Maris Ceramic Pour-Over Dripper | 100/100 | — |
| CFE-1002 | Corvo Gooseneck Electric Kettle | 100/100 | — |
| CFE-1003 | Atlas Conical Burr Coffee Grinder | 100/100 | — |
| CFE-1004 | Vela Precision Pocket Scale | **90/100** | `keyword_in_title` |
| CFE-1005 | Nyx Double-Wall Coffee Mug Set | 100/100 | — |

CFE-1004 is docked because its target keyword ("coffee scale") never made it into the title — a real SEO gap the evaluator flags automatically. That is the whole idea: a number you can act on, not a vibe.

## Why the eval harness matters

LLM output drifts between prompts, models, and product types. You can't eyeball thousands of listings, and "looks fine" doesn't survive a catalogue migration. The evaluator turns quality into a score you can track release over release, gate a publish on, and diff when you change the prompt or the model.

## Tests

```bash
pip install pytest && pytest
```

The suite covers deterministic generation, SEO limit enforcement, hype-word detection, the weighted score, and the keyword-in-title failure path.

## Project layout

```
content_engine/
  generator.py   — content generation (offline mock or Claude)
  seo.py         — SEO fields with hard character limits
  evaluator.py   — the rubric and scoring
  pipeline.py    — load → generate → SEO → evaluate → report
  models.py      — typed domain models
data/            — synthetic sample catalogue
reports/         — generated scorecards
tests/           — test suite
```

## License

MIT — see [LICENSE](LICENSE).
