# Gaussian Mixture algorithm notes

## Train-only embedding

The runtime orients curves by Train mean IC, concatenates IC, layer-spread, and optional layer returns, standardizes features across factors, fits Train-only PCA, and row-normalizes the resulting factor embedding. Valid and OOS never determine the embedding dimension, components, or representatives.

## Diagonal Gaussian mixture

For component `k`, the model assumes a diagonal Gaussian density with weight `pi_k`, mean `mu_k`, and diagonal covariance `Sigma_k`. EM alternates posterior membership and parameter updates:

```text
p(k|x_i) = pi_k N(x_i | mu_k, Sigma_k) / sum_j pi_j N(x_i | mu_j, Sigma_j)
label_i = argmax_k p(k|x_i)
```

`reg_covar` stabilizes covariance estimates. The run fails on non-convergence, invalid posterior rows, or an empty hard-assignment component. Multiple initializations and a fixed seed improve reproducibility.

## Membership uncertainty and representatives

For each factor, the output records maximum posterior membership, the margin between the largest two probabilities, and posterior entropy. These describe clustering ambiguity only; they are not probabilities of future return. Each nonempty component retains a real factor maximizing 80% robust Train quality plus 20% Euclidean centrality.

## Audit and complexity

The output preserves posterior probabilities, component means, diagonal covariances, weights, members, lower bound, iterations, embedding, assignments, and hashes. Approximate EM cost is `O(R I N K D)` for restarts `R`, iterations `I`, factors `N`, components `K`, and embedding dimension `D`.

## Implementation map

| File | Responsibility |
|---|---|
| `scripts/run_gmm.py` | CLI and EM parameter routing |
| `scripts/hierarchical_methods.py` | GMM fitting and uncertainty diagnostics |
| `scripts/curve_runtime.py` | Train embedding, representatives, outputs |
| `scripts/ranked_factor_output.py` | QuantSkills envelope |
