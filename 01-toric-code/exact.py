"""Exact L=3 comparison under independent bit flips and perfect checks."""
import csv
from fractions import Fraction
from pathlib import Path

import numpy as np

from toric import Torus

BASE_DIR = Path(__file__).resolve().parent


def labels(torus, chains):
    # For open chains, seam parities are labels relative to fixed cuts.
    # Only the XOR of labels at equal syndrome is a winding invariant.
    parities = chains[:, torus.cuts].sum(axis=2) % 2
    return (parities[:, 0] + 2 * parities[:, 1]).astype(int)


def enumerate_classes():
    """Return counts[syndrome, class, weight] and PyMatching's chosen classes."""
    t = Torus(3)
    errors = ((np.arange(2**18)[:, None] >> np.arange(18)) & 1).astype(np.uint8)
    checks = t.syndrome(errors)
    ids = checks @ (1 << np.arange(9))
    unique, first, inverse = np.unique(ids, return_index=True, return_inverse=True)
    counts = np.zeros((len(unique), 4, 19), dtype=int)
    np.add.at(counts, (inverse, labels(t, errors), errors.sum(axis=1)), 1)
    recovery = t.decoder.decode_batch(checks[first])
    return counts, labels(t, recovery)


def compare(counts, chosen, p):
    """Use integers to distinguish exact ties from small probability gaps."""
    p = Fraction(str(p))
    if not 0 <= p <= Fraction(1, 2):
        raise ValueError('Expected a probability between zero and one half')
    a, b = p.numerator, p.denominator
    # Each weight-w pattern has the same numerator over b^18.
    weights = np.array([a**w * (b-a)**(18-w) for w in range(19)], dtype=object)
    mass = counts @ weights
    best = mass.max(axis=1)
    matching = mass[np.arange(len(chosen)), chosen]
    return (1 - Fraction(sum(matching), b**18),
            1 - Fraction(sum(best), b**18),
            int((matching < best).sum()))


def main():
    counts, chosen = enumerate_classes()
    with open(BASE_DIR / 'data' / 'exact.csv', 'w', newline='') as out:
        table = csv.writer(out)
        table.writerow(['p', 'matching_failure', 'optimal_failure',
                        'gain_percentage_points', 'strictly_suboptimal_syndromes'])
        for k in range(0, 501, 5):
            p = Fraction(k, 1000)
            mw, ml, worse = compare(counts, chosen, p)
            table.writerow([float(p), float(mw), float(ml), float(100*(mw-ml)), worse])


if __name__ == '__main__':
    main()
