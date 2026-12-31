# When does calibration help?

On a simulated 3 × 3 torus with two noisy rounds, giving the matching decoder the correct local error rates reduced logical failure by 2.23 percentage points. With those rates, switching from matching to logical MAP reduced it by a further 0.14 points.

## One noise map

The first row of [instances.csv](data/instances.csv) compares two versions of minimum-weight perfect matching (MWPM) on the same 25,000 trials. One uses the true rates of 1% or 10% at each location. The other assumes 4% everywhere.

| Which version failed? | Trials |
| --- | ---: |
| Only the calibrated version | 638 |
| Only the uniform version | 1,002 |
| Both | 1,785 |

Both totals include the same 1,785 failures. The calibrated decoder made 1,002 − 638 = 364 fewer errors on this map. That is a reduction of 364 / 25,000 = 1.46 percentage points.

## What if the map is wrong?

The table gives mean logical failure rates across 40 maps. At α = 0 the decoder knows the true rates. At α = 1 it uses shuffled rates. At intermediate values, α gives the weight assigned to the shuffled rates. The uniform decoder always assumes 4%.

| Rates used by the decoder | MWPM | Logical MAP |
| --- | ---: | ---: |
| Uniform | 8.56% | 8.45% |
| Correct (α = 0) | 6.33% | 6.19% |
| α = 0.7 | 7.94% | 8.05% |
| α = 0.8 | 8.66% | 8.88% |
| Shuffled (α = 1) | 18.76% | 17.32% |

![Logical failure rates and changes from each decoder's uniform baseline as calibration errors increase](figures/comparison.png)

At α = 0.8, MAP failed more often than uniform MAP by 0.43 percentage points (95% interval 0.26 to 0.59). For MWPM the estimated increase was 0.10 points (−0.04 to 0.24). That interval includes zero, so the direction of the change is uncertain for MWPM.

MAP chooses the most probable class under the rates it is given. If those rates are wrong, another decoder can do better. At α = 0.8 MWPM had the lower failure rate. At α = 1 MAP had the lower rate again, but both did worse than their uniform versions.

The [results vary across maps and shuffles](figures/crossover.png). These sampled settings do not give a single calibration cutoff or predict performance on a physical device.

[Model and reproduction instructions](README.md) · [Summary data](data/summary.csv) · [Decoder comparison](figures/variation.png)
