"""Reproduce all summary estimates from per-block integer sufficient statistics."""
import argparse
from collections import defaultdict
from fractions import Fraction as Q
from math import comb
from pathlib import Path
from statistics import mean, median
from senate_extension import ALL, GRID, numeric

D=Path(__file__).resolve().parent
NEW=sorted(set(ALL)-set(GRID)-{115})


def groups(rows):
    out=defaultdict(list)
    for r in rows:
        out[r['congress']].append(r)
    return out


def counts(rows,*names):
    return [sum(r[k] for r in rows) for k in names]


def values(r):
    vals=[r['rotate_0'],Q(r['random_sum'],comb(32,16)),
          Q(sum(r['rotate_'+str(j)] for j in range(16)),16)]
    if 'both_sum' in r:
        w,z=r['ways_whole'],r['ways_within']
        vals.extend([Q(r['whole_sum'],w),Q(r['within_sum'],z),Q(r['both_sum'],w*z)])
    return vals


def reductions(rows):
    base=sum(r['pooled'] for r in rows)
    if not base:
        raise ValueError('undefined percentage for zero pooled width')
    return [100*(1-Q(sum(col),base)) for col in zip(*[values(r) for r in rows],strict=True)]


def present(v):
    return ' '.join(f'{float(x):.4f}' for x in v)


def alternate_weights(groups):
    return [mean(v) for v in zip(*(reductions(g) for g in groups if any(r['pooled'] for r in g)),strict=True)]


def wins(groups,index):
    diff=[]
    for g in groups:
        if any(r['pooled'] for r in g):
            result=reductions(g)
            diff.append(result[0]-result[index])
    return (sum(x>0 for x in diff),diff.count(0),sum(x<0 for x in diff))


def detail(label,rows):
    totals=counts(rows,'trios','ambiguous','pooled','rotate_0','narrowed','resolved','witness','covered')
    t,a,p,w,_,_,_,_=totals
    d=reductions(rows)
    congresses=list(groups(rows).values())
    blocks=[[r] for r in rows]
    print(label,len(congresses),len(rows),*totals)
    print('width',present(d),'gaps per trio',present((d[0]-v)*p/100/t for v in d[1:]))
    print('equal Congress',present(alternate_weights(congresses)))
    print('equal positive-width block',present(alternate_weights(blocks)))
    print('wins/ties/losses C,B',[(wins(congresses,i),wins(blocks,i)) for i in range(1,len(d))])
    print('blank and largest median',*counts(rows,'blank'),median(r['largest'] for r in rows))
    print('eligible min median max',min(r['eligible'] for r in rows),median(r['eligible'] for r in rows),max(r['eligible'] for r in rows))
    if 'both_sum' in rows[0]:
        print('mobile',*counts(rows,'mobile_whole','mobile_within'))
        for key in ('whole','within','combined','jointly variable'):
            def size(r):
                a,b=r['ways_whole'],r['ways_within']
                return {'whole':a,'within':b,'combined':a*b,'jointly variable':min(a,b)}[key]
            active=[r for r in rows if size(r)>1]
            print(key,len(active),*counts(active,'pooled'),median(size(r) for r in rows),
                  max(size(r) for r in rows),present(reductions(active)))


def load(folder,partial=False):
    sens=numeric(folder/'sensitivity.csv')
    baseline=[x for x in sens if x['offset']==0]
    by_c=groups(baseline)
    assert sorted(by_c)==list(ALL)
    for n,g in by_c.items():
        assert [r['first_roll'] for r in g]==list(range(1,g[0]['total_rolls']-30,32))
    if not partial:
        control=numeric(folder/'matched.csv')
        for s,a in zip(baseline,control,strict=True):
            assert all(a[k]==s[k] for k in ('congress','first_roll','trios','ambiguous','pooled'))
            assert a['dated']==s['rotate_0']
            assert a['mobile_whole']+a['mobile_within']<=32
            assert all(0<=x<=s['pooled'] for x in values(a|s))
            s.update(a)
        assert [r for r in control if r['congress'] in GRID]==numeric(D/'agenda_windows.csv')
    return sens,baseline,by_c


def main(folder,partial=False):
    import csv
    sens,base,by_c=load(folder,partial)
    with (D/'vote_windows.csv').open() as file:
        for r in csv.DictReader(file):
            if r['frame']=='votes' and r['width']=='32':
                rows=by_c[int(r['congress'])]
                for k in ('pooled','trios','ambiguous','narrowed','resolved','dated','random_numerator'):
                    name={'dated':'rotate_0','random_numerator':'random_sum'}.get(k,k)
                    assert counts(rows,name)==[int(r[k])],k
    print('Columns chronological, unrestricted, circular, whole, within, combined')
    print('Totals: Congresses, blocks, eligible trios, ambiguous, pooled, dated, narrowed, resolved, certified trios, certified width')
    print('rolls',sum(g[0]['total_rolls'] for g in by_c.values()))
    for label,group in [('all',ALL),('explored grid',GRID),('new',NEW),('no 104',set(ALL)-{104})]:
        detail(label,[r for r in base if r['congress'] in group])
    for offset in (0,8,16,24):
        sub=[r for r in sens if r['offset']==offset]
        print('offset',offset,len(sub),present(reductions(sub)[:3]))
    for n,g in by_c.items():
        print('Congress',n,len(g),*counts(g,'trios','pooled','blank'),present(reductions(g)))
    positive=[r for r in base if r['pooled']]
    ranks=[sum(r['rotate_'+str(j)]<r['rotate_0'] for j in range(16)) for r in positive]
    print('rotations strictly better, best (incl ties), median, worst (incl ties)',
          ranks.count(0),median(ranks),
          sum(r['rotate_0']==max(r['rotate_'+str(j)] for j in range(16)) for r in positive))
    if not partial:
        r=next(r for r in base if r['congress']==84 and r['first_roll']==97)
        print('84 block starting 97',r['pooled'],r['rotate_0'],r['within_sum'],r['ways_within'],float(values(r)[4]))
        gaps=[]
        for n in ALL:
            d=reductions([r for r in base if r['congress']!=n])
            gaps.append(float(d[0]-d[-1]))
        print('leave one Congress out',min(gaps),max(gaps))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    p.add_argument('--partial',action='store_true')
    args=p.parse_args()
    main(args.directory,args.partial)
