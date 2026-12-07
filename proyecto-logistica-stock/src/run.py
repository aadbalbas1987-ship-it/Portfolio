from pathlib import Path
import json,csv
from inventory import generate
from distribution import model
ROOT=Path(__file__).resolve().parents[1]
def build():
    data=ROOT/'data'
    a=generate(json.loads((data/'escenarios.json').read_text(encoding='utf-8')))
    a['distribution']=model(json.loads((data/'red.json').read_text(encoding='utf-8')),json.loads((data/'contingencia.json').read_text(encoding='utf-8')))
    (data/'resultados.json').write_text(json.dumps(a,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    def tab(name,rows,fields=None):
        with (data/name).open('w',encoding='utf-8',newline='') as out:
            w=csv.DictWriter(out,fieldnames=fields or list(rows[0]))
            w.writeheader();w.writerows(rows)
    tab('stock_red.csv',a['distribution']['stock'])
    trip_rows, part_rows=[],[]
    for plan in a['distribution']['plans']:
        for i,t in enumerate(plan['trips'],1):
            key={'plan':plan['id'],'viaje':i,'vehiculo':t['vehicle']}
            trip_rows.append({**key,'destinos':' → '.join(t['stops']),**{k:t[k] for k in ('km','hours','kg','m3','units','cost_base','cost_adjustment','cost','contingency','price','unit_cost')}})
            for label,v in t['components'].items():part_rows.append({**key,'componente_octubre':label,'importe_ars':v})
    tab('costos_viaje.csv',trip_rows)
    tab('costos_componentes.csv',part_rows)
    incident=a['distribution']['incident']
    tab('contingencia_orden_salida.csv',[{'plan':p['id'],**r} for p in incident['plans'] for r in p['dispatch']])
    tab('contingencia_pedidos.csv',[{'plan':p['id'],**r} for p in incident['plans'] for r in p['unserved']])
    return a
if __name__=='__main__':
    a=build()
    b=a['distribution']
    print('5 sucursales + CD, 2 vehículos,',len(b['stock']),'combinaciones SKU/sucursal')
    print([(p['id'],len(p['trips']),p['total_units'],p['cost']) for p in b['plans']])
