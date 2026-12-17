# Recovering Senate voting patterns from pairwise records

**Ian Todd** · Sydney Medical School, University of Sydney · December 2026

[Mobile guide and paper](https://todd866.github.io/senate-pair-records/) · [Working paper (PDF)](paper/senate-pair-records.pdf) · [Read online](paper/manuscript.md) · [Replication guide](replication/README.md) · [Proof index](lean/theorems.csv)

Can an archive reveal how an entire group voted if it releases only counts for pairs of senators? Sometimes even a trio’s own counts leave its joint vote uncertain, yet the wider network determines **every voting pattern and how often it occurred**. The order of the rolls stays unknown.

The 17 December 2026 working paper clarifies the difference between two senators voting yes together and all three doing so. The data, methods and results are unchanged. The [original manuscript PDF](https://todd866.github.io/senate-pair-records/PSRM.pdf) remains available.

## What the Senate records reveal

We divided roll calls in the 80th through 116th US Congresses into 734 complete blocks of 32. Each block includes senators who cast a binary vote on every roll. In 731 blocks at least one trio had an uncertain joint yes count from its own pair tables.

| What the decoder receives | Blocks fully recovered out of 731 |
|---|---:|
| One set of pair tables for all 32 rolls | 59 |
| Separate tables for the first and last 16 | 159 |
| Separate tables for odd and even rolls | 145 |

![The mean uncertainty within trios falls across 37 Senates. Full recovery from pooled pair counts is most frequent in the final Congresses.](paper/figure-1.svg)

### What if the decoder stops?

A failed search leaves open whether a different voting history could fit the same counts. An archive owner with the original votes can check both possibilities. The [companion analysis](docs/identification.md) certifies **415 unique histories** including the 59 recovered above, constructs **127 alternatives** in separate blocks and leaves **189 unresolved**.

Even assigning every unresolved early block to the unique category gives at most 212 of 317 (66.9%) in the 80th–96th Congresses. At least 54 of 75 (72.0%) are unique in the 113th–116th. This comparison describes the eligible voters and blocks studied here. Attendance, membership and repetition of voting patterns all changed.

## Reproduce the results

Run from the repository root with Python 3.11. These checks use the standard library and the supplied aggregates.

```sh
python3.11 replication/replicate_votes.py --tables
python3.11 -m unittest discover -s replication
```

To rebuild from [Voteview](https://voteview.com/data), install the Python dependencies in a virtual environment and have curl and a C++17 compiler available. The script verifies 111 file hashes before analysis. Raw vote files are excluded from this repository.

```sh
python3.11 -m pip install -r requirements.txt
python3.11 replication/replicate_votes.py --download
python3.11 paper/figure.py
python3.11 paper/render.py
```

The [replication guide](replication/README.md) includes a worked example, offline inputs and checks for each table. The [block classifications](replication/extension/certificates.csv) and [analysis history](replication/AGENDA_EXTENSION.md) document the scope of the tests.

## Check the mathematics

[LocalArchive.lean](lean/LocalArchive.lean) proves sharp bounds for trios and the validity of forced removals. [IntegerSelector.lean](lean/IntegerSelector.lean) proves that integer combinations isolating each observed pattern certify uniqueness against all competing histories. The Lean proofs concern the mathematical tests. Python and C++ apply them to the voting records.

```sh
cd lean
lake update
lake exe cache get
lake env lean LocalArchive.lean
lake env lean IntegerSelector.lean
```

The project pins Lean and Mathlib. The [citation file](CITATION.cff) identifies this working paper and its replication software. The code is available under the [MIT license](LICENSE).
