# Energy distance

For distributions with finite first moments, energy distance is

$$
D_E(P,Q)=2\,\mathbb{E}\|X-Y\|
-\mathbb{E}\|X-X'\|
-\mathbb{E}\|Y-Y'\|.
$$

## Interpretation

Energy distance compares between-population distances with within-population distances. It is zero when the distributions match under the standard Euclidean construction.

Sharma and Zelezniak reproduce the CellFlow scorer with squared Euclidean ground distances. With all within-sample pairs included, the score reduces to twice the squared distance between sample means. Two cell populations with identical centroids therefore receive a score of zero even if their spreads differ [@sharmaRightLookWrong2026].

## Practical considerations

- State the ground distance, estimator, cell balancing, and evaluated space.
- Empirical scores can depend on the number of cells per condition; equal-size subsampling is one way to improve comparability.
- A “local” or neighborhood-restricted energy construction is not the same metric as global energy distance.

## Related evaluation components

[Joint distribution metrics](#/framework/joint-distribution-metrics), [embedding](#/framework/embedding), and [population summarization](#/framework/population-summarization).
