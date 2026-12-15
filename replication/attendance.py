"""Relax full attendance. Compare each trio on its own common rolls."""
from fractions import Fraction
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import subprocess
import sys
from senate_extension import ALL,D,numeric,rows


def run(root,dest):
    with TemporaryDirectory() as tmp, (dest/'attendance.csv').open('w',newline='') as out:
        program=Path(tmp)/'attendance'
        subprocess.run(['c++','-std=c++17','-O3',str(D/'attendance.cpp'),'-o',str(program)],check=True)
        writer=csv.writer(out,lineterminator='\n')
        writer.writerow(('congress','first_roll','common','early','trios','pooled','dated','random_sum'))
        for n in ALL:
            rolls,_,_=rows(root,n)
            inputs=[]
            for j in range(0,len(rolls)-31,32):
                block=rolls[j:j+32]
                masks=[]
                for p in set().union(*block):
                    mask=sum((r.get(p) in (1,6))<<t for t,r in enumerate(block))
                    if mask.bit_count()>=30:
                        masks.extend([sum((r.get(p)==1)<<t for t,r in enumerate(block)),mask])
                inputs.append(' '.join(map(str,[len(masks)//2,*masks])))
            raw=subprocess.check_output([program],input='\n'.join(inputs)+'\n',text=True)
            for j,line in zip(range(1,len(rolls)-30,32),raw.splitlines(),strict=True):
                data=list(map(int,line.split()))
                assert len(data)%6==0
                for i in range(0,len(data),6):
                    writer.writerow((n,j,*data[i:i+6]))


def report(dest):
    data=numeric(dest/'attendance.csv')
    orig=[r for r in numeric(dest/'sensitivity.csv') if r['offset']==0 and r['trios']]
    complete=[r for r in data if r['common']==32]
    for a,b in zip(orig,complete,strict=True):
        assert a['rotate_0']==b['dated']
        assert all(a[k]==b[k] for k in ('congress','first_roll','trios','pooled','random_sum'))
    for lo,hi in [(32,32),(30,31),(30,32)]:
        sample=[r for r in data if lo<=r['common']<=hi]
        t,p,d=[sum(r[k] for r in sample) for k in ('trios','pooled','dated')]
        e=sum(Fraction(r['random_sum'],comb(r['common'],r['early'])) for r in sample)
        print('attendance',lo,hi,t,p,d,*[f'{100*float(1-Fraction(x,p)):.4f}' for x in (d,e)])


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
    report(Path(sys.argv[2]))
