# README Narrative Restructure Design

## Goal

Reorganize the Korean README into a readable problem-solving narrative without
removing the existing technical evidence or reproducibility commands.

The README should explain the project in this order:

1. why the service was needed;
2. what recommendation system was designed;
3. how metadata is collected and updated;
4. why the embedding model was selected;
5. which bottlenecks appeared at 3M-paper scale;
6. which storage and search experiments addressed those bottlenecks;
7. what was deployed and measured;
8. how the repository is organized;
9. which limits remain;
10. how to reproduce the implementation.

## Header And Attribution

Use the title:

```text
# Paper Recommender: arXiv 메타데이터 기반 논문 추천 시스템
```

Immediately below the title, add a short Korean notice that this project is not
affiliated with or endorsed by arXiv. Link the word `arXiv` to
`https://arxiv.org/`.

Remove the duplicate bottom attribution section after moving the notice.

## Narrative Structure

### Project Overview

Start from the actual motivation:

- reading a new research topic requires finding related papers;
- papers not yet registered in journals often need to be discovered through
  arXiv;
- keyword search alone makes related-paper discovery difficult;
- the service accepts one arXiv URL and recommends similar papers.

At the end of the overview, introduce cost reduction as a secondary project
constraint. Keep this brief. Storage and search optimization details belong in
later sections.

After the service summary, distinguish the user's design role from Codex's
implementation role:

- the user defined the problem and proposed metadata embedding, vector-based
  recommendation, dimensionality-reduction experiments, and quantization as a
  low-cost direction;
- the user used the development agent
  `[Codex](https://openai.com/index/introducing-the-codex-app/)` to implement
  and verify the backend API, frontend UI, metadata ingestion and storage
  pipeline, vector-search path, and Fly.io deployment configuration.

Do not mention an estimated daily-user count in the overview.

### Recommendation System Design

Explain the user request flow:

```text
arXiv URL -> arxiv_id -> stored query vector -> similar papers -> top 10
```

Explain vectors and embeddings for non-specialists. State explicitly that a
language model turns paper metadata into embeddings. Explain why the service
embeds `title + abstract + categories` instead of PDF full text.

### Metadata Collection And Updates

Explain OAI-PMH, `oai_datestamp`, new/modified/deleted record handling, one
latest vector per active paper, and re-embedding only when the embedded metadata
changes.

### Embedding Model Selection

Explain why `BAAI/bge-small-en-v1.5` was selected, add a parenthesized
`[Hugging Face](https://huggingface.co/BAAI/bge-small-en-v1.5)` link beside the
model name, and distinguish the local GPU build path from CPU-only Fly serving.

### Problems At 3M-Paper Scale

Introduce storage size and serving latency as scale-driven bottlenecks. This is
the transition into the experiment sections, not the initial project
motivation.

### Storage And Search Optimization

Preserve the measured evidence:

- PCA size/recall results;
- full-dimension int8 quantization results;
- why Autoencoder compression was deferred;
- mmap cold-load comparison;
- IVF design and recall;
- dense lookup filter optimization;
- why FAISS and USearch remain local evaluation candidates.

### Deployment Structure And Verified Results

Keep the Fly.io diagram, low-cost resource list, latency table, and portfolio
screenshots.

Describe corpus coverage as a dated snapshot:

```text
2026-05-29 OAI datestamp 기준 3,058,361편
```

Do not present the corpus size or OAI datestamp as an automatically maintained
current value. This avoids requiring a README edit after each manual
production promotion.

### Repository Structure

Add a concise tree containing only the important directories and representative
files:

```text
src/paper_recommender/
scripts/
docs/
tests/
Dockerfile
docker-compose.yml
fly.toml
```

Add short Korean comments for the purpose of each group and selected
representative files.

### Limits And Next Steps

Keep the existing portfolio-scale boundaries:

- production promotion remains manual reviewed artifact replacement;
- a production-scale follow-up could use base index plus delta segments,
  tombstones, and periodic compaction;
- Autoencoder compression remains a research task;
- the persistent volume still costs money while retained.

### Execution And Reproduction

Move command-heavy instructions to the final section so they do not interrupt
the narrative. Preserve:

- local daily update command;
- Docker Compose command;
- container verification command;
- artifact preflight command;
- artifact conversion and IVF evaluation script names;
- environment variable examples;
- production smoke command;
- pytest and Ruff commands;
- detailed runbook links.

## Scope

This is a README-only narrative restructure plus documentation contract test
updates. Do not change application code, deployment resources, Fly
configuration, or existing English operational documents.

## Verification

- Add or update documentation tests for the title, top attribution link,
  narrative ordering, dated deployment snapshot, repository tree, and preserved
  reproducibility commands.
- Run `pytest tests/test_documentation.py tests/test_deployment_packaging.py -v`.
- Run the full `pytest -v` suite.
- Run `ruff check .`.
- Run `git diff --check`.
