# Independent implementation review

Reviewed on Windows with CPython 3.13.12 on 12 December 2026. A second agent performed this review independently of the implementation author. The reviewer participated in project selection. This is a local software review.

## User workflow

The reviewer exercised the two-period rate decomposition workflow from the command line. Each custom case used a fresh JSON request and validated the response against the published output schema. Compared two strata with changes of −0.10 and +0.20. The shared-mix change was +1/20, the pooled change −2/5 and the composition contribution −9/20. Adding 110 trials in a new category reduced after-period coverage to 1/2 while preserving the common-support result. Removing every shared label returned null for the common comparison.

## Reproduction and benchmark scope

Three examples ran. The 450-case constructed design returned 450 exact adjusted changes and 306 correct pooled directions. From the checkout root run `python -m unittest discover -s tests` and `python benchmarks/run.py` to reproduce the repository checks. The comparison uses constructed fixture oracles and a deterministic shortcut. It does not measure gains for a human or an AI model in the field.

## Interpretation and security

Strata can move in opposite directions while the pooled and adjusted changes also have opposite signs. The README defines reversal and distinguishes the strict all-strata condition. Do not use the full pooled change to check the common-support decomposition when coverage is partial.

The program collects only supplied labels and counts. A label can be sensitive, and the output includes it. Arithmetic cannot establish comparability of outcome definitions or causal effects. The reviewed analyzer uses Python's standard library and no network client, external command or dynamic evaluation. The review covered source inspection and selected local inputs. Platform discovery and independent measurements on real-world data remain separate verification tasks.
