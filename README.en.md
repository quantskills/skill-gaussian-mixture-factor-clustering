# Gaussian Mixture Factor Clustering

[Simplified Chinese](README.md) | English

`skill-gaussian-mixture-factor-clustering` fits a diagonal-covariance Gaussian Mixture Model on a Train-only PCA factor embedding and emits posterior membership, uncertainty diagnostics, and real component representatives.

## Scope

- Use for probabilistic factor clustering and ambiguous-membership diagnostics.
- Embedding, components, posteriors, and representatives are Train-only.
- Membership probabilities are clustering uncertainty, not future-return probabilities.

## Pipeline and input contract

```mermaid
flowchart LR
 A[Train curves] --> B[Validate and orient]
 B --> C[Standardize + PCA + row normalize]
 C --> D[Diagonal GMM]
 D --> E[Posterior uncertainty]
 E --> F[80% quality + 20% centrality]
 F --> G[Real representatives and audit artifacts]
```

Long-form CSV/Parquet input requires `date`, `factor`, `ic`, and `layer_spread`; optional `layer_N` columns contribute to quality. Invalid dates, duplicate keys, non-finite values, and incomplete Train curves fail by default. A manifest freezes candidates and `--impute-missing` enables explicit Train-median imputation.

## Method

```text
p(k|x_i) = pi_k N(x_i | mu_k, Sigma_k) / sum_j pi_j N(x_i | mu_j, Sigma_j)
label_i = argmax_k p(k|x_i)
```

The embedding is feature-standardized, PCA-reduced, and row-normalized. Each component uses diagonal covariance; `reg_covar` prevents degeneracy. Fixed-seed multi-start EM fails on non-convergence, invalid posterior rows, or an empty hard-assignment component.

## Uncertainty and representatives

`cluster_assignments.csv` records maximum membership probability, top-two probability margin, and posterior entropy. Each nonempty component selects a real factor with 80% robust Train quality plus 20% embedding centrality; synthetic means are not passed downstream.

## Parameters and outputs

| Parameter | Meaning |
|---|---|
| `--n-clusters` | Frozen component count; repeatable |
| `--n-init` | EM restarts, default 5 |
| `--max-iter` | Per-restart iteration cap, default 300 |
| `--reg-covar` | Diagonal covariance regularization, default 1e-5 |
| `--manifest` | Optional frozen candidate list |
| `--random-state` | Initialization seed |

Artifacts include `ranked_factor_set.json`, `cluster_assignments.csv`, `membership_probabilities.npy`, `component_means.npy`, `component_covariances.npy`, `component_weights.npy`, `train_embedding.npy`, `method_metadata.json`, and `audit_receipt.json`.

## Uses and limitations

- Unlike K-Means, GMM exposes soft membership and component scale.
- Results depend on component count, initialization, regularization, and Gaussian assumptions.
- Diagonal covariance reduces parameters but cannot model within-component cross-dimension covariance.
- Approximate cost is `O(R I N K D)`.

See [algorithm details](references/algorithm.md).

## Research disclosure

- Data source: use public, user-provided, or otherwise authorized data and record provenance.
- Assumptions: state time semantics, candidate universe, factor direction, missingness, and label availability.
- Parameters: persist component count, restarts, regularization, seed, Train bounds, and preprocessing.
- Limitations: disclose sample dependence, Gaussian assumptions, initialization sensitivity, and untested regimes.
- Risk boundary: posteriors describe cluster membership only; artifacts are for research and education.

## Runnable implementation

```bash
python -m pip install -r requirements.txt
python scripts/run_gmm.py \
  --curves /path/to/train_curves.csv \
  --n-clusters 20 \
  --n-init 5 \
  --output-dir /path/to/output \
  --train-start 2020-01-01 \
  --train-end 2023-12-31
python -m pytest -q
```

## Entrypoints and status

- `SKILL.md`: canonical instructions and QuantSkills frontmatter.
- `references/algorithm.md`: embedding, EM, posterior uncertainty, and implementation map.
- `references/protocol.md`: temporal, input-audit, and output contract.
- Catalog `02.factor-selection`; validation `runnable`; license `GPL-3.0-only`.

For quantitative research and education only. Not investment advice, a return guarantee, or production approval.

