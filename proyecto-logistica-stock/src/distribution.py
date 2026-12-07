"""Fictional DC allocation and exact comparison of a limited set of trip plans."""
from decimal import Decimal as D, ROUND_HALF_UP
from itertools import permutations, combinations, product
from math import ceil
from functools import lru_cache

DEPOT='CD Principal'
def d(v):return D(str(v))
def money(n):return n.quantize(D('0.01'),rounding=ROUND_HALF_UP)
def f(x):return float(x)

def allocate(cfg):
    lines=[]
    for branch,details in cfg['branches'].items():
        for sku,(stock,sales,pedidos) in details['items'].items():
            p=cfg['products'][sku]
            forecast=d(sales+pedidos)/7
            min_=ceil(forecast*p['safety'])
            point=ceil(forecast*(p['lead']+p['safety']))
            target=ceil(forecast*(p['lead']+p['review']+p['safety']))
            days=(d(stock)/forecast) if forecast else None
            risk='quiebre' if stock==0 and forecast else 'sobrestock' if stock>target else 'riesgo' if stock<point else 'normal'
            lines.append(dict(sucursal=branch,sku=sku,stock=stock,ventas_7d=sales,pedidos_no_atendidos_7d=pedidos,demand=f(forecast),
                doh=f(days) if days is not None else None,min=min_,trigger=point,max=target,risk=risk,need=max(0,target-stock)))
    left={sku:max(0,b-r) for sku,(b,r) in cfg['dc'].items()}
    priority={'quiebre':0,'riesgo':1,'normal':2,'sobrestock':3}
    for x in sorted(lines,key=lambda q:(priority[q['risk']],q['doh'] if q['doh'] is not None else float('inf'),-q['pedidos_no_atendidos_7d'],q['sucursal'])):
        qty=min(x['need'],left[x['sku']]);left[x['sku']]-=qty
        x['transfer_cd']=qty
        x['position_after']=x['stock']+qty
        pack=cfg['products'][x['sku']]['pack']
        x['purchase_gap']=pack*ceil(max(0,x['need']-qty)/pack)
    branches=list(cfg['branches'])
    cargo={}
    for b in branches:
        ll=[x for x in lines if x['sucursal']==b and x['transfer_cd']>0]
        cargo[b]=dict(units=sum(x['transfer_cd'] for x in ll),
            kg=sum((d(cfg['products'][x['sku']]['kg'])*x['transfer_cd'] for x in ll),D(0)),
            m3=sum((d(cfg['products'][x['sku']]['m3'])*x['transfer_cd'] for x in ll),D(0)))
    return lines,cargo,left

