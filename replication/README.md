# Recovering Senate voting patterns from pairwise records

## Quick start

Run `python3.11 replicate_votes.py --tables` from the `replication` directory.
This recalculates the percentages, Figure 1 inputs, robustness checks
and win counts from the supplied integers. It needs only the standard library.
The package includes no raw votes. All scripts use ordinary Python with
assertions enabled. Do not run with optimization flags.

To audit a local record, supply N, a, b, c, ab, ac, bc. In Table 1 the
first two members are Cantwell and Tester. The following commands check
Rosen, Kaine and Blumenthal’s certificate for Rosen, in that order.

```
python3.11 pair_audit.py 16 4 4 2 4 2 2 --second 16 9 9 11 7 9 9
python3.11 pair_audit.py 16 4 4 6 4 4 4 --second 16 9 9 7 7 7 7
python3.11 pair_audit.py 32 13 13 13 11 11 11 --other 11 11 9 11
```

The first two examples have pooled interval [9,11]. The separate answers
are 9 and 11. The third uses d, ad, bd, cd. It returns 9. A missing
certificate gives None. The test assumes all supplied tables describe
the same real rolls. It does not test global network feasibility.

## Rebuild from the source files

Use Python 3.11, NumPy (tested with 2.4.4), a C++17 compiler named c++
(Clang or GCC) and curl for downloads. Run one command.

```
python3.11 replicate_votes.py --download
python3.11 replicate_votes.py --inputs /path/to/existing/files
```

Both modes check all 111 digests in extension/extension.sha256 before
rebuilding. Source files are the Senate members, rollcalls and votes CSVs
for Congresses 080 to 116, retrieved December 15, 2026 from
https://voteview.com/static/data/out/{kind}/S{number}_{kind}.csv
(see https://voteview.com/data). Updated Voteview files may have
different hashes. The script stops on a mismatch. The packaged
aggregates remain usable. The 114th CSV contains IDs ending in .0.

Full recomputation of the matched assignments is the slowest step.
Add `--reuse-matched` to use the supplied matched sums, while still
rebuilding the other aggregates and checking the matched calculation
by enumeration in 162 blocks. The final message identifies the mode used.
The code performs no random sampling, simulation or seed selection.

## Reading the files

* AGENDA_EXTENSION.md records which comparisons were fixed after the
  exploratory work. The grid is every fourth Congress beginning with
  the 80th. The new group excludes that grid and the 115th.
* vote_windows.py reconstructs the exploratory grid. check_vote_windows.py
  uses incidence matrices to check the 32-roll and last-roll results,
  the Table 1 individuals, the two PN75 decisions and the fourth member.
  agenda_windows.csv gives the matched pilot blocks.
* senate_extension.py builds extension/sensitivity.csv with
  roll_sensitivity.cpp. Offset zero gives the main blocks. rotate_0 is
  remaining chronological width. Average rotate_0 to rotate_15 for the
  circular mean. Divide random_sum by 601080390 for the unrestricted mean.
  witness and covered count ambiguous trio-blocks settled and initial
  width covered by the fourth-member test, respectively.
* extension/matched.csv gives per-block totals from agenda_windows.py.
  Divide whole_sum and within_sum by ways_whole and ways_within,
  respectively. Divide both_sum by their product. check_agenda.py
  verifies the number of assignments and movable rolls in all blocks.
  It directly enumerates all three designs when the number of combined
  assignments times max(1, eligible trios) is at most one million.
* extension_report.py checks the overlap between implementations,
  reproduces Table 4 and prints Congress lines. After Congress number,
  block count, trio count, pooled width and blank count come percentages
  in Table 4 order. Figure 1 uses network_report.py. The first coordinate
  is total pooled width over all eligible trios in the Congress. The
  second is 100 times the pooled success count divided by the number
  of blocks with positive local width.
* attendance.py and attendance.cpp relax the common-vote requirement.
  Each row in extension/attendance.csv is a block and shared sample size
  with a fixed early count. Divide random_sum by choose(common, early).
  The complete attendance stratum must reproduce the original blocks.

* reconstruct.py passes only a Gram matrix of binary columns (plus a
  leading constant one) to peel. Entry i,j counts joint yes votes.
  It derives both polarities, removes forced patterns and compares
  each recovered occurrence to the original rows. reconstruction.csv
  reports the number recovered. Table 3 requires 32 for the pooled
  column or 16 in each half for the split columns. Exclude blocks with
  zero pooled local width. test_network.py also checks forced recoveries
  against every multiset of four votes by four members.
* displacement.py and displacement.cpp rebuild displacement.csv.
  For s from zero to sixteen, choices_s counts legal agenda assignments
  exchanging s rolls per side. In each stratum with m bundles of size b
  and k initially early, exchanging j each way adds bj to s with weight
  choose(k,j) times choose(m−k,j). Multiply weights across strata.
  width_s sums remaining local width over all balanced assignments at
  that distance. Divide by choose(16,s) squared to get the conditional
  mean. Average with weights choices_s. Summing width_s directly must
  recover random_sum in every block. network_report.py prints results
  by Congress, era and number of agenda assignments.

* network_sensitivity.py reruns recovery at lengths 16, 32 and 64, and
  at three more 32-roll offsets. For the length check include blocks
  with at least three eligible members regardless of local ambiguity.
  For the historical comparison, bin eligible and distinct pattern counts
  by integer division by 1, 3, 5 or 10. Use positive-width blocks only.
  Retain strata shared by Congresses 97–112 and 113–116. Apply the later
  group frequencies to both. The report logs all four specifications.
* certificates.py uses original patterns for the additional uniqueness
  and alternative-history tests in [the companion analysis](../docs/identification.md).
  Run `python3.11 certificates.py` to summarize the block classifications.
  Run `python3.11 -m unittest discover` to check the small examples.

## Formal checks

With elan installed, run `cd ../lean` and run `lake update`, `lake exe cache get`,
then `lake env lean LocalArchive.lean` and `lake env lean IntegerSelector.lean`. First use downloads Mathlib and
its dependencies. The toolchain and Mathlib revision are pinned.
LocalArchive.lean combines the relevant declarations from CoalitionWindow,
ArchiveTiming and ArchiveWitness, removing unrelated imports and a
separate example. Each theorem has an axiom report.

Table 2 uses votes_range and votes_unanimity. The interval, strict
pooling criterion and invariance follow from archive_range,
archive_split, archive_loss and archive_observable. The reconstruction proof uses archive_seed and archive_peel. The history
construction and witness use archive_rolls, archive_realize,
archive_witness and archive_opposite. Formal verification covers the
mathematics. The empirical calculations are tested separately.
