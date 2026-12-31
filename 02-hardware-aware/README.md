# Project 2 | Hardware-aware toric decoding

Run these commands from this folder in the existing Project 1 environment.
For a fresh copy, first create a virtual environment from this folder with
`python3 -m venv ../.venv` and run
`../.venv/bin/python -m pip install -r ../requirements.txt`.

```sh
../.venv/bin/python -m unittest discover -s tests -v
../.venv/bin/python simulate.py
../.venv/bin/python plot.py
```

The simulation overwrites data/instances.csv. Plotting reads it and replaces data/summary.csv
and the three PNGs. Keep simulate.py settings consistent when regenerating plots.
The files toric.py and exact.py in the sibling folder `01-toric-code` provide Project 1's geometry and seam labels.

## Design

Synthetic L=3 torus, initially clean, two noisy rounds followed by perfect
readout without new faults. Independent X increments and readout flips.
Randomly place six hot data edges out of 18 and three hot checks out of nine.
Hot locations have 10% fault probability and the others 1%, fixed in time.
Uniform uses the 4% mean for both. For each of 40 maps, sample 25,000 histories
once. Reuse these for both algorithms, all 11 alpha values and four independent
pairs of data and readout permutations. The assumed map is (1-alpha) times
truth plus alpha times the shuffled rates. Shuffling can leave some rates unchanged.
Seed 314159 and the map and permutation indices reproduce each instance.

## Decoders

MWPM uses log odds on spatial and temporal edges. Logical MAP selects the most
probable of four seam labels after marginalising compatible histories under
the assumed model. Only calibrated MAP is Bayes optimal for the actual model.
Both fail when either predicted seam bit differs from the true cumulative label.

For one round, accumulate P(s,c) by adding each edge as a Bernoulli XOR shift
of the joint syndrome and seam-label distribution. Only eight syndrome bits are
independent. With r the first reading, f the perfect final syndrome and Q the
readout error distribution, the score of label k is

```
sum over s,c of Q(r XOR s) P(s,c) P(f XOR s,c XOR k).
```

The second noisy reading contributes the same factor for every label given f.
The Walsh transform computes the four-label XOR convolution. This is an exact
sum in floating-point arithmetic. Ties use NumPy argmax or PyMatching's choice.
Failure rates are Monte Carlo estimates. The table grows exponentially with
check count and this implementation fixes L=3 and T=2.

## Reading the outputs

- figures/comparison.png shows rates and paired changes from each algorithm's uniform baseline.
- figures/variation.png compares the algorithms directly and shows map-to-map variation.
- figures/crossover.png shows individual map-shuffle pairs with horizontal offsets for visibility.
- data/instances.csv records paired counts. For each prefix, a_only and b_only count
  failures unique to the first and second decoder. both counts joint failures.
  mw_uniform and ml_uniform compare against each algorithm's own uniform version.
  ml_mw compares MAP against MWPM and uniform_ml_mw does so at uniform rates.
- data/summary.csv reports failure rates in percent (mw, ml and their uniform versions)
  and paired differences in percentage points (delta, gap and uniform_gap).
  Negative changes favour the first decoder. Average over shuffles inside each map,
  then use a two-sided Student t interval on 40 independent map means. These
  approximate pointwise intervals include sampling, map and shuffle variation.
  They are neither simultaneous bands nor intervals for crossover locations.

## Observations for this seed

Calibration reduced failure by 2.232 percentage points for MWPM and 2.266 for
MAP. Calibrated MAP beat calibrated MWPM by 0.141 points (95% interval
0.101 to 0.181). At alpha 0.8 MAP lost to MWPM by 0.221 points, whereas
at 1.0 MAP beat MWPM again. Both did poorly relative to uniform at 1.0.
Decoder decisions can change abruptly when path weights or class scores swap
order. Connecting sampled points does not establish a unique or smooth crossover.
These results concern this synthetic noise ensemble only. They do not establish
a physical threshold, performance on a device or scaling with lattice size.
