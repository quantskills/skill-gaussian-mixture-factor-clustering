# Protocol

## Temporal boundary

- Declare non-overlapping Train, Valid, and OOS or holdout ranges before computation.
- Estimate preprocessing, structure, parameters, representatives, and model state only from the ranges allowed by the declared workflow.
- Freeze the selection or model decision before sealed OOS or holdout access.

## Input audit

- Validate schema, primary keys, factor identifiers, date ordering, universe membership, finite values, and duplicate handling.
- Record the complete candidate manifest and SHA256 receipts before any filtering.
- Reject ambiguous time semantics rather than guessing whether a timestamp is an observation, availability, signal, or execution time.

## Method receipt

- Fit a diagonal-covariance Gaussian Mixture on the Train-only embedding; freeze covariance type, reg_covar, max_iter, n_init, and seed.
- Map each component to a real factor with 0.80 Train robust quality plus 0.20 centrality, and audit covariance singularity failures.
- Preserve posterior membership, maximum probability, top-two margin, entropy, and component membership counts.
- Persist every resolved parameter, seed, software version, warning, failure, and deterministic tie-break.

## Output audit

- Emit the registered `ranked-factor-set` profile in a `quantskills-envelope` version `1.0.0`.
- Preserve local diagnostic artifacts needed to reproduce candidate outcomes and verify counts.
- Every candidate must have an explicit selected, excluded, outlier, or failed outcome where applicable.
- Hash the resolved configuration, main assignments or predictions, and final output envelope.

## Runnable evidence

The current `validation_level: runnable` requires install instructions, minimum dependencies, a CLI help path, synthetic input, pytest coverage, output Profile validation, Registry `enforce` validation, and a passing CI workflow. Promotion to `verified` additionally requires attributable real-data evidence, independent no-lookahead review, research results, and documented limitations.

## Runnable contract

- Native local inputs are accepted through the documented CLI; the catalog interface is therefore `hybrid`.
- The primary structured output is `ranked_factor_set.json` using QuantSkills Envelope/Profile version 1.0.0.
- Method-specific CSV, JSON and NPY artifacts are audit evidence and do not replace the ranked-factor-set output.
- Run the synthetic fixture and pytest suite before release.
