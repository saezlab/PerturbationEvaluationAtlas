# Evaluation practice diverges, and the choice of protocol changes which model wins

Studies that address the same prediction task rarely evaluate their models in the same way: for 86–92% of pairs of such studies, not one evaluation protocol is shared. In a controlled benchmark, these differences are not cosmetic. Depending on the task, 54–65% of pairs of literature protocols select different best-performing models from the same predictions.

## How much do evaluation protocols differ?

We described every evaluation reported in the Atlas as a protocol: one combination of six evaluation choices from the [Evaluation Framework](#/framework): [population summarization](#/framework/population-summarization) (representation), [embedding](#/framework/embedding), [perturbation-effect isolation](#/framework/effect-isolation), [feature selection](#/framework/feature-selection) (including target-gene handling for genetic perturbations), feature weighting, and [metric](#/framework/metrics). The census covers 309 studies (240 model papers, 63 benchmark papers, and 6 community challenges) that together report 1,189 distinct protocols.

Studies were grouped into prediction tasks by intervention modality and order (for example, single genetic perturbations) and by the data available from the target context: perturbation responses (few-shot) or only control cells (zero-shot). We report the six tasks with at least 30 studies.

For every pair of studies in a task, we asked whether they share a protocol. Because most studies report several protocols, two studies share a protocol if **at least one** protocol of each matches on every choice compared. The charts show the opposite: the share of pairs of studies that disagree.

```chart
census-disagreement
```

Taken one at a time (left), four choices are rarely contested: at most 21% of pairs disagree on the representation, embedding, effect isolation, or feature weighting. Feature selection (59–80%, including target-gene handling) and the metric (38–57%) are where studies part ways.

Combined (right), the disagreement accumulates. Once feature selection is added, 73–87% of pairs share no protocol; with all six choices, 86–92% do not. A row adds its choice to every row above it, so how much a row adds depends on the order of the choices, which here follows the taxonomy.

## Do these differences change which model wins?

To test whether the divergence matters, we scored the same model predictions under every protocol that the literature uses repeatedly. Starting from the Atlas, we took each protocol family reported by at least two independent studies and implementable in [scPertEval](https://github.com/Virtual-Cell-Research-Community/scPertEval): 124 families (out of 189 recurring families), of which 124, 124, and 104 are compared across the three benchmark tasks.

- **Genetic single, few-shot:** perturbation generalization on Replogle K562 essential genes, with perturbed genes held out in five folds. Sixteen models and four baselines.
- **Genetic single, zero-shot:** genetic context transfer across four cell lines (K562, RPE1, HepG2, Jurkat), each held out in turn. Eight models and three baselines.
- **Chemical single, zero-shot:** chemical context transfer across the three sci-Plex 3 cell lines (A549, K562, MCF7). Eleven models and three baselines.

The baselines are the training mean of each fold (Fold mean), a linear model, No change (the control profile), and, for unseen genetic perturbations, a CRISPR-informed mean that sets the targeted gene to zero. Under each protocol, scores were averaged within each fold and then across folds, and the model with the best average is the winner. Two protocols are compared on the evaluation units both of them define.

```chart
ranking-task-disagreement
```

The winner depends on the protocol across all three tasks (65%, 54%, and 59% of protocol pairs), with 7, 7, and 10 different models ranking first in perturbation generalization, genetic context transfer, and chemical context transfer. Even in genetic context transfer—where simple baselines win 91% of protocols—the linear baseline (77 of 124 protocols) and the training mean (34 of 124) split most protocols between them, while OCCAM wins 7 protocols (6 transposed-retrieval protocols and unsigned DEG recall), producing 54% winner disagreement. In chemical context transfer, SAMS-VAE wins 64 of 104 protocols, trVAE wins 16, PRnet wins 6 DEG-focused protocols, and Squidiff wins DEG recall.

```chart
ranking-winner-shares
```

### Which evaluation choices matter?

To attribute changes to individual choices, we compared protocol pairs that differ in one evaluation choice (or coupled representation–metric set) and agree on all others. A choice is shown for a task when it has at least 10 such matched pairs.

```chart
ranking-choice-sensitivity
```

Changing the representation (pseudobulk, single-cell, or differential-expression comparison) changes the winner in 78% of matched pairs in the chemical task and 32–36% in the genetic tasks. Feature selection changes the winner in 39% of matched pairs for perturbation generalization, 32% for genetic context transfer, and 31% for chemical context transfer, while switching between mean and median aggregation changes the winner in 45% of chemical protocols and 18–19% of genetic protocols.

```chart
ranking-switches
```

## Explore any pair of protocols

Pick a task and a first protocol, then change one evaluation choice or several. The chart shows how every model's rank moves between the two protocols.

```chart
protocol-explorer
```

## Data and reproducibility

This page is a frozen snapshot that matches the [preprint](https://doi.org/10.64898/2026.07.23.740433). The Atlas keeps growing, so counts elsewhere on this site can differ from the census here. The snapshot was exported by [scPertEval-reproducibility](https://github.com/Virtual-Cell-Research-Community/scPertEval-reproducibility), which records every input and rule.

```chart
analysis-provenance
```
