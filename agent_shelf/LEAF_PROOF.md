# Why two bits pick out parity geometry under flips

This argument concerns the [leaf experiment](LEAVES.md). It is a mathematical explanation of the measured pattern, not a claim of priority. The key distinction is between updating a whole stored code and answering a single question about a changed world.

## Setting

Every binary world of length n is possible, with n at least two. A fixed Boolean goal f must be answered exactly before change and after any one specified bit flip. The encoder reads the world once and retains two bits. The decoder later gets the index of the flip, or a request for the original answer. There are no other inputs. Goals and cuts that differ only by complement have the same requirements.

**Claim.** The feasible nonconstant goals are parity tests, indicators of affine flats of codimension two, and their complements. For each of these the minimum answer partition suffices for arbitrary sequences of flips. A redundant representation of a simpler goal may still fail to update itself.

## Proof

Give each world x the signature consisting of f(x) and f at each of its n neighbours in coordinate order. Two worlds with different signatures cannot share a message. Conversely, an index into at most four signatures suffices.

If every two-coordinate square has even parity of its four outputs, the change in f along any coordinate is independent of every other coordinate. Integrating these constant differences from the origin gives a parity plus a constant. Otherwise take a square on coordinates i and j with odd parity. Complement the goal if needed so that exactly one corner is 1.

Read just the three signature columns for the current world, flip i and flip j. The four corners give 100, 010, 001 and 000. These exhaust the four-message budget. Each triple now determines the entire signature everywhere.

* In any parallel square, a 1 must have two zero neighbours because its triple starts with 1. Two diagonal ones would produce 011 at a zero corner, which is absent. Thus every parallel square has at most one 1.
* If a parallel square were all zero, all four corners would have triple 000. They would give the same answer when a transverse coordinate k flips. Its neighbouring square would be constant and hence also zero. The graph of parallel squares is connected, contradicting the original singleton.
* Each square therefore has a unique centre of value 1. Write its two-bit position as c(z), where z holds the other coordinates. The four triples identify the four relative offsets from c(z). In the column for flip k exactly one of these offsets maps to a 1 in the neighbouring square. Since each triple determines that column globally, the offset is independent of z. So c(z XOR e_k) XOR c(z) is constant for every k.

As in the first step, constant differences make c affine. The condition for f to be 1 is that the two distinguished coordinates equal c(z). This is a pair of independent affine parity equations. The two residual bits tell us which of the four offsets we occupy. Each flip adds a known two-bit vector, so they suffice for all future flip sequences. Conversely any such pair of equations can be maintained this way. This proves the claim.

## Why the count scales

Write q = 2^n - 1 for the number of nonzero parity cuts. Each unordered pair a,b determines a unique line {a,b,a XOR b}. Every line accounts for three unordered pairs. Thus there are q(q-1)/6 lines, with (q-1)/2 through each point.

Each line gives a four-cell partition. The three balanced binary cuts of its cells are precisely the three parity points. Its four unbalanced cuts are the four singleton indicators, up to complement. A nonlinear goal uses all four signatures, so its partition is forced and it cannot be counted on another line. Consequently:

* The total number of feasible goals is q + 4q(q-1)/6.
* Every first leaf can serve all q parity goals by installing a suitable second leaf. For any nonlinear goal a first leaf must split the four signature cells two and two. It must therefore be one of that line's parity points.
* A parity first leaf serves q + 4(q-1)/2 = 3q - 2 goals. Every other first leaf serves q. This assumes a free choice of the second formula before sensing.

For a separate check, suppose a message partition itself permits every toggle update. If x and y share a message then so do their translations by any vector. The class containing zero is closed under XOR, and every other class is its translate. Four classes therefore give two independent parity bits up to relabeling. This shorter argument alone says nothing about a code asked to answer just one selected goal. The square argument supplies the missing step.

## What kind of prime?

A leaf that cannot be dropped from one winning pair need not be an irreducible circuit. L XOR M is a single point in the parity geometry and also the result of a two-input calculation. The line constrains the distinctions a design needs, while three different pairs can supply them. If a builder charges for gates, the raw pair can be cheaper. If it already owns a parity computation, the reuse decision can change. Unique prime factorization would be the wrong prediction for these leaves.
