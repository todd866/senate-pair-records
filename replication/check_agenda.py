"""Cross-check the dated totals, identify fixed blocks and report exact comparisons."""
from collections import Counter
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from math import comb,prod
from pathlib import Path
import sys

D=Path(__file__).resolve().parent
from agenda_windows import aggregate
from panel_contrasts import corner_prediction


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def menus(labels):
    """Literal choices of early positions using names instead of cell counts."""
    early=tuple(labels[:16])
    sizes=Counter(labels)
    strata=[]
    for k in sorted(set(sizes.values())):
        full=[]
        for key in sorted(x for x in sizes if sizes[x]==k):
            positions=tuple(i for i,x in enumerate(labels) if x==key)
            quota=early.count(key)
            if quota not in (0,k):
                strata.append(('within',quota,tuple((i,) for i in positions)))
            else:
                full.append(positions)
        quota=sum(row[0]<16 for row in full)
        if full:
            strata.append(('whole',quota,full))
    return strata


def direct(strata,records,mode):
    options=[]
    for axis,k,items in strata:
        if mode==axis or mode=='both':
            options.append(combinations(items,k))
        else:
            options.append([tuple(x for x in items if x[0]<16)])
    result=0
    for selected in product(*options):
        first={i for group in selected for x in group for i in x}
        assert len(first)==16
        for half in (first,set(range(32))-first):
            masks=[sum(line[i] << i for i in half) for line in records]
            for a,b,c in combinations(masks,3):
                x,y,z=[(i&j).bit_count() for i,j in ((a,b),(a,c),(b,c))]
                l,m,n=a.bit_count(),b.bit_count(),c.bit_count()
                result+=min(x,y,z,16+x+y+z-l-m-n)-max(0,x+y-l,x+z-m,y+z-n)
    return result


def main(root):
    for line in (D/'extension'/'extension.sha256').read_text().splitlines():
        digest,name=line.split()
        assert sha256((root/name).read_bytes()).hexdigest()==digest
    blocks=[{k:int(v) for k,v in r.items()} for r in read(D/'extension'/'matched.csv')]
    checked=0
    for n in range(80,117):
        total=len(read(root/f'S{n:03}_rollcalls.csv'))
        group=[r for r in blocks if r['congress']==n]
        assert [r['first_roll'] for r in group]==list(range(1,total-30,32))
        labels={int(r['rollnumber']):r['bill_number'].strip() or '#'+r['rollnumber']
                for r in read(root/f'S{n:03}_rollcalls.csv')}
        roster={r['icpsr'].removesuffix('.0') for r in read(root/f'S{n:03}_members.csv') if r['chamber']=='Senate'}
        votes={(int(r['rollnumber']),r['icpsr'].removesuffix('.0')):r['cast_code']=='1'
               for r in read(root/f'S{n:03}_votes.csv') if r['cast_code'] in ('1','6')}
        for row in group:
            rolls=range(row['first_roll'],row['first_roll']+32)
            design=menus([labels[i] for i in rolls])
            if n==84 and rolls.start==97:
                assert [sum(labels[i]=='S3183' for i in half) for half in (rolls[:16],rolls[16:])]==[13,15]
            for axis in ('whole','within'):
                groups=[(k,v) for kind,k,v in design if kind==axis and 0<k<len(v)]
                assert prod(comb(len(v),k) for k,v in groups)==row['ways_'+axis]
                assert sum(sum(map(len,v)) for k,v in groups)==row['mobile_'+axis]
            records=[[votes[i,p] for i in rolls] for p in roster if all((i,p) in votes for i in rolls)]
            assert comb(len(records),3)==row['trios']
            w,z=row['ways_whole'],row['ways_within']
            if w*z*max(row['trios'],1)<=1000000:
                for mode in ('whole','within','both'):
                    assert direct(design,records,mode)==row[mode+'_sum'],(n,mode,row)
                checked+=1
            if min(w,z)>1:
                d=row['dated']
                p=corner_prediction(d,w,z,row['whole_sum'],row['within_sum'],row['both_sum'])
                _,_,a,b,c=aggregate([row])
                assert (d-p)*Fraction((w-1)*(z-1),w*z)==d-a-b+c
        report(n,group)
    print('direct enumeration of three controls',checked,'blocks')
    report('all',blocks)
    for key in ('whole','within','both','either'):
        if key=='both':
            sample=[r for r in blocks if min(r['ways_whole'],r['ways_within'])>1]
        elif key=='either':
            sample=[r for r in blocks if max(r['ways_whole'],r['ways_within'])>1]
        else:
            sample=[r for r in blocks if r['ways_'+key]>1]
        report(key,sample)


def report(name,rows):
    base,d,a,b,c=aggregate(rows)
    print(name,len(rows),base,*[f'{100*float(1-Fraction(v,base)):.4f}' for v in (d,a,b,c)],
          'interaction pp (width)',f'{100*float((d-a-b+c)/base):.4f}',flush=True)


if __name__=='__main__':
    main(Path(sys.argv[1]))
