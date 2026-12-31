"""One perfect round of Z checks under independent X noise."""
import numpy as np
from scipy.sparse import csc_matrix
from pymatching import Matching


class Torus:
    def __init__(self, L):
        if L < 3:
            raise ValueError('Use L >= 3 to avoid parallel edges.')
        self.L = L
        n = L * L
        self.edges = 2 * n
        # Dual lattice. Each site is a plaquette of the physical lattice.
        # Qubits 0..n-1 point right, n..2n-1 point down, in row-major order.
        sites = np.arange(n).reshape(L, L)
        right = np.roll(sites, -1, axis=1)
        down = np.roll(sites, -1, axis=0)
        start = np.tile(sites.ravel(), 2)
        end = np.concatenate((right.ravel(), down.ravel()))
        rows = np.concatenate((start, end))
        cols = np.tile(np.arange(self.edges), 2)
        self.H = csc_matrix((np.ones(len(rows), dtype=np.uint8), (rows, cols)),
                            shape=(n, self.edges))
        self.decoder = Matching.from_check_matrix(self.H)
        # Edges crossing the periodic boundaries in x and y.
        self.cuts = np.stack((sites[:, -1], n + sites[-1, :]))

    def syndrome(self, errors):
        return (self.H @ errors.T).T % 2

    def winding(self, closed):
        """Two crossing parities per closed chain, including disconnected loops."""
        return closed[:, self.cuts].sum(axis=2) % 2

    def failures(self, errors):
        guesses = self.decoder.decode_batch(self.syndrome(errors))
        residual = errors ^ guesses
        if self.syndrome(residual).any():
            raise RuntimeError('Correction left a nonzero syndrome')
        return self.winding(residual).any(axis=1)

    def sample(self, p, shots, rng):
        if not 0 <= p < 0.5 or shots < 1:
            raise ValueError('Require 0 <= p < 1/2 and positive shots')
        count = 0
        for start in range(0, shots, 2000):
            size = min(2000, shots - start)
            errors = (rng.random((size, self.edges)) < p).astype(np.uint8)
            count += int(self.failures(errors).sum())
        return count
