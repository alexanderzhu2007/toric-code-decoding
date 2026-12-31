"""Run from this directory with ../.venv/bin/python simulate.py."""
import csv
from pathlib import Path

import numpy as np
from decoders import sample, matching, logical

BASE_DIR = Path(__file__).resolve().parent
SEED = 314159
MAPS, PERMS, SHOTS = 40, 4, 25000
ALPHAS = np.linspace(0, 1, 11)


def hardware(rng):
    # Same histogram on every device, different spatial arrangements.
    return rng.permutation([.01]*12 + [.10]*6), rng.permutation([.01]*6 + [.10]*3)


def compare(p, q, events, truth):
    return np.array([f(p, q, events) != truth for f in (matching, logical)])


def counts(a, b):
    """Failures of a only, b only, both. Difference is (first-second)/shots."""
    return [np.sum(a & ~b), np.sum(b & ~a), np.sum(a & b)]


def main():
    with open(BASE_DIR / 'data' / 'instances.csv', 'w', newline='') as out:
        writer = csv.writer(out)
        writer.writerow(['map', 'perm', 'alpha', 'shots'] + [
            pair + '_' + key for pair in ('mw_uniform', 'ml_uniform', 'ml_mw', 'uniform_ml_mw')
            for key in ('a_only', 'b_only', 'both')])
        for i in range(MAPS):
            rng = np.random.default_rng([SEED, i])
            p, q = hardware(rng)
            events, truth = sample(p, q, SHOTS, rng)
            base = compare(np.full(18, .04), np.full(9, .04), events, truth)
            calibrated = compare(p, q, events, truth)
            for j in range(PERMS):
                shuffle = np.random.default_rng([SEED, i, j, 1])
                sp, sq = shuffle.permutation(p), shuffle.permutation(q)
                for k, alpha in enumerate(ALPHAS):
                    mw, ml = calibrated if k == 0 else compare(
                        (1-alpha)*p + alpha*sp, (1-alpha)*q + alpha*sq, events, truth)
                    writer.writerow([i, j, round(alpha, 3), SHOTS] +
                                    counts(mw, base[0]) + counts(ml, base[1]) +
                                    counts(ml, mw) + counts(base[1], base[0]))
            print('Finished map', i+1, flush=True)


if __name__ == '__main__':
    main()
