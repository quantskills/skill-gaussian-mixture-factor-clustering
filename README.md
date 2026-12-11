# Gaussian Mixture Factor Clustering

简体中文 | [English](README.en.md)

`skill-gaussian-mixture-factor-clustering` 在训练期因子曲线的 PCA embedding 上拟合对角协方差 Gaussian Mixture Model，输出概率归属、不确定性诊断和每个组件的真实代表因子。

## 适用边界

- 适合需要概率聚类、希望识别边界模糊因子的去冗余任务。
- embedding、组件参数、后验概率和代表选择只允许使用 Train。
- 后验概率描述聚类归属，不是未来收益概率或因子有效性概率。

## 技术流程与输入契约

```mermaid
flowchart LR
 A[Train 因子曲线] --> B[校验与方向统一]
 B --> C[标准化 + PCA + 行归一化]
 C --> D[对角协方差 GMM]
 D --> E[后验概率与不确定性]
 E --> F[质量 80% + 中心性 20%]
 F --> G[真实代表因子与审计产物]
```

输入为 CSV/Parquet 长表，必需列是 `date`、`factor`、`ic`、`layer_spread`，可选 `layer_N` 用于质量评分。默认拒绝非法日期、重复键、非有限值和不完整 Train 曲线；manifest 可冻结候选池，`--impute-missing` 显式允许 Train 中位数填补。

## 方法原理

曲线经过横截面特征标准化、PCA 和行归一化后得到 `x_i`。对每个组件 `k`：

```text
p(k|x_i) = pi_k N(x_i | mu_k, Sigma_k) / sum_j pi_j N(x_i | mu_j, Sigma_j)
label_i = argmax_k p(k|x_i)
```

当前 `Sigma_k` 为对角协方差，`reg_covar` 用于避免方差退化。EM 使用固定种子和多次初始化；未收敛、无效概率或存在空硬分配组件时失败。

## 不确定性与代表因子

`cluster_assignments.csv` 为每个因子记录：

- `membership_probability`：最大后验概率；
- `membership_margin`：第一与第二概率之差；
- `membership_entropy`：后验熵。

每个非空组件按 `0.80 × Train 稳健质量 + 0.20 × embedding 中心性` 选择真实原始因子，不向下游传递合成均值。

## 参数与输出

| 参数 | 含义 |
|---|---|
| `--n-clusters` | 冻结组件数，可重复传入 |
| `--n-init` | EM 重启次数，默认 5 |
| `--max-iter` | 每次 EM 最大迭代，默认 300 |
| `--reg-covar` | 对角协方差正则项，默认 1e-5 |
| `--manifest` | 可选冻结候选清单 |
| `--random-state` | 初始化种子 |

| 产物 | 用途 |
|---|---|
| `ranked_factor_set.json` | QuantSkills 标准主结果 |
| `cluster_assignments.csv` | 组件、代表和不确定性 |
| `membership_probabilities.npy` | 完整 `N × K` 后验矩阵 |
| `component_means.npy` | 组件均值 |
| `component_covariances.npy` | 对角协方差 |
| `component_weights.npy` | 混合权重 |
| `train_embedding.npy` | Train PCA embedding |
| `method_metadata.json` | 下界、迭代、成员数和参数 |

## 适用场景与限制

- 相比 K-Means，GMM 能表达软归属及组件尺度差异。
- 对组件数、初始化、正则项和高斯假设敏感。
- 对角协方差降低参数量，但不能表达 embedding 维度间组件内相关性。
- 近似复杂度为 `O(R I N K D)`，分别对应重启、迭代、因子、组件和维度。

完整公式与失败策略见 [算法说明](references/algorithm.md)。

## 研究披露

- 数据来源：仅使用公开数据、用户提供的本地数据或用户有权使用的材料，并记录数据血缘。
- 假设：明确时间语义、候选池、因子方向、缺失值和标签可用性。
- 参数：保存组件数、重启次数、正则项、随机种子、时间边界和预处理。
- 限制：披露样本依赖、高斯假设、初始化敏感性和未覆盖市场环境。
- 风险边界：后验概率仅描述聚类归属；所有产物仅用于量化研究与教育。

## 可运行实现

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

## 入口与状态

- `SKILL.md`：权威 Skill 指令和 QuantSkills frontmatter。
- `references/algorithm.md`：embedding、EM、后验概率和实现映射。
- `references/protocol.md`：时间边界、输入审计和输出验收。
- Catalog：`02.factor-selection`
- Validation：`runnable`
- License：`GPL-3.0-only`

本项目仅用于量化研究与教育，不构成投资建议、收益保证或生产上线批准。

