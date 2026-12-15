"""Independent check using incidence matrices, pair margins and direct hypergeometric sums."""
import csv
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import comb, prod
from pathlib import Path
import sys

import numpy as np


@lru_cache(None)
def minimum(counts):
    if not counts[0]:
        return 0
    rest = 32-sum(counts)
    return sum(min(pick)*comb(rest,16-sum(pick))*prod(comb(n,i) for i,n in zip(pick,counts))
               for pick in product(*(range(1, v+1) for v in counts))
               if 0 <= 16-sum(pick) <= rest)


def bounds(m, i, j, k):
    # m is a row by senator matrix of binary votes.
    d = m.T @ m
    a,b,c = d[i,i], d[j,j], d[k,k]
    x,y,z = d[i,j], d[i,k], d[j,k]
    lo = np.maximum.reduce((x+y-a,x+z-b,y+z-c,np.zeros_like(x)))
    hi = np.minimum.reduce((x,y,z,len(m)+x+y+z-a-b-c))
    return hi-lo


def count(m):
    n = m.shape[1]
    i,j,k = np.where(np.triu(np.ones((n,n),bool),1)[:,:,None] &
                     np.triu(np.ones((n,n),bool),1)[None,:,:])
    whole = bounds(m,i,j,k)
    fine = bounds(m[:16],i,j,k)+bounds(m[16:],i,j,k)
    alt = bounds(m[::2],i,j,k)+bounds(m[1::2],i,j,k)
    assert (whole >= fine).all() and (whole >= alt).all()
    mask = whole > 0
    i,j,k = i[mask],j[mask],k[mask]
    # Reconstruct the joint counts from margins and a single triple product.
    d = m.T @ m
    a,b,c = d[i,i],d[j,j],d[k,k]
    x,y,z = d[i,j],d[i,k],d[j,k]
    t = (m[:,i]*m[:,j]*m[:,k]).sum(axis=0)
    even = (32-a-b-c+x+y+z-t,x-t,y-t,z-t)
    odd = (a-x-y+t,b-x-z+t,c-y-z+t,t)
    total = 0
    for parts in (even,odd):
        keys = (np.sort(np.stack(parts),axis=0)*np.array([[1],[33],[1089],[35937]])).sum(axis=0)
        values, mult = np.unique(keys,return_counts=True)
        for key, freq in zip(values.tolist(),mult.tolist()):
            total += 2*freq*minimum(tuple((key//33**j)%33 for j in range(4)))
    return [len(whole),mask.sum(),(whole>fine).sum(),((fine==0)&mask).sum(),
            whole.sum(),fine.sum(),alt.sum(),total]


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def main(root):
    manifest = Path(__file__).with_name("vote_windows.sha256").read_text().splitlines()
    assert len(manifest) == 30
    for line in manifest:
        digest, name = line.split()
        assert sha256((root / name).read_bytes()).hexdigest() == digest, name
    expected = records(Path(__file__).with_name("vote_windows.csv"))
    for row in expected:
        if row["width"] != "32":
            continue
        n = int(row["congress"])
        def data(name):
            return records(root/f"S{n:03d}_{name}.csv")
        # Use all position IDs except US presidential entries, checked against roster.
        senators = sorted({r["icpsr"] for r in data("members") if r["chamber"] == "Senate"})
        index = {member: i for i,member in enumerate(senators)}
        agenda = list(data("rollcalls"))
        m = np.full((len(agenda),len(index)), -1, dtype=np.int32)
        for r in data("votes"):
            if r["icpsr"] not in index:
                assert r["icpsr"].startswith("999")
                continue
            m[int(r["rollnumber"])-1,index[r["icpsr"]]] = {"1":1,"6":0}.get(r["cast_code"],-1)
        if row["frame"] == "last":
            seen, keep = set(), []
            for r in reversed(sorted(agenda,key=lambda r:int(r["rollnumber"]))):
                if not r["bill_number"] or r["bill_number"] not in seen:
                    keep.append(int(r["rollnumber"])-1)
                    seen.add(r["bill_number"])
            m=m[keep[::-1]]
        assert len(m)==int(row["rolls"])
        if n == 116 and row["frame"] == "votes":
            votes = m[64:96,[index[i] for i in ("39310","40702","21743","41305")]]
            contested = [j for j,(a,b,c,d) in enumerate(votes,65) if a == b == 1 and c != d]
            assert contested == [78,79]
            assert (votes[:,2]!=votes[:,3]).sum()==8
            witness = m[64:96,index["41101"]]
            assert any(r["icpsr"]=="41101" and "BLUMENTHAL" in r["bioname"] for r in data("members"))
            assert np.array_equal(witness,votes[:,0]*votes[:,2])
            assert witness.sum()==11 and witness @ votes[:,1]==9
            assert (m[64:96,:]==witness[:,None]).all(axis=0).sum()==5
            assert [(r["date"],r["bill_number"]) for r in sorted(agenda,key=lambda r:int(r["rollnumber"]))
                    if int(r["rollnumber"]) in contested] == [("2019-04-29","PN75"),("2019-04-30","PN75")]
            for third, first, total in [("21743",2,9), ("41305",4,11)]:
                committee = m[64:96,[index[i] for i in ("39310","40702",third)]]
                assert (committee >= 0).all()
                assert np.array_equal(committee.T @ committee, np.full((3,3),11)+2*np.eye(3))
                assert int(committee.prod(axis=1).sum()) == total
                assert int((1-committee).prod(axis=1).sum()) == 26-total
                for half, answer in [(committee[:16],first),(committee[16:],7)]:
                    assert bounds(half,0,1,2)==0
                    assert int(half.prod(axis=1).sum()) == answer
        sums = [0]*8
        for start in range(0,len(m)-31,32):
            chunk = m[start:start+32]
            a = count(chunk[:,(chunk>=0).all(axis=0)])
            sums = [s+int(v) for s,v in zip(sums,a)]
        for name,value in zip(("trios","ambiguous","narrowed","resolved","pooled","dated",
                              "alternate","random_numerator"),sums):
            assert int(row[name]) == value,(n,row["frame"],name,row[name],value)
        print(n,row["frame"],"OK",sums[0],flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
