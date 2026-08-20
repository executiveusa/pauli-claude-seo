# Pauli SEO Engine — Any-Agent Interface

This repository is no longer treated as a Claude-only plugin. Claude remains a supported adapter, while the canonical SEO capability is the portable runtime, scripts, schemas, evidence contract, and audit methodology in this repository.

## Prime contract

Every agent-facing audit must resolve to:

```text
INPUT -> PROCESS -> OUTPUT -> GATE -> RECEIPT
```

- **INPUT**: public http/https URL plus an audit profile.
- **PROCESS**: read-only crawl/render/parse/performance/local/schema/content/GEO checks using bundled deterministic scripts and optional credentialed enrichments.
- **OUTPUT**: one canonical JSON document conforming to `schemas/agent-audit.schema.json`.
- **GATE**: only `PASS` or `BLOCK`. A run may separately carry `PARTIAL` as a completeness/status label, but `PARTIAL` is never a gate outcome. Missing credentials or unavailable enrichment must never be converted into guessed metrics.
- **RECEIPT**: exact repo commit, commands, timestamps, tool failures, credential classes used, and artifact paths.

## Agent entry points

### Portable Python CLI

```bash
python scripts/pauli_seo.py doctor
python scripts/pauli_seo.py audit https://example.com --out audit.json
python scripts/pauli_seo.py plan https://example.com
```

`audit` runs the deterministic baseline that is safe for any agent harness. `plan` prints the complete recommended specialist surface so an orchestrator such as Hermes, Codex, Claude, Cursor, Gemini CLI, or Grok can delegate deeper specialist work.

### Existing Claude adapter

The existing `/seo ...` commands remain supported. They are an interface over the same repository knowledge and scripts, not the source of truth for the audit model.

## Canonical rule

SEO produces evidence. It does **not** decide the business prescription.

```text
Pauli SEO evidence
  -> LLM Wiki / client knowledge package
  -> Business Operating Map
  -> 8-dimension diagnosis
  -> Revenue Leak Map
  -> owner correction
  -> one proof sprint
```

A technically imperfect page can still be commercially effective. A technically perfect page can still be attached to a weak offer. Downstream business logic must decide whether an SEO finding is the binding constraint.

## Universal baseline

Every normal local/service-business audit should attempt:

1. runtime doctor
2. homepage fetch/render
3. HTML/on-page extraction
4. sitemap discovery
5. mobile PageSpeed/CrUX where available
6. desktop PageSpeed/CrUX where available
7. drift baseline
8. evidence normalization

Deep specialist passes remain available through the existing skill surface:

- technical
- content / E-E-A-T
- schema
- GEO / AI-search
- local / maps
- SXO
- images
- backlinks
- Google Search Console / GA4 / CrUX enrichment
- ecommerce / hreflang / programmatic SEO when applicable

## Evidence states

Every material result must use one of:

- `VERIFIED`
- `CLIENT_STATED`
- `INFERRED`
- `UNKNOWN`

Measured fields that are not available must be `null`, not estimates.

## Subagent delegation

An orchestrator may split a full audit into independent packets such as:

- technical + crawl
- performance + CWV
- local/entity
- content/E-E-A-T
- schema
- GEO/AI-search
- SXO/conversion
- backlinks/competitors

Each packet returns findings in the same JSON finding contract. A separate verifier should reconcile conflicts, reject unsupported claims, and preserve `UNKNOWN` when evidence is insufficient. The verifier's ICM gate decision is only `PASS` or `BLOCK`.

## Safety

- Read-only by default.
- No publishing, GBP edits, Search Console mutations, ad spend, backlink purchases, DNS changes, schema deployment, or website edits during audit mode.
- Credentials are referenced by profile/class; agents should not expose raw secret values in receipts or reports.
- Optional enrichments failing must not fail the entire baseline audit.

## Business Growth OS handoff

The intended machine flow is:

```text
client URL
-> pauli-seo audit.json
-> client LLM Wiki
-> operating map
-> diagnosis
-> first-call flipbook
-> owner correction
-> proof sprint
-> drift comparison
```

This file is the portability contract. Claude-specific behavior belongs in the Claude adapter; reusable SEO truth belongs in the engine, schemas, scripts, and evidence artifacts.
