# Toric code with perfect measurements

[Findings and worked example](Findings.md)

Each qubit lies on an edge of an L × L periodic square lattice. It flips independently with probability p. A single flip changes the two adjacent plaquette checks. The set of checks that change is the syndrome.

[toric.py](toric.py) represents checks as vertices of the dual lattice. It numbers them row by row, starting at zero. A correction with the observed syndrome closes the error chains. The code counts crossings of the two periodic boundaries modulo two to check for logical failure.

## Two calculations

- [experiment.py](experiment.py) uses minimum-weight perfect matching (MWPM) for L = 3, 5, 7, 9, 11 and 13. Each point uses 10,000 trials. Error bars are 95% Wilson intervals.
- [exact.py](exact.py) enumerates all 262,144 bit-flip patterns for L = 3. For each syndrome, it groups patterns by their two boundary parities and sums their probabilities. It compares the most probable class with the class chosen by MWPM. Integer arithmetic preserves exact ties.

## Reproduce the results

Follow the [setup instructions](../README.md) and run both commands from the repository root.

```sh
.venv/bin/python 01-toric-code/experiment.py
.venv/bin/python 01-toric-code/exact.py
```

These commands replace the [simulation results](data/results.csv), [figure](figures/comparison.png) and [exact results](data/exact.csv). The CSV files give failure rates as probabilities and the gain in percentage points.

One check is the last row of the exact results. At p = 0.5 all patterns are equally likely. Each syndrome has four equally likely classes, so both decoders fail with probability 3/4.
