# Release checklist

## Included and checked
- [x] Synthetic fixture hashes, parser and stopping controls, and score replay.
- [x] Historical numbers in a separate, clearly labelled aggregate CSV.
- [x] No patient records, true cell expression rows, full real prompts, real raw IDs, weights, secrets or machine-specific paths.

## Remaining checks before broader reproducibility claims
- [x] Owner approved public publishing and MIT for original code. Upstream terms are documented separately.
- [ ] Confirm the original run's raw score receipt, exact score scale and decoder/parser versions, model/tokenizer revisions, source-dataset revision and conditions. Audit the held-out status before claiming independence.
- [ ] Decide whether any upstream real-data artifacts can be redistributed. Keep only links and aggregate figures until cleared. No clinical decisions or efficacy claims.

## Upstream reference links
- [Official CellGemma inference documentation](https://gemma.ai/models/cellgemma/inference/)
- [Tahoe wide pseudobulk expression deltas](https://huggingface.co/datasets/tahoebio/tahoe-de-rhaister#cell_eval-pseudobulk-expression-deltas-wide-format)
- [Tahoe original study](https://www.sciencedirect.com/science/article/pii/S0092867426010081)

v0.2: Verified the original score evidence locally and added a minimal historical metric replay. The CSV has absolute errors only, with new ordinal positions; no original cell IDs, gene names, expression levels or predictions. Source hashes identify the inputs used; the upstream files themselves are not included.
