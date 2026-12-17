# Recovering Senate voting patterns from pairwise records

Ian Todd

Sydney Medical School, University of Sydney

ORCID 0009-0002-6994-0917

## Abstract

If an archive keeps only summaries for pairs of senators, can readers reconstruct how the whole chamber voted? We study 734 blocks of 32 US Senate roll calls from 1947 to 2020, retaining senators who voted yes or no throughout each block. In 731 blocks, at least one trio’s own pair summaries left its three-way yes count uncertain. Using all eligible pairs, our procedure recovered every voting lineup and its frequency in 59 of those 731 blocks. Order remains unknown. Checks using the original votes certified uniqueness in 356 more and found alternatives in 127. Splitting blocks into halves yielded 159 recoveries and separating odd and even rolls yielded 145. The causes remain open.

Keywords: legislative behavior, temporal aggregation, partial identification, roll calls, political networks

<!-- page -->

## Two votes on one nomination

Consider Senate roll calls 65–96 in 2019. On 11 of these 32 votes, Maria Cantwell and Jacky Rosen both voted yes. Jon Tester joined them on nine of those 11 occasions. Replace Rosen with Tim Kaine and the three-way yes count rises to 11. Only the second trio reaches an illustrative threshold of ten. This is not a Senate rule.

Could a reader tell the trios apart using just the three pair summaries within each group? No. Each senator voted yes 13 times. For any pair in either trio, the two senators both voted yes 11 times, both voted no 17 times and split twice in each direction.

Table 1 counts votes by all three senators together. Each row adds the named senator to Cantwell and Tester.

| With Cantwell and Tester | Yes, first 16 | Yes, last 16 | All three yes | All three no |
|---|---|---|---|---|
| Rosen | 2 | 7 | 9 | 17 |
| Kaine | 4 | 7 | 11 | 15 |

Table 1. The first two counts show how often all three voted yes in each half. The final two count unanimous votes across all 32 rolls. Each half’s pair tables fix its three-way yes count. Pooled within-trio tables allow 9, 10 or 11 for either group.

Rosen and Kaine differed on eight rolls. Only two differences occurred when both Cantwell and Tester voted yes. On April 29 the Senate voted on cloture for William Cooper’s nomination. On April 30 it voted on confirmation. Kaine voted yes and Rosen no both times (US Senate 2019a, 2019b). Two votes separated the trios, yet they concerned one appointment.

We found this example by searching the rolls. A fourth senator resolves it. Richard Blumenthal voted yes 11 times, each time with both Cantwell and Rosen. Those two could not have voted yes together on any other roll. That would make 12. So Blumenthal’s nine shared yes votes with Tester give the three-way count for Cantwell, Rosen and Tester. The pair tables of all 79 eligible senators determine every lineup and its frequency, but cannot match lineups to nominations.

<!-- page -->

## Which questions survive aggregation?

A legislature with 100 members has 4,950 pairs and 161,700 trios. A publisher who releases only pair tables faces a practical question. Which joint decisions can readers still recover?

Studies of legislative alignment use pairwise agreement (Andris et al. 2015). Projecting participation onto pairs can obscure which events people shared (Neal 2014, Benson et al. 2018). We study a relatively rich projection. Each pair has a complete two-by-two table on the same rolls. A single agreement rate generally gives too little information for our calculation. An archive with a different attendance denominator for each pair also falls outside it.

Bounds on a missing cell given margins are well established (Dobra et al. 2007, sec. 2). In ecological inference, separate precinct bounds can constrain an aggregate (King 1997, ch. 5). We compare two readings of the same Senate record. The first gives readers only the three pair tables for the trio they ask about. The second lets readers consult tables for every other participant too.

Reconstructing groups from their pairwise projections is also a problem in network theory. Bresler et al. (2025) study random hypergraphs with groups of a fixed size. Here the sizes of the yes coalitions vary. We exploit counts of both agreement and disagreement and give a certificate that readers can check without a probability model.

<!-- page -->

## A diagnostic for three legislators

Across N common binary decisions, let a, b and c count individual yes votes. Let ab, ac and bc count how often both members of each pair voted yes. These symbols denote counts, not products. If all three voted yes t times, the eight pattern counts must be as follows.

| Pattern | Count | Pattern | Count |
|---|---|---|---|
| 111 | t | 000 | N−a−b−c+ab+ac+bc−t |
| 100 | a − ab − ac + t | 011 | bc − t |
| 010 | b − ab − bc + t | 101 | ac − t |
| 001 | c − ac − bc + t | 110 | ab − t |

