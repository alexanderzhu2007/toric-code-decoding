"""Reproduce the finite-size comparison with independent samples at each point."""
import csv
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import binomtest
from toric import Torus

BASE_DIR = Path(__file__).resolve().parent
SHOTS = 10000
SEED = 20261226


def main():
    fig, ax = plt.subplots(figsize=(8, 5), layout='constrained')
    with open(BASE_DIR / 'data' / 'results.csv', 'w', newline='') as out:
        table = csv.writer(out)
        table.writerow(['L', 'p', 'shots', 'failures', 'rate', 'lower95', 'upper95'])
        for L in (3, 5, 7, 9, 11, 13):
            t = Torus(L)
            points = []
            for k in (40, 60, 80, 90, 95, 100, 105, 110, 120, 140, 160):
                p = k / 1000
                rng = np.random.default_rng([SEED, L, k])
                f = t.sample(p, SHOTS, rng)
                rate = f / SHOTS
                lo, hi = binomtest(f, SHOTS).proportion_ci(method='wilson')
                table.writerow([L, p, SHOTS, f, rate, lo, hi])
                points.append([p, rate, rate-lo, hi-rate])
            x, y, low, high = np.array(points).T
            ax.errorbar(x, y, yerr=[low, high], label=f'L = {L}', marker='o',
                        ms=4, lw=1.5, capsize=2)
            print('Finished L =', L, flush=True)
    ax.set(xlabel='Physical bit-flip probability per edge', ylabel='Probability of a logical X on either or both qubits',
           title='Toric code with perfect checks and minimum-weight matching')
    ax.grid(alpha=.2)
    ax.legend(ncol=2, frameon=False)
    fig.savefig(BASE_DIR / 'figures' / 'comparison.png', dpi=160)


if __name__ == '__main__':
    main()
