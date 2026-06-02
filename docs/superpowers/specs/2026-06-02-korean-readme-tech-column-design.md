# Korean README Tech Column Design

## Summary

Rewrite the GitHub landing-page `README.md` as a Korean technical column for
both technical and non-technical readers. Preserve the existing English
language in operational, design, and portfolio documents. Update those English
documents only where the verified Fly volume expansion and the boundary
between local incremental updates and manual production promotion need to be
recorded.

## Goals

- Explain what Paper Recommender does before discussing implementation details.
- Explain each important technology in plain Korean when it first appears.
- Preserve enough technical detail for a portfolio reviewer to evaluate the
  engineering decisions and measured trade-offs.
- Document the full storage experiment path: PCA dimension reduction,
  full-dimension int8 quantization, mmap serving, IVF search, and evaluated but
  undeployed alternatives.
- State limitations honestly: no autoencoder training pipeline and no
  production delta-segment promotion automation.
- Record the verified Fly volume extension from 4GB to 5GB.

## README Structure

The Korean README should use a technical-column narrative with short sections:

1. Why the project exists.
2. What the user sees and how a recommendation request flows through the
   system.
3. Why metadata is embedded instead of PDF full text.
4. How OAI-PMH datestamps support local incremental updates.
5. Why the embedding model runs locally on a GPU while the serving API runs on
   a small CPU Machine.
6. Storage experiments:
   - Define PCA in plain language.
   - Report that PCA reduced storage but lost too much recall.
   - Explain why an autoencoder was considered but not implemented.
   - Explain why full-dimension int8 quantization became the selected path.
7. Serving-speed experiments:
   - Define mmap and explain the cold-start motivation.
   - Define IVF and explain candidate narrowing.
   - Record the category-prefilter lookup improvement.
   - State why FAISS and USearch remain evaluation candidates rather than
     deployed dependencies.
8. Fly.io deployment shape, including one small CPU Machine and one 5GB
   volume.
9. Measured production behavior and portfolio screenshots.
10. Commands for local daily update, local verification, and deployment smoke
    testing.
11. Honest limitations and future improvements:
    - local ingestion and embedding are incremental;
    - production promotion still replaces reviewed artifacts manually;
    - a production-scale next step is base index plus delta segments,
      tombstones, and periodic compaction;
    - the autoencoder path was omitted because training and maintenance cost
      were not justified for this portfolio-scale service.

Use parenthetical plain-language explanations and compact callouts where they
improve readability. Do not turn the README into a glossary-first document:
introduce terminology in context.

## English Documentation Updates

Keep existing English documents in English. Make narrowly scoped updates:

- `docs/deployment/fly-low-cost.md`
  - change reviewed volume-budget examples from 4GB to 5GB;
  - record the in-place Fly volume expansion and the inability to shrink;
  - keep local daily update and manual production promotion separate;
  - record segment-based incremental promotion as a future improvement.
- `docs/operations/current-state.md`
  - record the current 5GB volume and the explicit expansion;
  - update remaining current-limit text that still assumes 4GB;
  - record the deliberate portfolio-scale trade-off and future segment path.
- `docs/portfolio/case-study.md`
  - update current storage and cost guardrails to 5GB;
  - add a short limitation and future-improvement explanation.
- Existing design and plan documents
  - update only current operational statements whose 4GB assumption is now
    stale;
  - preserve historical measurements that were genuinely taken under the 4GB
    limit.

## Evidence Sources

Use checked-in measurements rather than inventing new claims:

- `docs/evaluations/compression-runs.md`
- `docs/operations/current-state.md`
- `docs/portfolio/case-study.md`
- `docs/deployment/fly-low-cost.md`

Historical values should stay labeled as historical. Current-state text should
reflect the verified 5GB volume.

## Testing

Update documentation tests to require:

- a Korean README technical-column introduction;
- plain-language explanations for PCA, int8 quantization, mmap, IVF, and
  OAI-PMH datestamps;
- the measured PCA and int8 trade-off narrative;
- explicit autoencoder and incremental production-promotion limitations;
- current 5GB Fly volume statements and `--max-volume-gb 5` examples;
- a future `base + delta segments + tombstones + compaction` direction.

Run the documentation tests, the full test suite, Ruff, and `git diff --check`.

## Non-Goals

- Do not implement a desktop promotion app.
- Do not implement segment-based serving or production promotion.
- Do not change application code or Fly resources.
- Do not rewrite historical evidence to imply that earlier measurements were
  collected under a 5GB budget.
