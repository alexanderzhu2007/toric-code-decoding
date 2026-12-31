# Toric code with noisy measurements

[Findings and worked example](Findings.md)

## Noise model

The 3 × 3 lattice starts with no errors. In each of two rounds, data qubits can flip and check readings can be wrong. A perfect final measurement follows immediately, with no further data errors.

Each noise map assigns a 10% error rate to six of the 18 qubits and three of the nine checks. The rest have a 1% rate. Faults are independent and the rates stay fixed across rounds.

[simulate.py](simulate.py) generates 40 maps and 25,000 histories per map. Both decoders use the same histories at every setting. The uniform estimate is 4%, the average rate for both qubits and checks.

To model a calibration error, the code shuffles qubit and check rates separately. At each location the decoder assumes

```text
assumed rate = (1 − α) × true rate + α × shuffled rate
```

Only the decoder's assumptions change. There are four shuffles per map and 11 values of α from 0 to 1. A shuffle can leave some rates unchanged.

## Decoders

[decoders.py](decoders.py) uses the lattice and boundary parities from [Project 1](../01-toric-code/README.md). Both decoders predict the two boundary parities of the accumulated data errors. A wrong prediction in either direction counts as a failure.

**Minimum-weight perfect matching (MWPM)** pairs changes in successive check readings. Each possible data or measurement fault with assumed probability p has weight `log((1 − p) / p)`.

**Logical maximum a posteriori (MAP)** sums the probabilities of compatible histories for each of the four logical classes. It chooses the class with the largest sum under the assumed rates.

For one round, let P(s, c) be the probability of syndrome s and boundary label c, and Q(m) the probability of measurement error pattern m. Given the first reading r and perfect final syndrome f, the score for final label k is proportional to

```text
sum over s and c of Q(r XOR s) × P(s, c) × P(f XOR s, k XOR c).
```

The last noisy reading differs from the perfect reading only by measurement errors. Once the perfect reading is known, that factor is the same for all four classes and cancels in the comparison. The calculation is specific to two rounds on this small lattice.

## Reproduce the results

Follow the [setup instructions](../README.md) and run from the repository root.

```sh
.venv/bin/python 02-hardware-aware/simulate.py
.venv/bin/python 02-hardware-aware/plot.py
```

The first command replaces [instances.csv](data/instances.csv) using seed 314159. The second rebuilds [summary.csv](data/summary.csv) and the figures. To use the saved simulation, run only the second command.

In the CSV files, `mw` means MWPM and `ml` means logical MAP. Failure rates are percentages. A `delta` is the change from the same decoder's uniform estimate. The `gap` is MAP minus MWPM. Both differences are in percentage points.

[plot.py](plot.py) averages the four shuffles within each map before calculating a 95% Student t interval across the 40 independent map means. Each interval applies to one setting.
