"""All Senates in the fixed period. Keep raw files outside this directory."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
from math import comb
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

D=Path(__file__).resolve().parent
from vote_windows import GRID,read_files
from agenda_windows import FIELDS,compare,aggregate

ALL=range(80,117)
SENS=('congress','offset','first_roll','total_rolls','eligible','trios','blank','largest',
      'ambiguous','pooled','narrowed','resolved','witness','covered','random_sum',
      *('rotate_'+str(i) for i in range(16)))


def rows(root,n):
    rolls,_,digests=read_files(root,n)
    with (root/f'S{n:03}_rollcalls.csv').open(encoding='utf-8-sig',newline='') as f:
        labels=[r['bill_number'].strip() for r in sorted(csv.DictReader(f),key=lambda r:int(r['rollnumber']))]
    return rolls,labels,digests


def numeric(path):
    with path.open() as f:
        return [{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)]


def sensitivity(root,dest):
    with TemporaryDirectory() as tmp:
        code=Path(tmp)/'sensitivity'
        subprocess.run(['c++','-std=c++17','-O3',str(D/'roll_sensitivity.cpp'),'-o',str(code)],check=True)
        manifest={}
        with (dest/'sensitivity.csv').open('w',newline='') as out:
            w=csv.writer(out,lineterminator='\n')
            w.writerow(SENS)
            for n in ALL:
                rolls,labels,hashes=rows(root,n)
                manifest.update(hashes)
                inputs=[]
                info=[]
                for offset in (0,8,16,24):
                    for j in range(offset,len(rolls)-31,32):
                        block=rolls[j:j+32]
                        labels32=labels[j:j+32]
                        items=Counter(x or i for i,x in enumerate(labels32))
                        masks=[sum((row[i]==1)<<t for t,row in enumerate(block)) for i in block[0]
                               if all(row.get(i) in (1,6) for row in block)]
                        info.append((n,offset,j+1,len(rolls),len(masks),comb(len(masks),3),
                                     labels32.count(''),max(items.values())))
                        inputs.append(' '.join(map(str,[len(masks),*masks])))
                result=subprocess.check_output([code],input='\n'.join(inputs)+'\n',text=True)
                for head,line in zip(info,result.splitlines(),strict=True):
                    record=(*head,*map(int,line.split()))
                    assert len(record)==len(SENS)
                    w.writerow(record)
                out.flush()
                print('sensitivity',n,flush=True)
        (dest/'extension.sha256').write_text(''.join(f'{v}  {k}\n' for k,v in sorted(manifest.items())))


def agendas(root,dest):
    with (dest/'matched.csv').open('w',newline='') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow(FIELDS)
        for n in ALL:
            rolls,labels,_=rows(root,n)
            for j in range(0,len(rolls)-31,32):
                w.writerow((n,j+1,*compare(rolls[j:j+32],labels[j:j+32])))
                out.flush()
            print('agenda',n,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('inputs',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--only',choices=['agenda','sensitivity'])
    args=p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    if args.only!='agenda':
        sensitivity(args.inputs,args.out)
    if args.only!='sensitivity':
        agendas(args.inputs,args.out)
