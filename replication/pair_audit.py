"""Audit three-way assent from margins alone. Supply one or two seven-count panels."""
import argparse
from itertools import combinations


def audit(n,a,b,c,ab,ac,bc):
    if any(type(x) is not int or x<0 for x in (n,a,b,c,ab,ac,bc)):
        raise ValueError("expected nonnegative integer counts")
    odd={"111":0,"100":a-ab-ac,"010":b-ab-bc,"001":c-ac-bc}
    even={"000":n-a-b-c+ab+ac+bc,"110":ab,"101":ac,"011":bc}
    low,high=-min(odd.values()),min(even.values())
    if low>high:
        raise ValueError("no common binary history fits this panel")
    return (low,high),{k for k,x in odd.items() if x==-low},{k for k,x in even.items() if x==high}


def compare(x,y):
    (l,h),u,v=audit(*x)
    (r,s),w,z=audit(*y)
    pooled=audit(*(a+b for a,b in zip(x,y,strict=True)))[0]
    return {"separate":(l+r,h+s),"pooled":pooled,"common_odd":sorted(u&w),"common_even":sorted(v&z)}


def witness(panel,other):
    """Fourth member margins (d,ad,bd,cd). Assume common, jointly realizable tables."""
    (lo,hi),_,_=audit(*panel)
    n,a,b,c,ab,ac,bc=panel
    if len(other)!=4:
        raise ValueError("expected d ad bd cd")
    d,*overlap=other
    totals=(a,b,c)
    answers=set()
    for (i,j),pair in zip(combinations(range(3),2),(ab,ac,bc)):
        audit(n,totals[i],totals[j],d,pair,overlap[i],overlap[j])
        k=3-i-j
        if d==pair==overlap[i]==overlap[j]:
            answers.add(overlap[k])
        if n-d==pair==totals[i]-overlap[i]==totals[j]-overlap[j]:
            answers.add(totals[k]-overlap[k])
    if len(answers)>1 or any(t<lo or t>hi for t in answers):
        raise ValueError("inconsistent certificate")
    return next(iter(answers),None)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('panel',type=int,nargs=7,help="N a b c ab ac bc")
    g=p.add_mutually_exclusive_group()
    g.add_argument('--second',type=int,nargs=7,help="second panel in the same order")
    g.add_argument('--other',type=int,nargs=4,help="d ad bd cd in the same period")
    args=p.parse_args()
    print("local interval",audit(*args.panel)[0])
    if args.second:
        print(compare(args.panel,args.second))
    if args.other:
        print("fourth-member certificate",witness(args.panel,args.other))