def model(cfg, incident=None):
    lines,cargo,left=allocate(cfg)
    cfgprice=cfg['pricing']
    factor=1+d(cfgprice['ict_percent'])/100
    contingency_pct=d(cfgprice['contingency']); margin=d(cfgprice['margin_on_price'])
    vehicles=tuple(cfg['vehicles'])
    branches=tuple(b for b in cfg['branches'] if cargo[b]['units']>0)
    assert len(branches)==5
    segment={}
    for ab,c in cfg['segments'].items():
        a,b=ab.split('|');segment[(a,b)]=segment[(b,a)]=tuple(map(d,c))
    @lru_cache(None)
    def route(vid,stops,start=D(0),lateral=0):
        v={k:d(x) for k,x in cfg['vehicles'][vid].items() if k!='name'}
        kg=sum(cargo[b]['kg'] for b in stops);vol=sum(cargo[b]['m3'] for b in stops)
        if lateral:
            route_src,route_end=stops
            sk=cfg['products'][incident['lateral']['sku']]
            kg=d(sk['kg'])*lateral;vol=d(sk['m3'])*lateral
        if kg>v['kg'] or vol>v['m3']:return None
        t0=start
        t=start+v['load_h']+v['unplanned_wait_h']
        a=DEPOT; loaded=km=toll=D(0); arrivals={}
        for b in stops:
            k,p=segment[(a,b)];loaded+=k if not lateral or a!=DEPOT else 0;km+=k;toll+=p;t+=k/v['speed']
            if t>d(cfg['branches'][b]['window_h']):return None
            arrivals[b]=f(t)
            t+=d(cfg['branches'][b]['stop_h']);a=b
        k,p=segment[(a,DEPOT)];km+=k;toll+=p;t+=k/v['speed']
        if t>d('9.5'):return None
        h=t-t0
        wage_base=(v['wage_driver_month']+v['wage_helper_month'])/v['productive_h']
        crew=wage_base*(1+v['employer_factor']+v['provisions'])
        # Base hourly cost is already included for all hours; overtime adds only a premium.
        overtime=max(D(0),t-8)-max(D(0),t0-8)
        depreciation=(v['purchase']-v['residual'])/v['months_life']
        month_fixed=dict(seguro=v['monthly_insurance'], tributos_vehiculo=v['monthly_tax'], guarda=v['monthly_garage'],
                         amortizacion=depreciation, administracion=v['month_dispatch'])
        liters=(loaded*v['liters_100_loaded']+(km-loaded)*v['liters_100_empty'])/100
        base={
          'sueldos':h*wage_base,'cargas_y_provisiones':h*(crew-wage_base),
          'recargo_horas_extra':overtime*crew*d('.5'),'gasoil':liters*v['diesel_liter'],
          'peajes':toll,'mantenimiento':km*v['maintenance_km'],'cubiertas':km*v['tires_km'],
          **{k:h*n/v['productive_h'] for k,n in month_fixed.items()}}
        cost_oct=money(sum(base.values()))
        # Round trip cost once, preserve a separate adjustment; table components are rounded only to display.
        cost=money(sum(base.values())*factor)
        cont=money(cost*contingency_pct)
        price=money((cost+cont)/(1-margin))
        units=lateral or sum(cargo[b]['units'] for b in stops)
        return dict(vehicle=vid,stops=list(stops),start=f(t0),end=f(t),hours=f(h),arrival=arrivals,
            km=f(km),loaded_km=f(loaded),liters=f(liters),kg=f(kg),m3=f(vol),units=units,
            cost_base=f(cost_oct),cost_adjustment=f(cost-cost_oct),cost=f(cost),contingency=f(cont),price=f(price),
            unit_cost=f(money(cost/units)),components={k:f(money(n)) for k,n in base.items()},end_decimal=t)
    def candidate(a,b,groups):
        sched=[D(0),D(0)]; ans=[]
        for v,stops in groups:
            vi=vehicles.index(v)
            q=route(v,tuple(stops),sched[vi])
            if q is None:return None
            sched[vi]=q['end_decimal']; ans.append(q)
        return ans
    def evaluate(records, label):
        if records is None:return None
        buy={k:f(money(sum(d(r[k]) for r in records))) for k in ('cost','cost_base','price','contingency')}
        return dict(id=label, trips=[{k:v for k,v in r.items() if k!='end_decimal'} for r in records],
                    total_units=sum(r['units'] for r in records),km=sum(r['km'] for r in records),**buy)
    best_d=best_c=None
    def better(x,y):return x is not None and (y is None or sum(r['cost'] for r in x)<sum(r['cost'] for r in y))
    # Exhaustively compare the defined families: five direct runs vs one 2-stop + one 3-stop run.
    for path in permutations(branches):
        for assign in product(vehicles,repeat=len(path)):
            x=candidate(0,0,zip(assign,((p,) for p in path)))
            if better(x,best_d):best_d=x
        for split in (2,3):
            x=candidate(0,0,[(vehicles[0],path[:split]),(vehicles[1],path[split:])])
            if better(x,best_c):best_c=x
    direct=evaluate(best_d,'directo'); combo=evaluate(best_c,'consolidado')
    assert direct is not None and combo is not None,(list(branches),cargo)
    assert direct['total_units']==combo['total_units']==sum(cargo[b]['units'] for b in branches)
    if incident:
        from contingency import solve
        out_incident=solve(incident,lines,route,vehicles)
    else:out_incident=None
    return dict(incident=out_incident,pricing=cfgprice,company='Brújula Hogar',as_of=cfg['as_of'],stock=lines,dc=cfg['dc'],
        remaining_available=left,products=cfg['products'],fleet=cfg['vehicles'],
        cargo={k:{i:f(j) for i,j in v.items()} for k,v in cargo.items()},windows={b:cfg['branches'][b]['window_h'] for b in branches},
        plans=[direct,combo],saving=f(money(d(direct['cost'])-d(combo['cost']))),sources={'input':'data/red.json'})
