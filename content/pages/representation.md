# Representation

Observed and predicted outputs are not always directly comparable. A model may predict single-cell profiles, a mean response, cell-state proportions, population abundance, or differential-expression labels. Evaluation therefore begins by transforming both sides into a shared representation.

Representation choice determines which information is retained, which metrics are applicable, and how a resulting score should be interpreted. In the framework, it is assembled from five related components:

- [Normalization](#/framework/normalization) chooses the expression scale.
- [Feature selection and weighting](#/framework/feature-selection) determines which genes or features contribute.
- [Embedding & enrichment](#/framework/embedding) maps responses into learned latent coordinates or biological-program scores.
- [Population summarization](#/framework/population-summarization) retains cells or summarizes a population.
- [Perturbation-effect isolation](#/framework/effect-isolation) expresses responses relative to a reference.

A protocol may apply several of these operations in sequence, and observed and predicted responses may require different input transformations before reaching compatible outputs.

PerturbAlign represents a response by its 200 most highly expressed genes in order. On sci-Plex3, the authors use Kendall’s τ-a and Pearson correlation to score the ordering and precision at 50 to measure recovery of the leading genes [@dengPerturbAlignAdaptiveMultiReference2026].

## Practical considerations

The same metric can answer different questions in different representations. L2 distance between gene-expression pseudobulks compares average expression, whereas L2 distance between embedded centroids compares transformed coordinates. A mathematically identical metric name is therefore not a complete description of an evaluation protocol.
