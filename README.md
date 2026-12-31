# Toric-code decoding

I wanted to see when a shortest correction gives the wrong logical answer, and how much the answer depends on knowing where errors are likely.

Both simulations use the toric code with independent bit flips. A trial fails if the error and correction together wind an odd number of times around either direction of the torus.

## 1. Perfect measurements

On a 3 × 3 lattice at a 10% bit-flip rate, six syndromes favour a logical class that contains no shortest correction. These syndromes occur in only 0.48% of trials. Choosing the most probable class lowers the exact failure rate from 22.61% to 22.59%.

[Worked example](01-toric-code/Findings.md) · [Model and code](01-toric-code/README.md)

## 2. Noisy measurements

I then looked at a 3 × 3 lattice with two noisy rounds. Some qubits and checks were ten times as likely to fail as others. The rates below are averages over 40 simulated noise maps.

| Logical failure rate | Uniform estimate | Correct local rates |
| --- | ---: | ---: |
| Minimum-weight perfect matching (MWPM) | 8.56% | 6.33% |
| Logical maximum a posteriori (MAP) | 8.45% | 6.19% |

In this example, giving MWPM the correct rates helped more than switching decoders. Using an inaccurate map could make either decoder worse than using a single average rate.

[Calibration results](02-hardware-aware/Findings.md) · [Model and code](02-hardware-aware/README.md)

## Running the simulations

Run these commands from the repository root on macOS or Linux. The saved results were generated with Python 3.9.6.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Each project README gives the commands to regenerate its data and figures. Both projects use [PyMatching](https://arxiv.org/abs/2105.13082) for MWPM. For background on decoding, see [Topological quantum memory](https://arxiv.org/abs/quant-ph/0110143) by Dennis et al.

## Acknowledgement

I used OpenAI Codex to help write the simulation code, tests, analysis and documentation.
