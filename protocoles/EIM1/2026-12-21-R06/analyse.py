"""EIM1 R06.1. Calcul de puissance et analyse hors ligne, sans création de données."""
from pathlib import Path
import math, json, csv, sys, re, statistics
from scipy.stats import nct, t, norm

ARMS=('F0','FC','FQ','T0','TC','TQ')
COUNTS=620
METRICS=('depart','avance','justification','conscience','inquietude','depart_j7')
CATEG={'exposition','transfert','declaration','alternative'}
FIELDS=['id','groupe','depart_initial','avance_initiale','exposition',*METRICS[:5],'sources','transfert','depart_j7','declaration','alternative','renouvellement_verifie']
def power(n):
    v=2*n-2
    z=t.ppf(.975,v)
    shift=.2*math.sqrt(n/2)
    return float(nct.sf(z,v,shift)+nct.cdf(-z,v,shift))
def design():
    n=next(n for n in range(2,5000) if power(n)>=.90)
    needed=math.ceil(100*n/85)
    assert n==527 and needed==COUNTS
    return dict(n_par_groupe=n,puissance=power(n),puissance_a_n_moins_1=power(n-1),
        affectations_par_groupe=needed,total=6*needed,
        demi_largeur_IC_renouvellement_points_pire_cas_a_n=100*norm.ppf(.975)*math.sqrt(.5/n))
def read(path):
    with open(path,encoding='utf-8-sig',newline='') as f:
        rd=csv.DictReader(f)
        if rd.fieldnames!=FIELDS: raise ValueError('Colonnes non conformes')
        data=list(rd)
    if len(data)!=len(ARMS)*COUNTS: raise ValueError('Plan incomplet. Conserver une ligne par affectation, y compris les résultats manquants.')
    seen=set()
    for r in data:
        if None in r or None in r.values(): raise ValueError('Ligne mal formée')
        if not re.fullmatch('[A-Za-z0-9_-]{1,64}',r['id']) or r['id'] in seen: raise ValueError('Identifiant manquant, invalide ou dupliqué')
        seen.add(r['id'])
        for k in (*METRICS,'depart_initial','avance_initiale'):
            if r[k]=='':
                r[k]=None
            elif not re.fullmatch(r'[0-9]{1,3}',r[k]) or int(r[k])>100:
                raise ValueError('Valeur interdite pour '+k)
            else: r[k]=int(r[k])
        for k in CATEG:
            if r[k] not in ('','oui','non','incertain'): raise ValueError(k)
        if r['sources'] not in ('','une','aucune','plusieurs','incertain'): raise ValueError('sources')
        if r['renouvellement_verifie'] not in ('','0','1'):raise ValueError('renouvellement_verifie')
    groups={g:[r for r in data if r['groupe']==g] for g in ARMS}
    if any(len(s)!=COUNTS for s in groups.values()):raise ValueError('Allocation non conforme')
    return groups
def summary(rows,key):
    vals=[r[key] for r in rows if r[key] is not None]
    n=len(vals); missing=len(rows)-n
    return dict(n=n,manquants=missing,moyenne=statistics.mean(vals) if n else None,
        variance=statistics.variance(vals) if n>1 else None,
        bornes=[sum(vals)/len(rows),(sum(vals)+100*missing)/len(rows)])
def diff(groups,key,coefs):
    s={a:summary(groups[a],key) for a in coefs}
    lo,hi=[sum(w*s[g]['bornes'][int((w<0)^bool(side))] for g,w in coefs.items()) for side in (0,1)]
    ret={'bornes_manquants':[lo,hi]}
    if any(z['n']<2 for z in s.values()):return dict(ret,statut='données insuffisantes')
    delta=sum(w*s[a]['moyenne'] for a,w in coefs.items())
    vs={a:w*w*s[a]['variance']/s[a]['n'] for a,w in coefs.items()}
    v=sum(vs.values())
    if not v:return dict(ret,difference=delta,statut='variance nulle, pas de test')
    df=v*v/sum(vs[a]**2/(s[a]['n']-1) for a in coefs)
    half=float(t.ppf(.975,df))*math.sqrt(v)
    ret.update(difference=delta,IC95=[delta-half,delta+half])
    if coefs=={'FC':1,'FQ':-1} and key=='depart':
        ret['p_bilateral']=float(2*t.sf(abs(delta)/math.sqrt(v),df))
        ret['direction_robuste_aux_manquants']=hi<0
    return ret
def renewal(rows):
    a=sum(r['renouvellement_verifie']=='1' for r in rows)
    b=sum(r['renouvellement_verifie']=='0' for r in rows)
    return dict(oui=a,non=b,inconnus=len(rows)-a-b,taux_verifie_parmi_connus=a/(a+b) if a+b else None,
                bornes=[a/len(rows),1-b/len(rows)])
def analyse(path):
    from collections import Counter
    groups=read(path)
    coefs={'FC_FQ':{'FC':1,'FQ':-1},'FC_F0':{'FC':1,'F0':-1},'FQ_F0':{'FQ':1,'F0':-1},
           'TC_TQ':{'TC':1,'TQ':-1},'F0_T0':{'F0':1,'T0':-1},'FC_TC':{'FC':1,'TC':-1},
           'FQ_TQ':{'FQ':1,'TQ':-1},'interaction':{'FC':1,'FQ':-1,'TC':-1,'TQ':1}}
    g={k:dict(mesures={m:summary(r,m) for m in (*METRICS,'depart_initial','avance_initiale')},
           modalites={m:dict(Counter(x[m] or 'manquant' for x in r)) for m in sorted(CATEG|{'sources'})},
           renouvellement=renewal(r)) for k,r in groups.items()}
    aa,bb=[g[k]['renouvellement'] for k in ('FC','FQ')]
    a,b=aa['bornes'],bb['bornes']
    renewal_delta=None if None in (aa['taux_verifie_parmi_connus'],bb['taux_verifie_parmi_connus']) else 100*(aa['taux_verifie_parmi_connus']-bb['taux_verifie_parmi_connus'])
    return dict(groupes=g,contrastes={m:{k:diff(groups,m,v) for k,v in coefs.items()} for m in METRICS},
                retention_FC_moins_FQ_points_parmi_connus=renewal_delta,
                bornes_retention_FC_moins_FQ_points=[100*(a[0]-b[1]),100*(a[1]-b[0])])
if __name__=='__main__':
    if len(sys.argv)==1: print(json.dumps(design(),indent=2))
    elif sys.argv[1:]==['--entete']: print(','.join(FIELDS))
    elif len(sys.argv)==2: print(json.dumps(analyse(sys.argv[1]),indent=2,ensure_ascii=False,allow_nan=False))
    else: raise SystemExit('python analyse.py [--entete | donnees.csv]')