Table 2. A one marks assent. The left patterns have an odd number of ones and the right patterns an even number. All entries must be nonnegative integers.

Listing each pattern as often as its nonnegative cell count constructs a history for every feasible table. Raising t by one adds one to each odd cell and subtracts one from each even cell. Thus the smallest odd count bounds the number of steps down and the smallest even count bounds the steps up. The interval width W, upper endpoint minus lower endpoint, is the sum of those two minima. Total unanimity stays fixed. Each class has four cells, so W cannot exceed N/4. A width of two leaves exactly two integer thresholds unresolved for claims of the form “at least k joint yes votes.”

### When do the periods matter?

For two periods X and Y the separate width is W(X) + W(Y). Every integer between the summed endpoints can be obtained by concatenating admissible periods. In the pooled table the count for each pattern is its sum over periods. The minimum of those sums is at least the sum of the two minima. Equality holds exactly when some pattern attains both minima. Apply this argument to each parity class. Pooling strictly widens the interval if either class lacks a common minimizer. Ties count. The proof places no probability law on votes.

<!-- page -->

Reconstruct Table 2 for any feasible count in each period. A different choice shifts all cells of a given parity equally, preserving the minimizing patterns. In Table 1 the separate widths are zero. Pooling leaves two thresholds unresolved.

### What can another legislator add?

A wider network can settle a local ambiguity. Let A, B and C be the three yes sets. Find a fourth member whose yes set D has size ab and whose overlaps with A and B each equal ab. These three equalities are necessary and sufficient for D to equal the intersection of A and B. The overlaps give containment and the sizes give equality. Read the joint count from the overlap of D and C. The fourth member’s no set works too, since the overlap of A with that set is a minus the joint yes count for A and the fourth member.

We check both signs of every other eligible member against all three pair intersections. This is a sufficient test for identification in a larger network. Its failure leaves open what other constraints imply. For the Rosen trio, five other senators, including Blumenthal, individually supply the Cantwell–Rosen intersection with their yes votes.

In the local calculation each trio is considered separately. Its bounds are sharp for that question. The different trios’ extreme values need not be achievable in one history. To see how far these two readings of a record can diverge, we next try to recover a whole block.

<!-- page -->

## Recovering a complete voting pattern

Suppose on three rolls A voted yes and B voted no. Every time A voted yes, C voted yes. Every time B voted no, D voted no. In a four-member chamber the three rolls must therefore all read yes, no, yes, no. Each premise is visible in a pair table. Remove those three copies by subtracting three from the corresponding cell of every pair table. A cell that was positive may now be zero, revealing another implication.

The algorithm searches for any occupied pair cell that forces the response of every eligible legislator. For each other member, at least one of the two seed responses must rule out one of that member’s answers. If the test succeeds, the seed cell count gives the exact multiplicity of the resulting complete pattern. The implementation also allows a single response to force the rest.

Why can we trust a complete recovery? Any other history with the same pair tables must contain that occupied cell. The same zero cells force the same responses there. Remove the same pattern from both histories. Their residual tables agree. Induction gives equality up to reordering if all rolls are removed.

A stalled search gives no verdict on uniqueness. The test returns a lower bound on how often the tables identify the entire multiset. Reordering loses dates, bill identities and the sequence of decisions. For a divided record, we apply the test in each group separately.

<!-- page -->

## Comparing records of the same size

The comparison covers the 80th through 116th US Senates (1947–2020). We ordered Voteview rolls by number within Congress, dropped presidential entries and divided the series into disjoint blocks of 32 starting at roll one (Lewis et al. 2026). The 734 complete blocks contain 23,488 of 24,121 rolls. Incomplete tails drop out. We retained a trio in a block only if all three cast a yea or nay on all 32 rolls (codes 1 and 6). The median block had 50 eligible senators, with a range of zero to 98.

We initially explored forecasting in the 115th and 116th Congresses. The direction of the forecasting difference reversed. We then chose this descriptive question and examined every fourth Congress starting with the 80th. After seeing those ten results we added agenda comparisons. We recorded the extension locally before analyzing the remaining 26 Congresses (AGENDA_EXTENSION.md, December 15, 2026). The 115th enters the full series only. There was no public preregistration. Reconstruction and sensitivity checks were exploratory.

