"""Two noisy rounds followed immediately by a perfect check. L=3."""
import sys
from pathlib import Path
import numpy as np
from scipy.sparse import bmat, eye
from pymatching import Matching

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Project 1 - Toric-code decoding"))
from toric import Torus
from exact import labels

torus = Torus(3)
H = torus.H
I = eye(9, dtype=np.uint8)
# Columns are data increments x1, x2 and measurement errors m1, m2.
# Rows are differences of successive readings starting from zero.
graph = bmat([[H, None, I, None], [None, H, I, I],
              [None, None, None, I]], format='csc', dtype=np.uint8)
bits = 1 << np.arange(9)
# Even syndromes have eight free bits and a determined ninth bit.
patterns = ((np.arange(512)[:, None] & bits) != 0).astype(np.uint8)
even = np.arange(256) + 256 * (patterns[:256].sum(1).astype(int) % 2)
# Characters of the two-bit XOR group.
W = np.array([[1,1,1,1],[1,-1,1,-1],[1,1,-1,-1],[1,-1,-1,1]])


def sample(p, q, shots, rng):
    faults = (rng.random((shots, 54)) < np.r_[p, p, q, q]).astype(np.uint8)
    events = (graph @ faults.T).T % 2
    truth = labels(torus, faults[:, :18] ^ faults[:, 18:36])
    return np.ascontiguousarray(events), truth


def matching(p, q, events):
    rates = np.r_[p, p, q, q]
    decoder = Matching.from_check_matrix(graph, weights=np.log((1-rates)/rates))
    recovery = decoder.decode_batch(events)
    return labels(torus, recovery[:, :18] ^ recovery[:, 18:36])


def increment_mass(p):
    """Joint probability of one data increment's syndrome and seam label."""
    mass = np.zeros(1024)
    mass[0] = 1
    effects = (H.toarray()[:8].T @ bits[:8]) + 256 * labels(torus, np.eye(18, dtype=np.uint8))
    for rate, effect in zip(p, effects):
        mass = (1-rate)*mass + rate*mass[np.arange(1024) ^ effect]
    return mass.reshape(4, 256).T


def logical_table(p, q):
    """Joint mass indexed by noisy first reading, perfect final syndrome, label."""
    data = increment_mass(p)
    readout = np.where(patterns, q, 1-q).prod(axis=1)
    likelihood = readout[np.arange(512)[:, None] ^ even]
    # For each final syndrome f, sum over hidden first syndrome s.
    # The second increment has syndrome f XOR s. Multiply in the
    # Walsh basis to convolve the two seam labels by XOR.
    pairs = np.arange(256)[:, None] ^ np.arange(256)
    transformed = []
    for a in (data @ W).T:
        # Apple Accelerate can raise spurious flags on bounded products.
        with np.errstate(all="ignore"):
            result = (likelihood * a) @ a[pairs]
        if not np.isfinite(result).all() or np.abs(result).max() > 1.000001:
            raise ArithmeticError("Invalid joint mass transform")
        transformed.append(result)
    return (np.stack(transformed, axis=-1) @ W) / 4


def logical(p, q, events):
    d = events.reshape(-1, 3, 9)
    first = d[:, 0] @ bits
    final = (np.bitwise_xor.reduce(d, axis=1) @ bits) % 256
    # The last noisy reading differs from the perfect one by m2 alone.
    # Its likelihood is common to all classes and cancels in the argmax.
    return logical_table(p, q)[first, final].argmax(axis=1)
