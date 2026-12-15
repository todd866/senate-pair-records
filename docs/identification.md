# How often do pair tables have only one explanation?

This companion analysis was designed after the removal results were known.
It asks a question an archive owner can check with the original rolls in hand.
Could a different multiset of complete voting patterns produce exactly the
same pair tables? The removal test in the paper works from the summaries
alone. The two tests here also use a known realization.

## Two ways the search can end

A block contains 32 rolls. Fix the set of senators who gave a binary answer on
all 32. A pattern is one row of this binary matrix, with a column for each
eligible senator. The order of the rows is immaterial. Repetitions count.

**A different history.** Pick four distinct patterns. If each column has
zero, two or four yes votes, flip the entries of every column with two.
The total for each column is unchanged. A constant column has the same
overlap with every other column as before. For two balanced columns with
overlap t, the new overlap is 4 − 2 − 2 + t = t. Thus every pair table
survives. Require a change in the multiset and verify the new history
against every original count.

For example, 000, 011, 101, 110 can be replaced by 111, 100, 010, 001.
The groups vote yes together zero times in one history and once in the
other. Each individual votes yes twice and each pair once. This is the
three-person parity example. The implementation searches across the full
set of participants by joining pairs of rows with the same bitwise XOR.

**A unique history.** Append a constant column of ones. Collapse repeated
rows temporarily and call the resulting matrix X. Suppose integer
combinations of its columns generate every integer vector on those
distinct rows. In particular, for each observed pattern p there is an
integer linear combination z that is one at p and zero at all other
observed patterns. The same formula can be evaluated on any competing
history, including patterns absent from the original.

1. Pair counts give the sum of z, the sum of its square and its inner
   product with every voter column. Expand the products and use the
   constant column for single counts. These values agree across all
   compatible histories.
2. The sum of z² − z is zero. Any integer t satisfies t² − t ≥ 0, with
   equality only at zero and one. So z is binary on the competitor too.
   A real-valued linear span alone would not justify this step.
3. On the rows selected by z, every column agrees with p. A yes in p
   forces that column’s overlap with z to equal the sum of z. A no in p
   forces zero overlap. Every occurrence of p is selected because z is a
   fixed function of the pattern. Hence p has exactly its original count.
4. Repeat for every observed pattern. Their counts already exhaust the
   block, leaving no room for other patterns.

The code uses integer column operations. Euclidean division reduces one
row at a time to a greatest common divisor. A unit pivot lets the remaining
columns generate the sublattice with zero at that row. Reaching a unit at
every row suffices. One may first subtract forced patterns from the pair
tables and apply this check to the residual history.

This calculation is related to [Kueng and Tropp’s work on binary
component decomposition](https://doi.org/10.1137/19M1278612).
Here the data are integer counts and the observer checking uniqueness
has a candidate history. No claim of priority for integer matrix
techniques is necessary for the empirical comparison.

## Results

Among the 731 blocks with at least one locally ambiguous trio, 59 were
completely recovered from the pair tables by forced removals. Integer
selectors certified 355 additional blocks and one more after partial
removal. The alternative-history check certified 127 cases of genuine
ambiguity. The remaining 189 have no verdict.

| Congresses | Blocks | Unique | Alternative exists | Open | Possible share unique |
|---|---:|---:|---:|---:|---:|
| 80–96 | 317 | 89 | 105 | 123 | 28.1–66.9% |
| 97–106 | 223 | 185 | 5 | 33 | 83.0–97.8% |
| 107–112 | 116 | 87 | 11 | 18 | 75.0–90.5% |
| 113–116 | 75 | 54 | 6 | 15 | 72.0–92.0% |
| All | 731 | 415 | 127 | 189 | 56.8–82.6% |

These are logical bounds for the observed blocks. They are not confidence
intervals. The first group can reach at most 212/317. The final group has
at least 54/75. The middle groups rule out reading this comparison as
evidence of a steady rise. There were large changes in attendance and
the number of distinct vote patterns. The blocks, eligibility rule and
exploratory grouping of Congresses matter.

## Reproduction

From the project root run `python3 replication/certificates.py`.
The [block results](../replication/extension/certificates.csv) contain
only counts and classification labels. The script joins them to the
main analysis by Congress, first roll and eligibility, and excludes
the three zero-width blocks for this table. The full replication command
also reconstructs the alternative histories, checks the pair tables and
recomputes the integer tests. The small tests enumerate all 3,876
multisets of four binary rolls by four members and group them by their
pair tables.
