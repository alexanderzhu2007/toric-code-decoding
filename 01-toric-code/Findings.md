# When does a shortest correction miss the most likely class?

On a 3 × 3 torus with perfect checks and a bit-flip probability of 0.10, minimum-weight matching fails in 22.6108% of trials. Choosing the most probable logical class gives 22.5927%. Both rates come from [exact enumeration](data/exact.csv).

## One syndrome

Number the nine checks from 0 to 8 in row order. Suppose checks 1, 2, 3, 5, 6 and 7 change. This is row 119, counting from zero, in the table returned by `enumerate_classes()` in [exact.py](exact.py).

The four classes correspond to the four possible pairs of boundary parities. The last column includes patterns of every weight.

| Class | Patterns with 3 flips | Patterns with 4 flips | Probability given the syndrome |
| --- | ---: | ---: | ---: |
| 0 | 0 | 12 | 35.30% |
| 1 | 1 | 0 | 31.55% |
| 2 | 1 | 0 | 31.55% |
| 3 | 0 | 0 | 1.59% |

Each four-flip pattern is 0.10 / 0.90 = 1/9 as likely as a three-flip pattern. Class 0 has twelve of them. Together they outweigh the single shortest pattern in either class 1 or class 2. Class 0 remains the most likely after including the longer patterns.

## Why is the overall difference so small?

Only six of the 256 syndromes have this property at p = 0.10. Together they occur with probability 0.4823%. For the example above, the chance of success improves by about 3.75 percentage points. Averaged over all trials, the gain is just 0.0181 percentage points.

The [simulation](data/results.csv) gave 2,243 failures in 10,000 trials at this setting. Its 95% Wilson interval of 21.62% to 23.26% includes both exact rates.

![MWPM failure rates for six lattice sizes against physical bit-flip probability](figures/comparison.png)

The curves cross near 10% physical noise. These finite sizes give only a rough indication of the threshold. The exact comparison covers L = 3 only.

[Model and reproduction instructions](README.md)
