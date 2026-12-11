# Mix Shift Audit

![Project mark](assets/mark.svg)

Operations analysts can use two tables of event counts to explain why an overall rate changed. The report calculates how much of the change came from rates moving within groups and how much came from the groups changing size. It shows exactly which groups support that comparison.

## Try a routing review

Copy the complete checkout to a local directory. From its root, use Python 3.11 or later. There are no runtime packages to install.

```sh
python scripts/run.py examples/support-routing.json
```

In this constructed support queue, standard tickets improve from 90% to 100% on-time resolution and complex tickets improve from 10% to 20%. The mix shifts toward complex tickets. The pooled rate falls from 82% to 28%. Holding the average period mix fixed shows a gain of **10 percentage points**. The mix contributes **−64 points**, which reconciles to the observed **−54 points**.

| Example | Question to inspect |
| --- | --- |
| `examples/clinic-followup.json` | With stable caseload shares, do the pooled and adjusted changes agree? |
| `examples/support-routing.json` | Does a shift toward complex work reverse the aggregate trend? |
| `examples/intake-change.json` | After a category disappears and another appears, how much of each period remains comparable? |

## Calculation

The program indexes rows by exact stratum label, computes full-period totals, then intersects labels. Within that intersection it renormalizes each period's trial shares. For a stratum with rates *a, b* and shares *u, v*, its within contribution is *(u + v)(b − a)/2* and its composition contribution is *(v − u)(a + b)/2*. Their sum is *vb − ua*. Summing over the intersection yields the common-support pooled change. Each standardization weight is the mean of the two normalized shares, so each period has equal influence even when their total trial counts differ.

The CLI returns reduced fractions as strings. `coverage` is the fraction of original trials present in the intersection, separately for each period. `reversal` compares the sign of the intersection's pooled change with its standardized change. Strata may move in different directions even when this flag is true. A strict Simpson reversal requires every stratum to move against the pooled trend. No overlap yields a null comparison. A zero difference has no direction. Row contributions and the SHA-256 of the input bytes support independent calculation.

## Scope and evidence

Each period accepts up to 128 distinct nonblank labels and up to one trillion trials per label. Supply positive denominators and disjoint, consistently defined strata. Counts can establish a descriptive change. They do not identify causal effects, account for correlated observations, or provide confidence intervals. Missing labels require a subject-matter decision about comparability. Never infer zero events from an absent row.

A synthetic design with 450 cases recovered the known common within-stratum change exactly in 450 cases. A pooled-direction baseline matched the known direction in 306. See [evaluation and reproduction](evaluations/results.md), [research and prior art](research/landscape.md), [agent compatibility](docs/compatibility.md), [security](SECURITY.md) and [contributing](CONTRIBUTING.md).

[Release checks](evaluations/release-checks.md) · [Independent review](evaluations/independent-review.md) · [Candidate selection](research/selection.md) · [Host compatibility](docs/compatibility.md)
