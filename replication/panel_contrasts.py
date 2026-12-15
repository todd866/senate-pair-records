"""Exact interaction contrasts and held-out predictions for a complete product."""
from fractions import Fraction
from itertools import product
from math import prod


def levels(table):
    if not table:
        raise ValueError('empty table')
    n=len(next(iter(table)))
    if n<2 or any(len(k)!=n for k in table):
        raise ValueError('expected at least two common axes')
    axes=[tuple(dict.fromkeys(k[i] for k in table)) for i in range(n)]
    if prod(map(len,axes))!=len(table):
        raise ValueError('missing cells in product')
    return axes


def center(table):
    """Successively remove each coordinate mean, using exact rational weights."""
    axes=levels(table)
    values={k:Fraction(v) for k,v in table.items()}
    for i,axis in enumerate(axes):
        values={k:v-sum(values[k[:i]+(x,)+k[i+1:]] for x in axis)/len(axis)
                for k,v in values.items()}
    return values


def leave_one(others,target):
    """Inclusion-exclusion on the other corners, without reading the target value."""
    if target in others:
        raise ValueError('remove target before prediction')
    axes=levels({**others,target:None})
    if any(len(axis)<2 for axis in axes):
        raise ValueError('every axis needs a distinct alternative')
    estimate=Fraction()
    for key,value in others.items():
        # A given changed coordinate uses the uniform mean of its other levels.
        weight=prod(Fraction(-1,len(axis)-1) for axis,x,y in zip(axes,key,target) if x!=y)
        estimate-=weight*Fraction(value)
    return estimate


def assess(table):
    axes=levels(table)
    d=center(table)
    scale=prod(Fraction(len(axis)-1,len(axis)) for axis in axes)
    errors={}
    for key in product(*axes):
        other={x:y for x,y in table.items() if x!=key}
        errors[key]=Fraction(table[key])-leave_one(other,key)
        if errors[key]*scale!=d[key]:
            raise ArithmeticError('held-out error disagrees with projection')
    return d,errors


def corner_prediction(observed,n,m,down,across,total):
    """Collapse the two-axis leave-one calculation from unnormalized sums."""
    if min(n,m)<2:
        raise ValueError('both controls must have alternatives')
    column=down-observed
    row=across-observed
    interior=total-column-row-observed
    return (Fraction(column,n-1)+Fraction(row,m-1)-Fraction(interior,(n-1)*(m-1)))
