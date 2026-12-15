"""Build the scalable figure from the block-level results."""
from pathlib import Path
import sys
from xml.sax.saxutils import escape

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent/'replication'))
from network_report import groups, network

data = groups(network(D.parent/'replication'/'extension'))
assert list(data) == list(range(80,117))
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="674" viewBox="0 0 1040 674">',
       '<title>Local uncertainty and full recovery in the US Senate, 1947–2020</title>',
       '<rect width="1040" height="674" fill="#f8f6ef"/>']


def label(x,y,s,size=17,bold=False,align="start",color="#193947"):
    svg.append(f'<text x="{x}" y="{y}" font-family="Helvetica,Arial,sans-serif" fill="{color}" '
               f'font-size="{size}" font-weight="{700 if bold else 400}" text-anchor="{align}">{escape(s)}</text>')


label(44,44,'US SENATE     /     1947–2020',16,True)
label(995,44,'37 Congresses    ·    32 rolls per block',16,False,'end')
for panel,(title,step) in enumerate([
        ('Average number of unresolved thresholds for a trio',0.5),
        ('Blocks fully recovered by forced removal (%)',25)]):
    base=274+panel*272
    label(44,base-177,title,23,True)
    for j in range(5):
        y=base-38*j
        label(83,y+5,f'{step*j:g}',15,False,'end')
        svg.append(f'<path d="M96 {y}H997" stroke="#bdc9c8"/>')
    for n,g in data.items():
        valid=[r for r in g if r['pooled']]
        v=(sum(r['pooled'] for r in g)/sum(r['trios'] for r in g) if not panel
           else 100*sum(r['pooled_ok'] for r in valid)/len(valid))
        h=38*v/step
        x=108+(n-80)*24.35
        fill='#b34724' if n>=113 else '#245569'
        svg.append(f'<rect x="{x-8:.2f}" y="{base-h:.2f}" width="16" height="{h:.2f}" fill="{fill}"/>')
        if n%4==0:
            label(x,base+24,str(n),15,False,'middle')
label(545,602,'Congress',17,True,'middle')
label(44,646,'Source  /  Voteview. The lower panel uses blocks with at least one locally ambiguous trio.',15)
label(995,646,'113th–116th',15,True,'end','#b34724')
(D/'figure-1.svg').write_text('\n'.join(svg+['</svg>','']))
