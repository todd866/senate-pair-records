"""Match the whole distribution of distances from the observed split in each block."""
from collections import Counter
from fractions import Fraction as Q
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import subprocess
import sys
from senate_extension import ALL,D,numeric,rows
from agenda_windows import strata

def moves(labels):
    # Each stratum has k original early bundles among m. Exchange j in each direction.
    law=Counter({0:1})
    for group in strata(labels):
        for k,items in group:
            m=len(items)
            size=items[0].bit_count()
            assert all(i.bit_count()==size for i in items)
            after=Counter()
            for j in range(min(k,m-k)+1):
                ways=comb(k,j)*comb(m-k,j)
                for i,num in law.items():
                    after[i+size*j]+=ways*num
            law=after
    return [law[i] for i in range(17)]

def run(root,dest):
    with TemporaryDirectory() as tmp, (dest/'displacement.csv').open('w',newline='') as out:
        exe=Path(tmp)/'displacement'
        subprocess.run(['c++','-std=c++17','-O3',str(D/'displacement.cpp'),'-o',str(exe)],check=True)
        writer=csv.writer(out,lineterminator='\n')
        writer.writerow(['congress','first_roll']+[f'{tag}_{i}' for tag in ('choices','width') for i in range(17)])
        for n in ALL:
            rolls,labels,_=rows(root,n)
            inputs=[]
            for j in range(0,len(rolls)-31,32):
                block=rolls[j:j+32]
                masks=[sum((row[i]==1)<<t for t,row in enumerate(block)) for i in block[0]
                       if all(row.get(i) in (1,6) for row in block)]
                inputs.append(' '.join(map(str,[len(masks),*masks])))
            raw=subprocess.check_output([exe],input='\n'.join(inputs)+'\n',text=True)
            for j,line in zip(range(0,len(rolls)-31,32),raw.splitlines(),strict=True):
                writer.writerow([n,j+1,*moves(labels[j:j+32]),*map(int,line.split())])
            out.flush()

def enrich(dest,base):
    for r,x in zip(base,numeric(dest/'displacement.csv'),strict=True):
        assert (x['congress'],x['first_roll'])==(r['congress'],r['first_roll'])
        law=[x[f'choices_{s}'] for s in range(17)]
        sums=[x[f'width_{s}'] for s in range(17)]
        assert law[0]==1 and sum(law)==r['ways_whole']*r['ways_within']
        assert sums==sums[::-1] and sums[0]==r['dated'] and sum(sums)==r['random_sum']
        r['distance']=Q(sum(2*s*w for s,w in enumerate(law)),sum(law))
        r['blind']=sum(Q(w*sums[s],comb(16,s)**2) for s,w in enumerate(law))/sum(law)
        assert 0<=r['blind']<=r['pooled']


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
