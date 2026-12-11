# Scripts

Install dependencies with `python -m pip install -r requirements.txt`. Run `run_gmm.py` from the repository root:

```bash
python scripts/run_gmm.py \
  --curves /path/to/train_curves.csv \
  --n-clusters 20 \
  --n-init 5 \
  --output-dir /path/to/output \
  --train-start 2020-01-01 \
  --train-end 2023-12-31
```

The command writes a registered ranked factor set together with cluster assignments, method metadata and audit receipts. `component_means.npy`, `component_covariances.npy`, `component_weights.npy`, `membership_probabilities.npy`, and `train_embedding.npy` preserve method-specific arrays. Membership probability, margin, and entropy are included in `cluster_assignments.csv`. Outputs belong outside the repository or under an ignored output directory.
