# Reproduce the rate audit

Run from the checkout root.

```sh
python -m unittest discover -s tests -v
python benchmarks/run.py
```

The benchmark fully crosses two initial stratum rates drawn from {0, .2, .4, .6, .8}, first-stratum shares of 10%, 50% or 90% in each period, and a common absolute improvement of zero or .2. Each period has 100 trials. The known common increment is the oracle. A crude comparator takes the sign of the change across all trials.

On Windows with CPython 3.13.12, the benchmark checked 450 designs. The exact standardized change matched the increment in all 450, including the correct direction. The crude comparison recovered the direction in 306. The unit suite separately exercises incomplete overlap, invalid counts, paired-period symmetry, input limits and reproducibility. These constructed counts measure arithmetic behavior. They provide no estimate of performance on observed populations or the behavior of an unaided language model.
