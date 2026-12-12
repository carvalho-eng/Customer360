"""Recria o painel com o ZIP original da UCI e os limites do Natural Earth."""
import json,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score,brier_score_loss,average_precision_score
from plotly.offline import get_plotlyjs
root=Path(__file__).resolve().parent
out=root/'resultados'
out.mkdir(exist_ok=True)
from urllib.request import urlretrieve
from hashlib import sha256
fonte = root/'dados/online-retail.zip'
if not fonte.exists():
    fonte.parent.mkdir(exist_ok=True)
    urlretrieve('https://archive.ics.uci.edu/static/public/352/online+retail.zip', fonte)
if sha256(fonte.read_bytes()).hexdigest() != 'f5385cbb54bbebf7196389109c6b0621faab0c304e3702548165e71c84aede8b':
    raise ValueError('O arquivo da UCI difere da base validada. Verifique a versão antes de prosseguir.')
with zipfile.ZipFile(fonte) as z:
    base=pd.read_excel(z.open('Online Retail.xlsx'),engine='calamine')
d=base.loc[base.CustomerID.notna() & ~base.InvoiceNo.astype(str).str.upper().str.startswith('C') & (base.Quantity>0) & (base.UnitPrice>0)].copy()
d['valor']=d.Quantity*d.UnitPrice
p=d.groupby(['CustomerID','InvoiceNo'],as_index=False).agg(dia=('InvoiceDate','min'),valor=('valor','sum'),pais=('Country','first'))
assert len(p)==18532 and p.CustomerID.nunique()==4338 and round(p.valor.sum(),2)==8911407.90
p['id']=pd.factorize(p.CustomerID)[0]+1
p['dia']=p.dia.dt.normalize()
p=p.sort_values('dia')
def snapshot(data):
    t=pd.Timestamp(data)
    janela=p[p.dia.between(t-pd.Timedelta(days=180),t,inclusive='left')]
    X=janela.groupby('id').agg(ultima=('dia','max'),primeira=('dia','min'),pedidos=('valor','size'),bruto=('valor','sum'),dias=('dia','nunique'))
    X['recencia']=(t-X.pop('ultima')).dt.days
    X['tempo']=(t-X.pop('primeira')).dt.days
    if t+pd.Timedelta(days=90)>pd.Timestamp('2011-12-09'): return X,None
    futuro=p[p.dia.between(t,t+pd.Timedelta(days=90),inclusive='left')]
    return X,X.index.isin(futuro.id).astype(int)
def treinar(x,y):
    return make_pipeline(StandardScaler(),LogisticRegression(max_iter=1500)).fit(np.log1p(x),y)
x,y=snapshot('2011-06-01')
xt,yt=snapshot('2011-09-01')
m=treinar(x,y)
prob=m.predict_proba(np.log1p(xt))[:,1]
base_prob=np.full(len(yt),y.mean())
stats=dict(treino=len(x),teste=len(xt),taxa=yt.mean(),auc=roc_auc_score(yt,prob),
    ap=average_precision_score(yt,prob),brier=brier_score_loss(yt,prob),referencia=brier_score_loss(yt,base_prob))
print(stats)
valid=pd.DataFrame({'estimativa':prob,'real':yt})
grupos=valid.groupby(pd.qcut(valid.estimativa.rank(method='first'),5,labels=False)).agg(clientes=('real','size'),previsto=('estimativa','mean'),observado=('real','mean'))
print(grupos)
grupos.to_csv(out/'validacao.csv',index=False)
(out/'metricas.json').write_text(json.dumps(stats,indent=2))
# Após medir o desempenho em setembro, ajustamos nos dois cortes completos.
final=treinar(pd.concat([x,xt]),np.r_[y,yt])
xf,_=snapshot('2011-12-10')
scores={str(i):round(v,5) for i,v in zip(xf.index,final.predict_proba(np.log1p(xf))[:,1])}
print('Com estimativa:',len(scores))
pais=dict(zip('United Kingdom|France|Australia|Netherlands|Germany|Norway|EIRE|Switzerland|Spain|Poland|Portugal|Italy|Belgium|Lithuania|Japan|Iceland|Channel Islands|Denmark|Cyprus|Sweden|Austria|Israel|Finland|Bahrain|Greece|Hong Kong|Singapore|Lebanon|United Arab Emirates|Saudi Arabia|Czech Republic|Canada|Unspecified|Brazil|USA|European Community|Malta|RSA'.split('|'),'Reino Unido|França|Austrália|Países Baixos|Alemanha|Noruega|Irlanda|Suíça|Espanha|Polônia|Portugal|Itália|Bélgica|Lituânia|Japão|Islândia|Ilhas do Canal|Dinamarca|Chipre|Suécia|Áustria|Israel|Finlândia|Bahrein|Grécia|Hong Kong|Singapura|Líbano|Emirados Árabes Unidos|Arábia Saudita|Tchéquia|Canadá|Não informado|Brasil|Estados Unidos|Comunidade Europeia|Malta|África do Sul'.split('|')))
locs=sorted(p.pais.unique())
coords={'United Kingdom':[-2,54],'France':[2,46],'Australia':[134,-25],'Netherlands':[5,52],'Germany':[10,51],'Norway':[10,62],'EIRE':[-8,53],'Switzerland':[8,47],'Spain':[-4,40],'Poland':[19,52],'Portugal':[-8,39],'Italy':[12,42],'Belgium':[4,50.6],'Lithuania':[24,55],'Japan':[138,37],'Iceland':[-19,65],'Channel Islands':[-2.3,49.4],'Denmark':[10,56],'Cyprus':[33,35],'Sweden':[16,61],'Austria':[14,48],'Israel':[35,31],'Finland':[26,64],'Bahrain':[50,26],'Greece':[22,39],'Hong Kong':[114,22],'Singapore':[104,1],'Lebanon':[36,34],'United Arab Emirates':[54,24],'Saudi Arabia':[45,24],'Czech Republic':[15,50],'Canada':[-106,57],'Brazil':[-51,-12],'USA':[-100,39],'Malta':[14,36],'RSA':[25,-29]}
orders=[[int(i),(t-pd.Timestamp('2010-12-01')).days,round(v,5),locs.index(a)] for i,t,v,a in p[['id','dia','valor','pais']].itertuples(index=False)]
geo=json.loads((root/'assets/mundo.json').read_text())
paths=[]
for f in geo['features']:
    g=f['geometry']
    polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    for poly in polys:
        paths.append('M'+' '.join(f'{(x+180)*3:.1f},{(87-y)*3:.1f}' for x,y in poly[0])+'Z')
payload=dict(p=orders,n=[pais[k] for k in locs],xy=[coords.get(k) for k in locs],scores=scores,stats=stats,groups=grupos.values.tolist(),map=''.join(paths))
html=(root/'assets/painel.html').read_text().replace('/*PAYLOAD*/',json.dumps(payload,separators=(',',':'))).replace('/*PLOTLY*/',get_plotlyjs())
(root/'Customer360.html').write_text(html,encoding='utf-8')
