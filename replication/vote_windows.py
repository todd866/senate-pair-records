"""Exact archival uncertainty for US Senate trios. Standard library, Python 3.10+."""
import argparse
from collections import Counter
import csv
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path

GRID = tuple(range(80, 117, 4))
FIELDS = ("congress", "frame", "width", "rolls", "blocks", "nonempty", "trios",
          "ambiguous", "narrowed", "resolved", "pooled", "dated", "alternate",
          "random_numerator", "random_denominator")


def member_id(text):
    """The 114th Senate votes CSV serializes integer IDs with a .0 suffix."""
    clean = text.removesuffix('.0')
    if not clean.isdecimal():
        raise ValueError(f'invalid member ID {text!r}')
    return int(clean)


def read_files(root, n):
    files = {}
    hashes = {}
    for kind in ("votes", "members", "rollcalls"):
        path = root / f"S{n:03d}_{kind}.csv"
        hashes[path.name] = sha256(path.read_bytes()).hexdigest()
        with path.open(encoding="utf-8-sig", newline="") as stream:
            files[kind] = list(csv.DictReader(stream))
        if {int(x["congress"]) for x in files[kind]} != {n}:
            raise ValueError(f"wrong Congress in {path}")
    roster = {member_id(x["icpsr"]) for x in files["members"] if x["chamber"] == "Senate"}
    rolls, bills = {}, {}
    for row in files["rollcalls"]:
        j = int(row["rollnumber"])
        if row["chamber"] != "Senate" or j in rolls:
            raise ValueError(f"bad roll {j}")
        rolls[j] = {}
        bills[j] = row["bill_number"].strip()
    if sorted(rolls) != list(range(1, len(rolls)+1)):
        raise ValueError("incomplete roll numbers")
    for row in files["votes"]:
        i, j = member_id(row["icpsr"]), int(row["rollnumber"])
        if i not in roster or row["chamber"] != "Senate":
            continue
        if i in rolls[j]:
            raise ValueError(f"duplicate Senator {n} {i} {j}")
        rolls[j][i] = int(row["cast_code"])
    if not all(rolls.values()):
        raise ValueError("roll with no recorded members")
    last = {}
    for j in sorted(rolls):
        last[bills[j] or j] = j
    return [rolls[j] for j in sorted(rolls)], [rolls[j] for j in sorted(last.values())], hashes


@lru_cache(None)
def minimum_sum(counts, half):
    """Sum of a parity class's minimum over every choice of half the votes."""
    other = 2*half - sum(counts)
    total = 0
    for level in range(1, min(min(counts), half//4) + 1):
        # Coefficient of z^half in (1+z)^other times four truncated binomials.
        poly = [1]
        for n in counts:
            nxt = [0] * (min(half, len(poly)-1+n)+1)
            for k in range(level, min(n, half)+1):
                weight = comb(n, k)
                for i in range(min(len(poly), half-k+1)):
                    nxt[i+k] += weight*poly[i]
            poly = nxt
        total += sum(value*comb(other, half-k) for k, value in enumerate(poly))
    return total


def cells(a, b, c, full):
    # First four outcomes have even parity and the last four odd parity.
    return (full & ~(a | b | c), a & b & ~c, a & c & ~b, b & c & ~a,
            a & ~(b | c), b & ~(a | c), c & ~(a | b), a & b & c)


def span(counts):
    return min(counts[:4])+min(counts[4:])


def split_span(parts, totals, mask):
    first = tuple((x & mask).bit_count() for x in parts)
    return span(first) + span(tuple(y-x for x, y in zip(first, totals)))


def block(rows):
    n = len(rows)
    if not n or n % 2:
        raise ValueError("even positive block size required")
    h = n//2
    full = (1 << n)-1
    early = (1 << h)-1
    alternate = full//3
    votes = Counter(sum((row[i] == 1) << j for j, row in enumerate(rows))
                    for i in rows[0] if all(row.get(i) in (1, 6) for row in rows))
    trios = comb(sum(votes.values()), 3)
    ambiguous = narrowed = resolved = pooled = dated = alt = expectation = 0
    # Two identical histories force at least one empty cell in each parity class.
    # Such trios contribute zero but stay in the denominator.
    for a, b, c in combinations(votes, 3):
        parts = cells(a, b, c, full)
        totals = tuple(map(int.bit_count, parts))
        width = span(totals)
        if not width:
            continue
        factor = votes[a]*votes[b]*votes[c]
        fine = split_span(parts, totals, early)
        ambiguous += factor
        narrowed += factor*(fine < width)
        resolved += factor*(fine == 0)
        pooled += factor*width
        dated += factor*fine
        alt += factor*split_span(parts, totals, alternate)
        expectation += 2*factor*sum(minimum_sum(tuple(sorted(side)), h)
                                    for side in (totals[:4], totals[4:]))
    return trios, ambiguous, narrowed, resolved, pooled, dated, alt, expectation


def summarize(n, frame, width, rolls):
    if width < 2 or width % 2:
        raise ValueError("even positive width required")
    blocks = [block(rolls[j:j+width]) for j in range(0, len(rolls)-width+1, width)]
    totals = [sum(b[i] for b in blocks) for i in range(8)]
    return (n, frame, width, len(rolls), len(blocks), sum(b[0] > 0 for b in blocks),
            *totals, comb(width, width//2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    manifest = {}
    with args.out.open("w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(FIELDS)
        for n in GRID:
            rolls, last, hashes = read_files(args.source, n)
            manifest.update(hashes)
            for frame, size, rows in (("votes",32,rolls), ("last",32,last),
                                      ("votes",16,rolls), ("votes",64,rolls)):
                result = summarize(n, frame, size, rows)
                print(*result, flush=True)
                writer.writerow(result)
                out.flush()
    args.out.with_suffix(".sha256").write_text("".join(
        f"{v}  {k}\n" for k, v in sorted(manifest.items())))


if __name__ == "__main__":
    main()
