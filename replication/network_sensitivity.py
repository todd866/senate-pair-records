"""Recovery diagnostic at alternative vote counts and block origins."""
from pathlib import Path
from statistics import mean,median
import csv
import sys
from reconstruct import trial
from senate_extension import ALL,rows,numeric


def run(root,dest):
    with (dest/'network_sensitivity.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(('congress','length','offset','first_roll','eligible','patterns','recovered'))
        for n in ALL:
            data,_,_=rows(root,n)
            for length,offset in [(16,0),(32,0),(32,8),(32,16),(32,24),(64,0)]:
                for j in range(offset,len(data)-length+1,length):
                    block=data[j:j+length]
                    ids=[i for i in sorted(block[0]) if all(row.get(i) in (1,6) for row in block)]
                    masks=[sum((row[i]==1)<<t for t,row in enumerate(block)) for i in ids]
                    patterns=len({tuple(row[i] for i in ids) for row in block})
                    out.writerow((n,length,offset,j+1,len(ids),patterns,trial(masks,length)))
            f.flush()


def report(dest):
    data=numeric(dest/'network_sensitivity.csv')
    main=[r for r in data if r['length']==32 and not r['offset']]
    for a,b in zip(main,numeric(dest/'reconstruction.csv'),strict=True):
        assert all(a[k]==b[k] for k in ('congress','first_roll','eligible'))
        assert a['recovered']==b['pooled_recovered']
    for size,offset in [(16,0),(32,0),(32,8),(32,16),(32,24),(64,0)]:
        g=[r for r in data if r['length']==size and r['offset']==offset and r['eligible']>=3]
        print('size offset eligible blocks recovered',size,offset,len(g),sum(r['recovered']==size for r in g))
    for lo,hi in [(80,116),(80,96),(97,106),(107,112),(113,116)]:
        for success in (False,True):
            g=[r for r in main if lo<=r['congress']<=hi and r['eligible']>=3 and (r['recovered']==32)==success]
            print('era,complete,n,median members,median unique patterns',lo,hi,success,len(g),
                  median(r['eligible'] for r in g),median(r['patterns'] for r in g))

    from collections import defaultdict
    from network_report import network
    from fractions import Fraction
    panels=network(dest)
    for x,y in zip(panels,main,strict=True):
        x['patterns']=y['patterns']
    for width in (1,3,5,10):
        cells=defaultdict(lambda:[[],[]])
        for r in panels:
            if r['pooled'] and r['congress']>=97:
                key=(r['eligible']//width,r['patterns']//width)
                cells[key][int(r['congress']>=113)].append(r)
        common=[(a,b) for a,b in cells.values() if a and b]
        n=sum(len(b) for a,b in common)
        def standardized(f):
            return [round(float(sum(len(b)*mean(map(f,pair[k])) for pair in common
                                    for b in [pair[1]])/n),5) for k in (0,1)]
        print('bin size, cells, earlier, later, recovery and per-trio width',width,len(common),
              sum(len(a) for a,b in common),n,standardized(lambda r:r['pooled_ok']),
              standardized(lambda r:Fraction(r['pooled'],r['trios'])))

if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
    if (Path(sys.argv[2])/'matched.csv').exists():
        report(Path(sys.argv[2]))
