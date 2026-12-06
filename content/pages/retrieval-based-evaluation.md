# Retrieval-based evaluation

Retrieval-based evaluation converts predicted responses into rankings over a candidate set of perturbations and asks whether relevant interventions appear near the top. Following the taxonomy in [@schaferTowardsPrincipledEvaluation2026], retrieval protocols divide into **prioritization** tasks and **mode-collapse** checks.

## Retrieval rank

For a target perturbation $a$, treat its observed response $\mathcal{X}^{(a,\mathrm{obs})}$ as the query and rank all predicted perturbation responses by their distance or similarity to that query. The score is determined by the rank of $a$'s own prediction. This asks directly whether the model would prioritize perturbation $a$ to achieve its observed state, though a single-hit target can underestimate performance when several perturbations induce nearly indistinguishable phenotypes.

## Hit retrieval

Hit retrieval relaxes the single-hit assumption by allowing multiple perturbations to count as relevant hits when they induce a desired biological outcome (such as activating or repressing a target pathway). Observed responses define the binary hit set; model predictions produce a ranking score for every candidate perturbation, which is evaluated by AUROC, AUPRC, or recall at a fixed experimental budget or empirical FDR.

## Phenocopy retrieval

Phenocopy retrieval evaluates whether predicted responses preserve similarity relationships among perturbations—for instance, identifying druggable perturbations that mimic an undruggable anchor target $a$. Observed data define the top-$K$ true phenocopies of $a$, and predictions are scored (e.g. via Recall@$K$) on how well predicted similarities recover those phenocopies.

## Perturbation discrimination score (PDS)

The perturbation discrimination score (PDS; equivalently, **transposed retrieval rank**) flips the query direction: fix the **predicted** response $\mathcal{X}^{(a,\mathrm{pred})}$ as the query and rank all **observed** perturbation responses by similarity to it. PDS (and Systema's **centroid accuracy**, computed with Euclidean centroid distances) reports the complementary normalized rank $1 - (\mathrm{rank} - 1)/(N_{\mathcal{A}} - 1)$ ($1$, best), whereas transposed retrieval rank reports $(\mathrm{rank} - 1)/(N_{\mathcal{A}} - 1)$ directly ($0$, best). This formulation specifically exposes **mode collapse**, where a model predicts nearly identical profiles across perturbations and therefore fails to match each prediction back to its own observed perturbation.

KiPERT masks the query target gene in two discrimination experiments but changes the rank convention. Its unseen-single evaluation uses squared Euclidean or cosine distance and gives ties half credit with denominator $N-1$. Its cell-line transfer evaluation uses L1 distance and zero-based ordinal rank with denominator $N$, where $N$ is the number of candidates [@liangKiPERTPredictsResponses2026].

Dong et al. rank candidate perturbations by L1 distance between the absolute gene-wise shifts from control. Their evaluator masks a target only when its gene name exactly matches the query label. In the RPE1 benchmark, labels such as `GENE+ctrl` therefore retain the perturbed gene [@dongCausallyStructuredDifferential2026].

## Classifier discrimination score (CDS)

CDS averages a classifier’s per-cell probabilities within each perturbation and ranks candidate labels by their mean probabilities. With cells held out within already observed perturbations in Tahoe-100M and the Virtual Cell Challenge, Marrakchi et al. found that grouping cells improved identification on both datasets. Population accuracy approached 100% on Tahoe-100M and remained lower on the Virtual Cell Challenge. This provides a check on how reliably the measured populations themselves can be distinguished [@marrakchiScoreDistributionsNot2026].

## Practical considerations

- Define the query direction, candidate set, hit truth, representation, distance/similarity measure, target-gene handling, and ranking summary.
- Multiplying every predicted delta by the same positive constant can change L1- and L2-based PDS while preserving every predicted direction. Cosine-based PDS is invariant to this rescaling [@liuEffectsDistanceMetrics2025].
- Prior-knowledge hit definitions may reward models that already encode the same biological prior.

## Related evaluation components

[Cross-perturbation evaluation](#/framework/cross-perturbation), [effect-size evaluation](#/framework/effect-size-evaluation), and [aggregation and stratification](#/framework/aggregation-reporting).
