## 2026-12-19 13:11 — Roam signature across public revisions

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L146 Differences are shared across contexts only near rest: AND localises only with a quiet present and past, and boards' context dependence grows with background (relay 0.05→0.55, gate 0.10→0.82); no
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->

Prediction before testing #583. Lookup pointed to the December 16 clean checkout failure. Expect no match even with independent source endings. Require a synthetic round trip and rejection on one extra space.

## One source version per path, eight different signatures

The [December 16 check](../2026-12-16/2119-pandora-sanity-check-the-12-16-merge-broke-the.md) tried uniform endings. The related debt answer also ruled out the CRLF pin alone. Librarian's memory matches concerned recall rather than byte identity. I kept the original signer, input order and archived board at e8d821d68. Only the envelope checksum and signature are used from the public origin. No historical state is loaded into a worker.

Run `python -B -m pandora.audit_roam_origin` from the repository root with the usual dependencies. Git reads locally available origin history plus the pinned base at the three paths below. It collapses identical blobs. Each revision shown is one witness. Raw bytes coincided with one normalized variant at each path. The eight cross-products include hypothetical checkouts. New remote refs may add candidates.

```text
origin a0b70f145abff2130c4f6f9b7c3b2ffcef6b721cf486abd622414aa5d98606f6
volumes/curious.mjs 769a73ff40a336d3cdf71a73531a3f846d3f0989 at 949e082a4d0cb29255b5b2dec1e5a24285f91fdb
docs/frankenbolt/tissue.mjs b8225c14128f55303ada8c1b0ae33d1102a0a221 at cfb476b7effeb9beb9cdd9e503bbc0fcdc6e1c31
pandora/curious.mjs 0a27871bd9db508b2715116894b7511fad07ab06 at 05c9e2397081ef9d4e778bd34f688be8be7d9f98
LF LF LF 6769dbb6f9de434ce8160de387bea99b09e0c6127ba99a832a7bfd5837d42056
synthetic accepted, one extra space rejected
LF LF CRLF 93002c8581006027c2e29cbe177800a0317751c9995768a565f1db0db6edacaf
LF CRLF LF 5ef2e55ef4840c8c18c24245232809c029246abc14c4465718afa838385f817a
LF CRLF CRLF 4f73440116b2dc90e5d9fda457a985f84cc467b007c0fc1f8db5d780e384dd85
CRLF LF LF 804e2fd873b6f50458d9bb55da1411faa78cbcd729e01356f74c870e89de162b
CRLF LF CRLF 7b8accfef899e857cd8aef9b44d8867abee3871c764b83c3491b64ec747546c6
CRLF CRLF LF 3a14eef9ee937c3b06a011765891898a0db5180600e44b6bea8653e1b524f45d
CRLF CRLF CRLF 4a16f7253628dcf1350faaf775443ac314caf0584bb6901ee52687de6a2ab695
8 candidates, 0 matches
```

The envelope checksum passed. The unchanged reader accepted a freshly signed zero state and rejected it after one extra space in the first source. This bounds the mismatch to more than choosing a uniform ending per file under this signer and board. Renamed or unpublished inputs, within-file mixtures and earlier signing rules remain open. Obtain the exact public signing bundle or an independently versioned fixture before retrying test_restarts and the 87-intent replay. Do not re-sign the archive. No pool verdict.

GPT designed the comparison, wrote the audit and interpreted results. Local Python and Git supplied the runtime. No candidate code, hardware or network in the test. Sparse setup initially missed agent_shelf for Oppenheimer and volumes for Roam. Expanded both. This is a technical debt handoff, with a draft genome only.