For each trio and block, compare the pooled width with the sum of widths after dividing the same rolls into two groups of 16. Sum over eligible trio-blocks and divide the reduction by total pooled width. Each unresolved threshold gets equal weight. All trios in a block use the same assignment. Chronology uses the first and last 16 rolls. We average over all 601,080,390 choices for the unrestricted benchmark.

<!-- page -->

## What the network reveals

Among 731 blocks with positive pooled local width, forced removal recovered all 32 voting patterns in 59. They contained 229,432 trio-blocks whose local tables left more than one answer. These include both trios in Table 1. Table 3 excludes two blocks with no local ambiguity and one without eligible members.

| Congresses | Blocks | Pooled | By time | Odd–even |
|---|---|---|---|---|
| 80–96 | 317 | 3 | 16 | 18 |
| 97–106 | 223 | 12 | 53 | 49 |
| 107–112 | 116 | 6 | 35 | 26 |
| 113–116 | 75 | 38 | 55 | 52 |
| All | 731 | 59 | 159 | 145 |

Table 3. Complete recoveries among the same 731 blocks with at least one ambiguous trio. By time splits each block at the midpoint. Odd–even separates alternating rolls. Both halves must be recovered. We chose the Congress groupings after examining the results.

The two splits agreed on 110 successes. Chronology alone succeeded in 49 blocks and alternation alone in 35. Halving the block helps under either arrangement. In the 116th Senate the three columns give 15, 21 and 20 successes in 22 blocks. The same test on the 114th gave just 1, 3 and 3 in 15.

<!-- page -->

![Local uncertainty and network recovery](figure-1.svg)

Figure 1. Mean width from each trio’s own pooled tables (top) and recovery by forced removal among blocks with positive width (bottom). Dark bars mark the final four Congresses. Each Congress uses its own eligible members. The plots use computed totals and code written with OpenAI Codex.

Mean local width fell from 1.32 votes in the 80th–96th Congresses to 0.084 in the 113th–116th. The lower panel tracks one algorithm. A failed search leaves uniqueness open.

<!-- page -->

## When removal stalls

The companion analysis uses the original votes to check uniqueness. Integer combinations of voter columns and a constant can sometimes pick out each distinct pattern. Their first and second moments follow from pair counts. This certified 356 additional blocks, including one after partial removal. In 127 others, changing four rolls preserved every pair table while changing the multiset. Of 731 blocks, 415 therefore have a unique explanation, 127 have alternatives and 189 remain unresolved.

## How much depends on the block?

For a check across lengths, include every block with at least three eligible senators, even when all local counts are known. Forced removal succeeded in 590 of 1,491 blocks of 16, 60 of 733 blocks of 32 and none of 349 blocks of 64. Shifting the 32-roll origin by eight, sixteen or twenty-four rolls gave recovery rates between 7% and 9%. Each change reselects voters.

Recovered 32-roll blocks had more eligible members than stalled blocks (medians of 67 and 46) and fewer distinct vote patterns (19 and 27). More members offer more potential witnesses. Repeated patterns reduce how many different responses the test must recover.

We compared the last four Congresses with the 97th through 112th, restricting both to positive-width blocks. Group both member counts and distinct pattern counts into intervals of five starting at zero. Keep groups represented in both periods and weight them by their share of retained later blocks. The comparison retained 160 earlier and 64 later blocks. Recovery rose from 13.8% to 46.9%. Exact matching retained only eight later blocks, with recovery of 25% versus 37.5%. This exploratory check has limited overlap. Shifts in business, party voting and attendance remain possible explanations.

<!-- page -->

## Keeping related business together

The local question is useful even when full recovery stalls. How well do two summaries preserve a trio’s count when the reader can consult only that trio’s tables?

Use each trimmed Voteview bill number as an item within a block. Each of the 1,904 blanks gets a separate label. The median largest item occupies eleven rolls. The agenda benchmark combines two uniform choices.

First, take items wholly on one side. Among those of each size, choose which go first, preserving the number of early items of that size. Each item moves intact. Second, for each item spanning the midpoint, choose which of its rolls go first, preserving its early count. All choices are independent. Every permitted assignment, including the observed one, counts equally within the block.

The first choice can move 7,318 rolls and the second 7,713. In total 64% can move. The remaining 8,457 stay fixed. The median block admits 3,710 assignments. Twelve blocks admit only one. An item can contain different amendments or cross a block boundary. The benchmark retains some timing information by construction. Its comparison with unrestricted splits cannot isolate a causal contribution of the agenda.

