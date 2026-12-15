"""Network recovery, displacement controls and exposure by Congress."""
from statistics import mean
import sys
from pathlib import Path
from extension_report import load,values,reductions,ALL,NEW,GRID,present,Q,numeric,groups
from displacement import enrich


def network(dest):
    _,rows,_=load(dest)
    enrich(dest,rows)
    for r,z in zip(rows,numeric(dest/'reconstruction.csv'),strict=True):
        assert all(z[k]==r[k] for k in ('congress','first_roll','eligible'))
        r.update(z)
        r['pooled_ok']=int(z['pooled_recovered']==32)
        r['chron_ok']=int(z['early']+z['late']==32)
        r['alternate_ok']=int(z['odd']+z['even']==32)
    return rows


def report(name,rows):
    g=[r for r in rows if r['pooled']]
    p=sum(r['pooled'] for r in g)
    blind=sum(r['blind'] for r in g)
    reduction=100*(1-blind/p)
    agenda=sum(values(r)[-1] for r in g)
    ok=[sum(r[k] for r in g) for k in ('pooled_ok','chron_ok','alternate_ok')]
    both=sum(r['chron_ok']*r['alternate_ok'] for r in g)
    print(name,len(g),*ok,both,'per trio',round(p/sum(r['trios'] for r in rows),4),
          'avg moved',round(float(mean(r['distance'] for r in rows)),4),
          'agenda blind gap',present([100*(1-agenda/p),reduction,100*(blind-agenda)/p]),
          'wins',sum(r['blind']>values(r)[-1] for r in g),
          'ties',sum(r['blind']==values(r)[-1] for r in g))


def main(dest):
    rows=network(dest)
    print('Positive-width blocks, recovered pooled, chronological, alternating, both split methods')
    report('all',rows)
    for name,ns in [('grid',GRID),('new',NEW),('early',range(80,97)),('middle',range(97,107)),
                    ('later',range(107,113)),('recent',range(113,117)),('exclude 97',set(ALL)-{97})]:
        report(name,[r for r in rows if r['congress'] in ns])
    for n,g in groups(rows).items():
        report(n,g)
    for lo,hi in [(1,2),(2,101),(101,10001),(10001,1000000),(1000000,601080391)]:
        report('ways '+str(lo),[r for r in rows if lo<=r['ways_whole']*r['ways_within']<hi])
    for k in ('pooled_ok','chron_ok','alternate_ok'):
        print(k,'ambiguous trios in fully recovered blocks',sum(r['ambiguous']*r[k] for r in rows))
    print('agenda beats blind in Congresses',sum(sum(r['blind']-values(r)[-1] for r in g)>0 for g in groups(rows).values()))
    print('direct enumeration width',sum(r['pooled'] for r in rows if r['ways_whole']*r['ways_within']*max(1,r['trios'])<=1000000))
    print('97 share of chronological lead over agenda',
          float(sum(values(r)[-1]-r['dated'] for r in rows if r['congress']==97)/sum(values(r)[-1]-r['dated'] for r in rows)))


if __name__=='__main__':
    main(Path(sys.argv[1]))
