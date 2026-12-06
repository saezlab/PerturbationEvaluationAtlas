# Feature selection & weighting

Feature selection determines which genes or transformed features contribute to evaluation. Feature weighting retains a feature set but changes the contribution of individual features.

Common selections include all measured genes, highly expressed genes, highly variable genes, differentially expressed genes, known target genes, and fixed model-output panels. Protocols may be unweighted or weight features by effect sizes, significance, pathway membership, reliability, or other prior information.

Target-gene handling is an independent feature-selection choice. A benchmark may treat the perturbation target like any other gene, remove only the current target, remove every gene in the perturbation panel, or force the target into an HVG/DEG panel. These choices produce different evaluation protocols even when the metric and nominal feature count match.

In a CRISPRi screen, predicting a large decrease in the targeted transcript can improve retrieval or top-DEG scores even when the downstream response is poorly predicted. For retrieval, Kernfeld proposed excluding both candidate targets in each pairwise rank comparison so that the two distances use the same genes [@kernfeld2025targetgene].

## Interpretation

Restricting evaluation to strongly responsive genes focuses the score on the most visible perturbation effects. Evaluating all genes asks whether a model reproduces the broader profile, but many weakly changing features can dilute the contribution of the affected subset. Neither choice is universally preferable; the feature universe must match the benchmark question.

## Practical considerations

- State whether features were selected from observed outcomes, predictions, training data, or external knowledge.
- Truth-derived DEG selection is part of the evaluation protocol and should not be described as model input.
- Report the exact $K$, ranking statistic, threshold, and reference population where applicable.
- Feature weighting can turn a familiar metric into a different construction and should be recorded explicitly.
- State whether target removal occurs before or after top-K selection and whether the next ranked gene replaces it.
- Distinguish the features actually scored from a model's input or output gene vocabulary. A target included for modeling is not necessarily forced into the final evaluation panel.
- Use “unspecified” when the evidence does not resolve target handling; do not silently assume ordinary treatment.

## Related evaluation components

Feature selection is often coupled to [differential-expression metrics](#/framework/differential-expression-metrics) and can substantially change [centroid](#/framework/centroid-metrics) or [joint distribution](#/framework/joint-distribution-metrics) comparisons.
