# When does the shortest correction miss the most likely logical class?

**At a 10% physical bit-flip rate on a 3 × 3 toric code, six of the 256 possible syndromes favour a logical class that contains no minimum-weight correction.** Choosing the most likely class reduces the overall logical failure rate from 22.6108% to 22.5927%, a difference of 0.0181 percentage points.

## What the decoder has to recover

Assume one round of independent X errors with perfect checks. The syndrome shows the endpoints of error chains. A correction with the same endpoints closes those chains. Successful recovery requires even winding parity in both directions around the torus. Many different corrections therefore have the same logical effect.

For p below one half, a shorter individual chain is more probable. To maximise the chance of logical success, add the probabilities of all chains in each class. A weight-w pattern on the 18 edges has probability p^w (1−p)^(18−w). Enumerating all 262,144 patterns gives an exact comparison, with 256 patterns in each of four classes per syndrome.

## One example you can check

Number the nine check sites 0 to 8 in row order. Take defects at 1, 2, 3, 5, 6 and 7. This is row 119 (zero-based) of the sorted syndrome table in exact.py. Classes are labelled by fixed seam parities. At p = 0.10 the conditional probabilities are:

| Class | Weight-3 patterns | Weight-4 patterns | Probability given this syndrome, all weights |
|---|---:|---:|---:|
| 0 | 0 | 12 | 35.30% |
| 1 | 1 | 0 | 31.55% |
| 2 | 1 | 0 | 31.55% |
| 3 | 0 | 0 | 1.59% |

Each weight-4 pattern is one ninth as probable as a given weight-3 pattern. Together the twelve weight-4 patterns already carry 12/9 times the probability of one weight-3 pattern. Including higher weights preserves the advantage. Either shortest correction selects class 1 or 2. Class 0 wins when all patterns are counted. This is the effect of degeneracy. The six syndromes are rare, so the overall gain is much smaller than the conditional gain.

## Why enumerate?

The [simulation](data/results.csv) uses 10,000 trials per point. For L = 3 at p = 0.10 it gives 22.43% failure with a pointwise 95% Wilson interval of 21.62–23.26%. That interval easily contains both [exact rates](data/exact.csv). The exact calculation resolves a small difference that separate noisy estimates could obscure.

![Finite-size comparison](figures/comparison.png)

Across six sizes the simulated curves cross near 10% physical noise. This finite-size observation does not establish a precise asymptotic threshold. The exact decoder comparison applies only to L = 3, independent bit flips and perfect checks. It gives no estimate of the advantage at larger distances or under faulty measurements.

## Reproducibility

See [README](README.md) for instructions. PyMatching performs minimum-weight matching. The reference code and this analysis were prepared with AI assistance. The independent test regroups the actual corrected chains using shifted cuts and verifies both rates at p = 0.10.
