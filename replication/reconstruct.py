"""Reconstruct the multiset of complete roll patterns from two-way margins alone."""
import csv
from pathlib import Path
import sys
from senate_extension import ALL,rows


def peel(gram):
    """Include the constant-one column first. Pair counts are ordinary integers."""
    n=gram[0][0]
    # Index both polarities of every column, including the constant.
    g=[]
    for i,row in enumerate(gram):
        yes=[c for j,x in enumerate(row) for c in (x,row[0]-x)]
        g.append(yes)
        g.append([c for j,x in enumerate(row) for c in (gram[0][j]-x,n-gram[0][j]-row[0]+x)])
    size=len(g)
    recovered=[]
    full=(1<<(size//2))-1
    while g[0][0]:
        # A literal implies a column value if their opposite overlap vanishes.
        forced=[sum(1<<j for j in range(size//2) if not row[2*j] or not row[2*j+1]) for row in g]
        active=sorted((i for i in range(size) if g[i][i]),key=lambda i:-forced[i].bit_count())
        seed=next(((a,b) for k,a in enumerate(active) for b in active[k:]
                   if g[a][b] and (forced[a]|forced[b])==full),None)
        if seed is None:
            break
        a,b=seed
        count=g[a][b]
        word=tuple(int(not g[a][2*j+1] or not g[b][2*j+1]) for j in range(size//2))
        assert word[0]==1
        recovered.extend([word]*count)
        support=[2*i+1-x for i,x in enumerate(word)]
        for i in support:
            for j in support:
                g[i][j]-=count
                assert g[i][j]>=0
    return recovered


def trial(masks,n):
    col=[(1<<n)-1,*masks]
    gram=[[(a&b).bit_count() for b in col] for a in col]
    answer=peel(gram)
    actual=[tuple((a>>k)&1 for a in col) for k in range(n)]
    for x in answer:
        actual.remove(x)
    return len(answer)


def run(root,dest):
    with (dest/'reconstruction.csv').open('w',newline='') as stream:
        out=csv.writer(stream,lineterminator='\n')
        out.writerow(('congress','first_roll','eligible','pooled_recovered','early','late','odd','even'))
        for n in ALL:
            data,_,_=rows(root,n)
            for j in range(0,len(data)-31,32):
                block=data[j:j+32]
                masks=[sum((row[i]==1)<<t for t,row in enumerate(block)) for i in sorted(block[0])
                       if all(row.get(i) in (1,6) for row in block)]
                out.writerow((n,j+1,len(masks),trial(masks,32),trial([x&65535 for x in masks],16),
                              trial([x>>16 for x in masks],16),
                              *[trial([sum(((x>>(2*k+s))&1)<<k for k in range(16)) for x in masks],16)
                                for s in (0,1)]))
            stream.flush()


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
