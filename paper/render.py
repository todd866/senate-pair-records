"""Render the public working paper from manuscript.md."""
from pathlib import Path
import re
import sys
from xml.sax.saxutils import escape

from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle

D = Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'replication'))
doc = (D/'manuscript.md').read_text().strip().replace('![Local uncertainty and network recovery](figure-1.svg)','[[chart]]')
title = doc.splitlines()[0][2:]
pages = doc.split('<!-- page -->')
assert len(doc.split('\n\n## Abstract\n\n')[1].split('\n\n')[0].split()) <= 120
assert len(doc.split()) <= 4000
pdf = Canvas(str(D / 'senate-pair-records.pdf'), pagesize=(612,792), invariant=1)
pdf.setAuthor('Ian Todd')
pdf.setTitle(title)
left, width = 68,476

def table(block,top):
    rows = [[z.strip() for z in line.strip('|').split('|')]
            for line in block.splitlines() if not line.startswith('|---')]
    widths = [58,163,59,196] if len(rows[0])==4 else [134,85,90,94,73]
    t = Table(rows,colWidths=widths,rowHeights=22)
    t.setStyle(TableStyle([
        ('FONTNAME',(0,0),(-1,-1),'Times-Roman'),
        ('FONTNAME',(0,0),(-1,0),'Times-Bold'),
        ('FONTSIZE',(0,0),(-1,-1),12),
        ('ALIGN',(1 if len(widths)==5 else 0,0),(-1,-1),'RIGHT' if len(widths)==5 else 'LEFT'),
        ('LINEABOVE',(0,0),(-1,0),0.85,'black'),
        ('LINEBELOW',(0,0),(-1,0),0.45,'black'),
        ('LINEBELOW',(0,-1),(-1,-1),0.85,'black'),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE')
    ]))
    _,height=t.wrap(width,690)
    t.drawOn(pdf,left,top-height)
    return top-height-8

def chart(top):
    from network_report import network,groups
    data=groups(network(D.parent/'replication'/'extension'))
    assert len(data)==37
    for k,(label,step) in enumerate([('Unresolved thresholds per trio-block',0.5),
                                     ('Blocks fully recovered from pooled pair tables (%)',25)]):
        bottom=top-180-209*k
        x0=left+38
        pdf.setFillGray(0)
        pdf.setFont('Times-Bold',12)
        pdf.drawString(left, bottom+165,label)
        pdf.setFont('Times-Roman',12)
        for j in range(5):
            y=bottom+37*j
            pdf.setStrokeGray(.8 if j else .3)
            pdf.line(x0-5,y,left+width-3,y)
            pdf.drawRightString(x0-11,y-4,f'{step*j:g}')
        for n,g in data.items():
            x=x0+(n-80)*11.75
            valid=[r for r in g if r['pooled']]
            height=(sum(r['pooled'] for r in g)/sum(r['trios'] for r in g) if k==0 else
                    100*sum(r['pooled_ok'] for r in valid)/len(valid))
            y=bottom+37*height/step
            pdf.setFillGray(.15 if n>=113 else .42)
            pdf.rect(x-3.5,bottom,7,y-bottom,fill=1,stroke=0)
            pdf.setFillGray(0)
            if n%4==0:
                pdf.drawCentredString(x,bottom-16,str(n))
    pdf.drawCentredString(left+width/2,top-426,'Congress')
    return top-439

for number,body in enumerate(pages,1):
    y=739
    pdf.setFont('Times-Roman',12)
    pdf.drawString(left,759,'Working paper  /  December 2026')
    pdf.drawRightString(left+width,759,str(number))
    for block in body.strip().split('\n\n'):
        if block.startswith('|'):
            y=table(block,y-3)
            continue
        if block.startswith('[[chart]]'):
            y=chart(y)
            continue
        size,lead,gap,face=12,24,7,'Times-Roman'
        if block.startswith('# '):
            size,lead,gap,face=18,24,13,'Times-Bold'
        elif block.startswith('##'):
            size,lead,gap,face=14,20,6,'Times-Bold'
        elif block.startswith(('Table ','Figure ')):
            lead,gap=15,14
        elif number==1 and block.startswith(('Ian Todd','Sydney Medical','Corresponding','ORCID')):
            gap=0
        s=escape(block.lstrip('# ').strip()).replace('2^(n−1)','2<super>n−1</super>')
        s=re.sub(r'\[(.*?)\]\((.*?)\)',r'<link href="\2"><u>\1</u></link>',s)
        p=Paragraph(s,ParagraphStyle('text',fontName=face,fontSize=size,leading=lead))
        _,h=p.wrap(width,690)
        y-=h
        p.drawOn(pdf,left,y)
        y-=gap
    print(number,y)
    assert y>=39,(number,y)
    pdf.showPage()
pdf.save()