For each parity class, start with four zero counts. For each available bundle, accumulate the number of ways to reach each vector of counts by taking or skipping it, tracking the quota. Combine the resulting distributions across strata by adding vectors and multiplying multiplicities. Subtract each vector from the full counts for the complement. Average the sum of both minima, then add across classes and trios. Linearity permits this calculation despite overlapping trios.

<!-- page -->

## How much does chronology add?

Of 22,820,615 trio-blocks, 9,214,915 allowed multiple counts when pooled. The chronology split narrowed 5,419,797 intervals and resolved 3,324,141 completely. Summed width fell from 14,394,145 to 7,624,213. In the wider pooled network the fourth-member test alone resolved 830,669 local ambiguities, covering 917,202 units of width. Those cases remain in the local comparison.

| Comparison | Removed | Lead (pp) | Per 1,000 | Wins |
|---|---|---|---|---|
| Chronological | 47.03% | – | – | – |
| Unrestricted | 41.91% | 5.12 | 32.3 | 37 |
| Circular | 45.70% | 1.34 | 8.4 | 29 |
| Whole items only | 46.84% | 0.20 | 1.2 | 22 |
| Within items only | 46.34% | 0.70 | 4.4 | 29 |
| Both choices | 46.09% | 0.94 | 5.9 | 29 |

Table 4. Each row gives the percentage of pooled width removed. Lead is chronology’s advantage over the row mean in percentage points and in additional thresholds settled per 1,000 eligible trio-blocks. Wins count Congresses where chronology did better, out of 37. Differences use unrounded values. Single-choice rows freeze the other choice at its observed value.

The circular comparison rotates the split one roll at a time, averaging the 16 distinct divisions on a circle. It keeps neighboring votes together except at the cuts and treats the endpoints as neighbors. Among 731 blocks with positive pooled width, the original cut achieved the minimum width, including ties, in 84. The median block had six strictly better cuts.

<!-- page -->

## Does the identity of the rolls matter?

The agenda assignments move 8.62 rolls on average between the two labeled halves, against 16 under unrestricted splitting. Perhaps any division close to the original one would do about as well.

To test that possibility, count the permitted agenda assignments exchanging exactly s rolls from each side. Give s that same probability in a second calculation, then choose s rolls uniformly from each half without using item labels. There are as many ways as the square of the number of ways to choose s of 16. This matches the entire distribution of the number moved in each block. The two designs can still differ in which positions move and which rolls travel together.

The comparison removed 43.99% against 46.09% under the agenda rule. At equal displacement the rule settled an extra 13.3 thresholds per 1,000 eligible trio-blocks. It did better in 35 of 37 Congresses and in 534 positive-width blocks, with 30 ties and 167 losses. The gap was 1.27 points in the exploratory ten and 2.26 in the additional 26. It reached 15.56 points in the 115th and reversed in the 108th and 112th.

The two designs therefore differ even after matching the number moved. The result cannot distinguish the effect of bill identity from the choice of positions or the effects of moving bundles. All agenda comparisons use the original block boundaries.

<!-- page -->

## Where the comparison reverses

In the 84th Congress chronology removed 39.40% and the combined benchmark 43.67%. One block contributed half the pooled width. In rolls 97–128, identifier S3183 covered 13 early and 15 late rolls. Averaging over the 37,442,160 ways to choose the early thirteen, with the other four rolls fixed, cut remaining width from 6,888 to 5,766.6.

Across the 731 positive-width blocks chronology beat the combined mean in 393, tied in 13 and lost in 325. The lead was 0.55 points in the 428 blocks where both choices varied. Weighting Congresses equally gave a lead of 1.32 points and weighting positive-width blocks equally gave 1.14. The 97th through 106th Congresses supplied 67% of pooled width. The 97th alone contributed 38% of the net lead. Dropping it gave a lead of 0.63 points. Dropping the 101st gave 1.34.

Starting eight, sixteen or twenty-four rolls later reselects blocks and eligible members. Across these starts the unrestricted lead ranged from 5.35 to 5.61 points. Allowing each trio up to two missing common votes gave 46,794,589 trio-blocks. Keeping each trio’s observed half sizes, chronology removed 47.60% against 42.05% for unrestricted assignments. Selection into recorded votes and complete attendance limits generalization (Ainsley et al. 2020). These overlapping counts describe a fixed record. They provide no independent trials of a hypothesis about alliances.

<!-- page -->

