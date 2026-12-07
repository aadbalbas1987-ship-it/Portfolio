import argparse,json,sqlite3
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('base',type=Path);args=p.parse_args()
base=args.base.resolve()
root=Path(__file__).resolve().parent
sql=(root/'queries.sql').read_text().split(';')
with sqlite3.connect(base.as_uri()+'?mode=ro',uri=True) as db:
    m=db.execute(sql[0]).fetchall()
    c=db.execute(sql[1]).fetchall()
    bruto,bajas,neto,n=db.execute(sql[2]).fetchone()
assert len(m)==6 and len(c)==5 and bruto-bajas==neto and c[0]==('France',3069751)
def fmt(x,dec=0):
    return f'{x:,.{dec}f}'.replace(',','_').replace('.',',').replace('_','.')
def chart(kind,title,labels,values,unit):
    return dict(kind=kind,title=title,labels=labels,values=values,unit=unit)
d=dict(eyebrow='01 / INTELIGENCIA COMERCIAL',title='Ventas con contexto',
       subtitle='Ventas netas y cancelaciones | comercio electrónico británico',
       source='UCI Online Retail · datos históricos públicos · GBP',
       kpis=[['Ventas netas','GBP '+fmt(neto/100,2),'Todo el período observado'],
             ['Cancelaciones',fmt(bajas/bruto*100,2)+' %','Sobre ventas brutas, por importe'],
             ['Facturas con venta',fmt(n),'Identificadores distintos']],
       charts=[chart('line','Ventas netas, meses completos',['Jun','Jul','Ago','Sep','Oct','Nov'],[round(v/1e8,3) for _,v in m],'millones de GBP · 2011'),
               chart('bar','Fuera del Reino Unido · noviembre',[{'France':'Francia','EIRE':'Irlanda','Germany':'Alemania','Netherlands':'Países Bajos','Spain':'España'}.get(k,k) for k,_ in c],
                     [round(v/1e5,2) for _,v in c],'miles de GBP netas')],
       insight='Francia lideró fuera del Reino Unido en noviembre: GBP 30.697,51 netas. Diciembre no se compara: solo tiene nueve días.')
(root/'dashboard.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print('OK: conciliación y primer mercado verificados.')
