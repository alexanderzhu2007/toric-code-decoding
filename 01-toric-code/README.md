# When does a larger toric code help?

This is a worked reference for a learning project. Start with lesson1.py. Try each prediction before opening the corresponding implementation.

## Running locally

From this folder, run the first example with just Python.

    python3 lesson1.py

The simulation uses the shared virtual environment in the parent folder. To recreate it with Python 3.9, run these two commands.

    python3 -m venv ../.venv
    ../.venv/bin/python -m pip install -r ../requirements.txt

Run the tests and regenerate data/results.csv and figures/comparison.png with the following commands.

    ../.venv/bin/python -m unittest discover -s tests -v
    ../.venv/bin/python experiment.py

## Study path

1. **Parity.** In lesson1.py, compare 010 and 101. Which observable distinguishes them? Can any product of the two checks do it? Derive the failure probability by counting errors of weight two or three.
2. **Binary matrices.** Write the two rows 110 and 011 on paper. Multiply by each error column modulo two. Prove that adding 111 to any error leaves both checks unchanged. Compare [Pauli stabilisers](https://qubit.guide/7.2-pauli-stabilisers.html) and [quantum codes from classical codes](https://qubit.guide/14.3-quantum-codes-from-classical.html).
3. **Geometry.** Draw a 3 by 3 grid with opposite sides identified. The physical qubits live on edges. Each square has a Z check around its boundary. Each vertex has an X check on incident edges. The checks commute because a star and a square share either zero or two edges. An X error changes only the two adjacent Z checks. Put a dot at each square centre and join adjacent dots across each qubit. This is the dual lattice used in toric.py.
4. **Indexing.** Number the dots 0 through 8 in row order. Edges 0 through 8 go right and 9 through 17 go down from their corresponding dots. Predict the endpoints of edge 2 and of edge 11. Inspect Torus(3).H.toarray() afterwards. Every column has two ones, so the number of defects is even.
5. **Decoding.** For independent flips with probability p below 1/2, a particular chain of weight w has probability p^w (1-p)^(2L²-w). Minimising w finds a most probable individual chain. PyMatching pairs syndrome defects along minimum-total-length paths. Only the syndrome is passed to the decoder. Equal weights can give ties.
6. **Topology.** Add the guessed chain to the true chain modulo two. Each dot now has even degree. Small closed loops are products of stars. A loop winding once around the torus cannot be built that way. Count intersections with each periodic seam modulo two. Either odd parity means logical failure. Predict the result for two parallel winding loops before reading tests/test_toric.py.
7. **Statistics.** In experiment.py each point uses 10,000 independent trials. The rate counts shots with at least one logical X, counting a double failure once. Bars are pointwise 95% Wilson intervals. Lines only join samples. Crossings can drift with size. A precise infinite-size threshold requires additional modelling, sizes and uncertainty analysis.

## Assumptions and checks

The initial state lies in the code space. There is one round of independent X errors with perfect syndrome extraction and correction. The program tracks the logical Pauli action, independent of the encoded amplitudes. No Z noise, measurement faults or coherent rotations are included.

The tests check all single errors, both winding directions and a contractible square across periodic boundaries. For L = 3 the exhaustive test compares the decoder's weight with brute force for all 256 syndromes. At uniform noise the four winding classes are equally populated per syndrome because adding either fundamental loop permutes them. Exactly three quarters of all patterns must fail.

## Exact comparison on the 3 by 3 torus

Run `../.venv/bin/python exact.py` to regenerate data/exact.csv. The 101 rows cover p = 0 to 0.5 in steps of 0.005. For each syndrome, the two fixed seam parities label four classes. Two chains with identical syndrome and label differ by a stabiliser. Count chains by syndrome, label and weight once, then sum their probabilities separately at each p. PyMatching selects a minimum-weight representative. The optimal logical decoder selects the class with greatest total probability. A tie for best counts as optimal. The gain column measures the reduction in failure probability in percentage points.

[Read the worked example and results](Findings.md). The comparison uses exact rational arithmetic until CSV export. The tests check independent residual grouping with shifted cuts at p = 0.10, exact endpoints and class sizes.
