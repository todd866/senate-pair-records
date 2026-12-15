"""Run in the extracted replication directory. Pass an existing Voteview directory or --download."""
import argparse
import csv
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

D = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    if not __debug__:
        raise RuntimeError('Run without -O')
    parser.add_argument('--reuse-matched',action='store_true',help='use supplied agenda sums for expensive blocks')
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--tables', action='store_true',help='report from packaged aggregates only')
    group.add_argument('--inputs', type=Path)
    group.add_argument('--download', action='store_true')
    args = parser.parse_args()
    if args.tables:
        from extension_report import main as report
        from attendance import report as attendance
        report(D/'extension')
        from certificates import report as certify
        certify(D/'extension')
        from network_report import main as network
        network(D/'extension')
        from network_sensitivity import report as sensitivity
        sensitivity(D/'extension')
        attendance(D/'extension')
        return
    source = args.inputs.resolve() if args.inputs else D/'voteview'
    if args.download:
        source.mkdir(exist_ok=True)
    manifest=(D/'extension'/'extension.sha256').read_text().splitlines()
    assert len(manifest)==111
    for row in manifest:
        digest,name = row.split()
        file = source/name
        if args.download and not file.exists():
            kind = name.split('_')[1][:-4]
            url = f'https://voteview.com/static/data/out/{kind}/{name}'
            data = subprocess.check_output(['curl','-fsSL',url])
            if sha256(data).hexdigest() != digest:
                raise ValueError(f'Source version changed at {url}')
            with file.open('xb') as out:
                out.write(data)
        if sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Unexpected SHA-256 for {name}')
    print('All input digests match.',flush=True)
    def run(*args):
        subprocess.run([sys.executable,*args],cwd=D,check=True)
    run('-m','unittest','discover','-s','.','-p','test_*.py')
    run('pair_audit.py',*'32 13 13 13 11 11 11 --other 11 11 9 11'.split())
    with TemporaryDirectory() as scratch:
        out = Path(scratch)/'reproduced.csv'
        run('vote_windows.py',source,out)
        for ext in ('.csv','.sha256'):
            if out.with_suffix(ext).read_bytes() != (D/('vote_windows'+ext)).read_bytes():
                raise ValueError('Aggregate or manifest mismatch')
        folder=Path(scratch)/'extension'
        flags=['--only','sensitivity'] if args.reuse_matched else []
        run('senate_extension.py',source,folder,*flags)
        run('attendance.py',source,folder)
        run('displacement.py',source,folder)
        run('reconstruct.py',source,folder)
        run('network_sensitivity.py',source,folder)
        run('certificates.py',source,folder)
        for name in ('certificates.csv','network_sensitivity.csv','displacement.csv','reconstruction.csv','sensitivity.csv','extension.sha256','attendance.csv','matched.csv'):
            if args.reuse_matched and name=='matched.csv':
                continue
            if (folder/name).read_bytes()!=(D/'extension'/name).read_bytes():
                raise ValueError('Mismatch in '+name)
    run('check_vote_windows.py',source)
    run('check_agenda.py',source)
    run('extension_report.py',D/'extension')
    run('network_report.py',D/'extension')
    run('-c',"from network_sensitivity import report; from pathlib import Path; report(Path('extension'))")
    with (D/'vote_windows.csv').open() as f:
        records=list(csv.DictReader(f))
    for frame,size in [('votes',32),('votes',16),('votes',64),('last',32)]:
        rows=[{k:int(v) for k,v in r.items() if k!='frame'} for r in records
              if r['frame']==frame and int(r['width'])==size]
        assert [r['congress'] for r in rows] == list(range(80,117,4))
        def results(data):
            total=sum(r['pooled'] for r in data)
            random=sum(Fraction(r['random_numerator'],r['random_denominator']) for r in data)
            values=[sum(r['dated'] for r in data),random,sum(r['alternate'] for r in data)]
            return [100*(1-Fraction(v,total)) for v in values]
        a,b,c=results(rows)
        wins=sum(results([r])[0]>results([r])[1] for r in rows)
        print(frame,size,'chronological, random, alternating, wins, delta (pp)',
              *(f'{float(v):.3f}' for v in (a,b,c)),wins,f'{float(a-b):.3f}')
        if frame=='votes' and size==32:
            for k in ('rolls','blocks','trios','ambiguous','narrowed','resolved','pooled','dated'):
                print(k,sum(r[k] for r in rows))
            for r in rows:
                print('Exploratory grid',r['congress'],*(f'{float(v):.2f}' for v in results([r])[:2]))
    print('Checks passed.', 'Used supplied matched sums with tractable-block verification.' if args.reuse_matched else 'Rebuilt all aggregates.')


if __name__ == '__main__':
    main()