## Implications for legislative networks

A data publisher who removes individual roll records may still disclose entire voting patterns. Conversely, a stalled reconstruction can leave a particular trio’s count exactly determined. Readers should specify which tables support each claim. The tables cannot tell us why senators voted together.

## Verification and materials

Lean 4 checks the local interval, its attainability, the pooling criterion, the fourth-member certificate and the induction behind full recovery. Separate programs compute the empirical results. Python and C++ agree on pooled and chronological widths in all 734 blocks. A second Python calculation from incidence matrices checks the original ten Congresses, including the unrestricted means. Direct enumeration verified the agenda means in 162 blocks covering 12.9% of pooled width. Larger cases use one implementation. Summing the displacement calculation over all exchange sizes independently checks the unrestricted sums in every block. We checked every recovered occurrence against the raw votes.

The author used OpenAI Codex (GPT-6, OpenAI) on December 15, 2026 to retrieve public Voteview files, develop and run the analysis, compare implementations and prepare the figure. Deterministic programs calculate all counts. No language model supplied votes or imputed missing values.

<!-- page -->

## Acknowledgments

The author used OpenAI Codex (GPT-6, OpenAI) on December 15, 2026 to develop the formal argument, write Lean proofs, check sources and draft and revise the text. The author used Claude Fable 5.2 (Anthropic, via Claude Code) on the same date for critical reviews of the draft and analysis. I take full responsibility for the scientific content and affirm that the paper complies with the journal’s authorship policy.

## Competing interests

The author declares none.

## Financial support

This research received no specific funding.

## Data availability

The underlying roll calls, membership and votes are available from [Voteview](https://voteview.com/data). The [replication repository](https://github.com/todd866/senate-pair-records) includes the source digests, proofs, code, results and companion analysis.

## References

Ainsley, C., C. J. Carrubba, B. F. Crisp, B. Demirkaya, M. J. Gabel and D. Hadzic. 2020. Roll-Call Vote Selection: Implications for the Study of Legislative Politics. American Political Science Review 114, 691–706. [Article](https://doi.org/10.1017/S0003055420000192)

Andris, C., D. Lee, M. J. Hamilton, M. Martino, C. E. Gunning and J. A. Selden. 2015. The Rise of Partisanship and Super-Cooperators in the U.S. House of Representatives. PLOS ONE 10, e0123507. [Article](https://doi.org/10.1371/journal.pone.0123507)

Benson, A. R., R. Abebe, M. T. Schaub, A. Jadbabaie and J. Kleinberg. 2018. Simplicial closure and higher-order link prediction. Proceedings of the National Academy of Sciences 115(48), E11221–E11230. [Article](https://doi.org/10.1073/pnas.1800683115)

<!-- page -->

## References continued

Bresler, G., C. Guo, Y. Polyanskiy and A. Yao. 2025. Partial and Exact Recovery of a Random Hypergraph from its Graph Projection. Proceedings of Machine Learning Research 291, 534–593. [Article](https://proceedings.mlr.press/v291/bresler25a.html)

Dobra, A., S. E. Fienberg, A. Rinaldo and Y. Zhou. 2007. Confidentiality Protection and Utility for Contingency Table Data: Algorithms and Links to Statistical Theory. [Workshop paper, section 2](https://doku.iab.de/fdz/events/2007/Fienberg.pdf#page=3)

King, G. 1997. A Solution to the Ecological Inference Problem. Princeton, NJ, Princeton University Press. [Chapter 5](https://gking.harvard.edu/files/ei-book.pdf#page=105)

Lewis, J. B., K. Poole, H. Rosenthal, A. Boche, A. Rudkin and L. Sonnet. 2026. Voteview Congressional Roll-Call Votes Database. [Data and codebooks](https://voteview.com/data)

Neal, Z. 2014. The backbone of bipartite projections: Inferring relationships from co-authorship, co-sponsorship, co-attendance and other co-behaviors. Social Networks 39, 84–97. [Article](https://doi.org/10.1016/j.socnet.2014.06.001)

US Senate. 2019a. Motion to invoke cloture on the nomination of William Cooper, April 29. [Roll 78](https://www.senate.gov/legislative/LIS/roll_call_votes/vote1161/vote_116_1_00078.htm)

US Senate. 2019b. Confirmation of William Cooper, April 30. [Roll 79](https://www.senate.gov/legislative/LIS/roll_call_votes/vote1161/vote_116_1_00079.htm)
