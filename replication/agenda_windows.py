"""Exact matched agenda comparisons on the same complete Senate trio-blocks."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from math import comb, prod
from pathlib import Path

from vote_windows import GRID, cells, read_files, span, split_span

FIELDS = ('congress','first_roll','trios','ambiguous','pooled','dated',
          'mobile_whole','mobile_within','ways_whole','ways_within',
          'whole_sum','within_sum','both_sum')


def strata(keys):
    """Independent choices of a fixed number of bundles in each stratum.

    Bundles are disjoint masks. A label crossing the midpoint contributes
    a within-label choice of individual rolls. Other labels compete for
    early slots against whole items of identical size. Empty labels are
    distinct singleton items. Scope is one block throughout.
    """
    if not keys or len(keys) % 2:
        raise ValueError('positive even block size required')
    early = (1 << (len(keys)//2))-1
    grouped = defaultdict(int)
    for i,key in enumerate(keys):
        grouped[key or i] |= 1 << i
    sizes = defaultdict(list)
    within = []
    for mask in grouped.values():
        taken = (mask & early).bit_count()
        if 0 < taken < mask.bit_count():
            within.append((taken,tuple(1 << j for j in range(len(keys)) if mask >> j & 1)))
        else:
            sizes[mask.bit_count()].append(mask)
    whole = []
    for group in sizes.values():
        k = sum(bool(mask & early) for mask in group)
        if 0 < k < len(group):
            whole.append((k,tuple(group)))
    return tuple(whole),tuple(within)


def mobile(groups):
    return sum(m for _,masks in groups for m in masks)


def ways(groups):
    return prod(comb(len(masks),k) for k,masks in groups)


# Four counts occupy four six-bit digits. In blocks of at most 32
# decisions no addition carries or componentwise subtraction borrows.
def encode(side,mask):
    return sum((cell & mask).bit_count() << (6*j) for j,cell in enumerate(side))


def low(x):
    return min(x & 63,(x >> 6) & 63,(x >> 12) & 63,x >> 18)


@lru_cache(8192)
def choices(k,items):
    """Exact multiplicities of first-half codes for k of these labeled items."""
    layers = [Counter({0:1})]+[Counter() for _ in range(k)]
    for i,x in enumerate(items):
        for j in range(min(i+1,k),0,-1):
            for count,weight in layers[j-1].items():
                layers[j][count+x] += weight
    return tuple(layers[k].items())


@lru_cache(16384)
def distribution(signature):
    out = ((0,1),)
    for k,items in signature:
        mixed = Counter()
        for x,a in out:
            for y,b in choices(k,items):
                mixed[x+y] += a*b
        out = tuple(mixed.items())
    return out


def signature(groups,side):
    return tuple(sorted((k,tuple(sorted(encode(side,m) for m in masks))) for k,masks in groups))


@lru_cache(65536)
def minimum_sums(total,fixed,first,second,left,right):
    """Sums over each margin through the observed split and over the full product."""
    a,b=distribution(left),distribution(right)
    def width(x):
        return low(x)+low(total-x)
    u=sum(i*width(fixed+x+second) for x,i in a)
    v=sum(j*width(fixed+first+y) for y,j in b)
    both=sum(i*j*width(fixed+x+y) for x,i in a for y,j in b)
    return u,v,both


def compare(rows,keys):
    n = len(rows)
    if n != len(keys) or n > 32:
        raise ValueError('one label per roll and at most 32 rolls required')
    whole,within = strata(keys)
    a,b=mobile(whole),mobile(within)
    full,early=(1 << n)-1,(1 << (n//2))-1
    fixed=early & ~(a|b)
    votes=Counter(sum((row[i]==1) << j for j,row in enumerate(rows))
                  for i in rows[0] if all(row.get(i) in (1,6) for row in rows))
    trios=comb(sum(votes.values()),3)
    ambiguous=pooled=dated=0
    sums=[0,0,0]
    for trio in combinations(votes,3):
        parts=cells(*trio,full)
        counts=tuple(map(int.bit_count,parts))
        w=span(counts)
        if not w:
            continue
        mult=prod(votes[x] for x in trio)
        ambiguous+=mult
        pooled+=mult*w
        dated+=mult*split_span(parts,counts,early)
        for start in (0,4):
            side=parts[start:start+4]
            # A missing pooled pattern forces zero on both sides of every split.
            if not all(side):
                continue
            numerators=minimum_sums(encode(side,full),encode(side,fixed),
                                    encode(side,early&a),encode(side,early&b),
                                    signature(whole,side),signature(within,side))
            for j,value in enumerate(numerators):
                sums[j]+=mult*value
    return (trios,ambiguous,pooled,dated,a.bit_count(),b.bit_count(),
            ways(whole),ways(within),*sums)


def aggregate(blocks):
    """A uniform choice within each block, then sum across blocks."""
    sums=[sum(r[k] for r in blocks) for k in ('pooled','dated')]
    sums.extend(sum(Fraction(r[key+'_sum'],prod(r['ways_'+j] for j in axes)) for r in blocks)
                for key,axes in [('whole',['whole']),('within',['within']),('both',['whole','within'])])
    return sums


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('out',type=Path)
    args=p.parse_args()
    all_blocks=[]
    with args.out.open('w',newline='') as out:
        writer=csv.DictWriter(out,fieldnames=FIELDS,lineterminator='\n')
        writer.writeheader()
        for n in GRID:
            rolls,_,_=read_files(args.source,n)
            with (args.source/f'S{n:03d}_rollcalls.csv').open(encoding='utf-8-sig',newline='') as file:
                labels=[r['bill_number'].strip() for r in sorted(csv.DictReader(file),
                                                                 key=lambda r:int(r['rollnumber']))]
            blocks=[]
            for j in range(0,len(rolls)-31,32):
                row=dict(zip(FIELDS,(n,j+1,*compare(rolls[j:j+32],labels[j:j+32])),strict=True))
                writer.writerow(row)
                blocks.append(row)
            out.flush()
            all_blocks.extend(blocks)
            base,*vals=aggregate(blocks)
            print(n,base,*[round(100*(1-float(v)/base),4) for v in vals],flush=True)
    base,*vals=aggregate(all_blocks)
    print('Total',base,*[round(100*(1-float(v)/base),4) for v in vals])


if __name__=='__main__':
    main()
