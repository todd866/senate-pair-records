"""Two-sided identification checks for a supplied binary history.

The complete history is an input here. Only the removal algorithm in
reconstruct.py is a decoder that takes the pair counts alone.
"""
import csv
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import sys

from reconstruct import peel
from senate_extension import ALL, numeric, rows

D = Path(__file__).resolve().parent


def alternative(words):
    """Find a four-row replacement, preserving every two-column table."""
    seen = defaultdict(list)
    for a, b in combinations(sorted(set(words)), 2):
        key = a ^ b
        for c, d in seen[key]:
            # The four rows XOR to zero. Every column is constant or balanced.
            active = (a | b | c | d) ^ (a & b & c & d)
            old = (a, b, c, d)
            new = tuple(w ^ active for w in old)
            if sorted(old) != sorted(new):
                return old, new
        seen[key].append((a, b))
    return None


def gram(words, m):
    columns = [(1 << len(words)) - 1]
    for j in range(m):
        columns.append(sum(((w >> j) & 1) << k for k, w in enumerate(words)))
    return [[(x & y).bit_count() for y in columns] for x in columns]


def integer_span(words, m):
    """Do the constant and voter columns generate Z^r on r distinct rows?

    Only unimodular integer column operations are used. At each step
    Euclidean division gives the gcd on the next row. A unit pivot lets
    us continue in the sublattice vanishing on all previous rows.
    """
    support = sorted(set(words))
    if len(support) > m + 1:
        return False
    cols = [[1]*len(support)] + [[(x >> i) & 1 for x in support] for i in range(m)]
    for j in range(len(support)):
        while True:
            choices = [i for i, v in enumerate(cols) if v[j]]
            if not choices:
                return False
            k = min(choices, key=lambda i: abs(cols[i][j]))
            pivot = cols.pop(k)
            a = pivot[j]
            if abs(a) != 1 and len(choices) == 1:
                return False
            for i, v in enumerate(cols):
                q = v[j] // a
                if q:
                    cols[i] = [x - q*y for x, y in zip(v, pivot)]
            if abs(a) == 1:
                break
            cols.append(pivot)
    return True


def classify(words, m):
    table = gram(words, m)
    recovered = peel(table)
    rest = list(words)
    for row in recovered:
        rest.remove(sum(v << i for i, v in enumerate(row[1:])))
    trade = alternative(words)
    lattice = integer_span(words, m)
    if trade:
        old, new = trade
        other = list(words)
        for w in old:
            other.remove(w)
        other.extend(new)
        assert Counter(words) != Counter(other)
        assert gram(other, m) == table
        assert not lattice and rest and not integer_span(rest, m)
        return 'ambiguous', len(recovered), int(lattice)
    if not rest:
        result = 'removal'
    elif lattice:
        result = 'integer'
    elif integer_span(rest, m):
        result = 'combined'
    else:
        result = 'open'
    return result, len(recovered), int(lattice)


def run(source, dest):
    with (dest/'certificates.csv').open('w', newline='') as stream:
        out = csv.writer(stream, lineterminator='\n')
        out.writerow(('congress','first_roll','eligible','distinct','result','removed','integer'))
        for n in ALL:
            data, _, digests = rows(source, n)
            for name, digest in digests.items():
                if f'{digest}  {name}' not in (D/'extension'/'extension.sha256').read_text().splitlines():
                    raise ValueError(f'Wrong source digest for {name}')
            for j in range(0, len(data)-31, 32):
                block = data[j:j+32]
                ids = [i for i in sorted(block[0]) if all(row.get(i) in (1,6) for row in block)]
                words = [sum((row[i]==1) << t for t,i in enumerate(ids)) for row in block]
                out.writerow((n,j+1,len(ids),len(set(words)),*classify(words,len(ids))))
            stream.flush()


def report(dest):
    baseline = [x for x in numeric(dest/'sensitivity.csv') if x['offset']==0]
    reconstruction = numeric(dest/'reconstruction.csv')
    with (dest/'certificates.csv').open() as stream:
        certs = list(csv.DictReader(stream))
    for x, y, z in zip(certs, baseline, reconstruction, strict=True):
        assert all(int(x[k]) == y[k] == z[k] for k in ('congress','first_roll','eligible'))
        assert int(x['removed']) == z['pooled_recovered']
        assert (x['result']=='removal') == (z['pooled_recovered']==32)
        x['pooled'] = y['pooled']
    for a,b in [(80,96),(97,106),(107,112),(113,116),(80,116)]:
        sample = [x for x in certs if a <= int(x['congress']) <= b and x['pooled']]
        c = Counter(x['result'] for x in sample)
        known = c['removal']+c['integer']+c['combined']
        assert known+c['open']+c['ambiguous']==len(sample)
        print(a,b,len(sample),dict(sorted(c.items())), 'unique at least',known,
              'at most',known+c['open'])


if __name__=='__main__':
    if len(sys.argv)==3:
        run(Path(sys.argv[1]),Path(sys.argv[2]))
    elif len(sys.argv)!=1:
        raise SystemExit('Use certificates.py [VOTEVIEW_DIRECTORY OUTPUT_DIRECTORY]')
    report(D/'extension' if len(sys.argv)==1 else Path(sys.argv[2]))
