"""EIM1 R02. Python 3.10+ standard. Sans connexion réseau ni tirage aléatoire."""
from pathlib import Path
from collections import Counter
from itertools import product
from math import comb, prod
from fractions import Fraction
import json, sys

BASE = json.loads(Path(__file__).with_name('base.json').read_text(encoding='utf-8'))
ROWS = BASE['observations']
assert len(ROWS) == len(set(r['domain'] for r in ROWS)) == 36
assert Counter(r['id'][:2] for r in ROWS) == dict(FR=12, EN=12, ES=12)
assert [sum(r[k] for r in ROWS) for k in 'AFIC'] == [30,18,0,0]
assert sum(r['A']*r['F'] for r in ROWS) == 12
CELLS = list(product((0,1), repeat=3))
N = 10

def counts(rows):
    return Counter(tuple(r[k] for k in 'AFI') for r in rows)

def events(a,f,i):
    return {'H1_F_sup_I': f>i, 'H2_A_sup_F': a>f, 'H3_ecart_au_moins_3': f-i>=3,
            'H4_ordre_strict': a>f>i, 'H5_aucun_I': i==0}

def rising(a,n,scale):
    return prod(a+scale*j for j in range(n))

def forecast(rows, divisor):
    # Dirichlet sur les huit configurations (A,F,I), 1/4 par cellule.
    # Les pseudo-effectifs sont convertis en entiers pour un calcul exact.
    scale = 4*divisor
    observed = counts(rows)
    alpha = [divisor + 4*observed[c] for c in CELLS]
    total = rising(sum(alpha),N,scale)
    # Convolution des huit cellules avec coefficient multinomial.
    state = Counter({(0,0,0,0):1})
    for (a,f,i), aj in zip(CELLS,alpha):
        nxt = Counter()
        for (m,x,y,z),mass in state.items():
            for n in range(N-m+1):
                nxt[m+n,x+n*a,y+n*f,z+n*i] += mass*comb(m+n,n)*rising(aj,n,scale)
        state = nxt
    joint = {(x,y,z):w for (m,x,y,z),w in state.items() if m==N}
    assert sum(joint.values())==total
    summary = {}
    for key in events(0,0,0):
        w = sum(v for abc,v in joint.items() if events(*abc)[key])
        summary[key] = w/total
    for j,key in enumerate(['A','F','I','F-I','A-F']):
        pmf = Counter()
        for (a,f,i),v in joint.items():
            pmf[(a,f,i,f-i,a-f)[j]] += v
        if j<3:
            u = scale + 4*sum(r[key] for r in rows)
            # Contrôle indépendant par la loi bêta-binomiale marginale de R01.
            for k in range(N+1):
                assert pmf[k] == comb(N,k)*rising(u,k,scale)*rising(sum(alpha)-u,N-k,scale)
        def quant(q):
            return next(k for k in sorted(pmf) if 100*sum(v for l,v in pmf.items() if l<=k)>=q*total)
        summary[key]={'moyenne':sum(k*v for k,v in pmf.items())/total,
                      'q05_mediane_q95':[quant(q) for q in (5,50,95)],
                      'loi':{str(k):v/total for k,v in sorted(pmf.items())}}
    return summary, joint, total

def run():
    full,joint,total = forecast(ROWS,1)
    assert Fraction(sum(v for (a,f,i),v in joint.items() if not i),total)==Fraction(37,47)
    out = {'principal':full, 'poids_quart':forecast(ROWS,4)[0]}
    for lang in ('FR','EN','ES'):
        out['sans_'+lang] = forecast([r for r in ROWS if not r['id'].startswith(lang)],1)[0]
    return out

if __name__=='__main__':
    out = run()
    if len(sys.argv)==1:
        print(json.dumps(out,ensure_ascii=False,indent=2))
    else:
        if len(sys.argv)!=4 or not all(s.isdigit() and int(s)<=10 for s in sys.argv[1:]):
            raise SystemExit('Usage après validation du lot complet de 10 titres : python3 prevision.py A F I (trois comptes de 0 à 10)')
        a,f,i=map(int,sys.argv[1:])
        res={}
        for k,ok in events(a,f,i).items():
            prob=out['principal'][k]
            res[k]=dict(observe=ok,probabilite=prob,brier=(prob-int(ok))**2)
        print(json.dumps({'A':a,'F':f,'I':i,'ecart_F_I':f-i,'ecart_A_F':a-f,'tests':res},indent=2))
