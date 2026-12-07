"""A one-shift truck outage: same promised quantities and windows in all alternatives."""
from decimal import Decimal as D, ROUND_HALF_UP
from itertools import permutations
DEPOT='CD Principal'
def d(x):return D(str(x))
def m(x):return float(x.quantize(D('0.01'),rounding=ROUND_HALF_UP))
def solve(cfg,stock,route,vehicles):
    van,truck=vehicles
    branches=tuple(cfg['promised'])
    incident,ready=map(d,[cfg['incident_hour'],cfg['contractor_ready_hour']])
    p=d(cfg['loss_probability_pct'])/100
    margin=cfg['margin_by_sku']
    shipments={(r['sucursal'],r['sku']):r['transfer_cd'] for r in stock if r['transfer_cd']>0}
    promises={(b,k):v for b,items in cfg['promised'].items() for k,v in items.items()}
    assert all(v<=shipments.get(k,0) for k,v in promises.items()),(promises,shipments)
    due=sum(promises.values())
    donor,dest,sku=(cfg['lateral'][k] for k in ('donor','destination','sku'))
    move=min(cfg['lateral']['donor_stock']-cfg['lateral']['donor_floor'],shipments[(dest,sku)])
    assert move>0
    def order(trips):
        units_by={}
        rows=[]
        for no,(q,tag) in enumerate(trips,1):
            if tag=='lateral':
                items=[(donor,dest,sku,move)]
            else:items=[(DEPOT,b,k,v) for (b,k),v in shipments.items() if b in q['stops']]
            for origin,b,k,v in items:
                key=(b,k)
                units_by[key]=units_by.get(key,0)+v
                if units_by[key]>shipments[key]:return None
                hours=q['arrival'][b]
                rows.append(dict(trip=no,vehicle='EXT-01' if tag=='externo' else van,origin=origin,
                     destination=b,sku=k,qty=v,depart_hour=q['start'],arrival_hour=hours))
        return units_by,rows
    def plan(id_,trips):
        out=order(trips)
        if out is None:return None
        delivered,rows=out
        unmet=[]; gross=D(0)
        for (b,k),wanted in promises.items():
            covered=min(delivered.get((b,k),0),wanted)
            gap=wanted-covered
            if gap:
                unmet.append(dict(destination=b,sku=k,promised=wanted,covered=covered,pending=gap,margin_at_risk=gap*margin[k]))
                gross+=gap*margin[k]
        own=sum((d(q['cost']) for q,tag in trips if tag!='externo'),D(0))
        return dict(id=id_,own_cost=m(own),risk_margin=m(gross),expected_loss=m(gross*p),
                    internal_plus_loss=m(own+gross*p),on_time=due-sum(x['pending'] for x in unmet),
                    delivered=sum(delivered.values()),dispatch=rows,unserved=unmet)
    def rank(y):
        return (d(y['internal_plus_loss']),-y['on_time'],len(y['dispatch']))
    # The outage is detected at h1.5. Search up to two DC tours with the remaining van;
    # deliveries can be omitted when no feasible timing/capacity exists.
    solo,lateral,ext=None,None,None
    candidates=[()] + [q for n in range(1,4) for q in permutations(branches,n)]
    def chain(first,second):
        trips=[]; time=incident
        for st in (first,second):
            if st:
                t=route(van,st,time)
                if t is None:return None
                trips.append((t,'propio'))
                time=t['end_decimal']
        return trips
    for a in candidates:
        for b in candidates:
            if set(a)&set(b):continue
            c=chain(a,b)
            if c is not None:
                x=plan('van',c)
                if x and (solo is None or rank(x)<rank(solo)):solo=x
        if dest in a:continue
        for first in [True,False]:
            c=[];time=incident
            valid=True
            for st,tag in ([((donor,dest),'lateral'),(a,'propio')] if first else [(a,'propio'),((donor,dest),'lateral')]):
                if not st:continue
                y=route(van,st,time,move if tag=='lateral' else 0)
                if y is None:valid=False;break
                c.append((y,tag));time=y['end_decimal']
            if not valid:continue
            x=plan('lateral',c)
            if x and (lateral is None or rank(x)<rank(lateral)):lateral=x
    # Contractor has the same modeled capacity/speed as the unavailable truck. Its quote
    # replaces all supplier costs; the old truck cost is never charged as a second freight.
    for a in candidates:
        own=route(van,a,incident) if a else None
        if a and own is None:continue
        rem=tuple(b for b in branches if b not in a)
        if not 1<=len(rem)<=3:continue
        for b in permutations(rem):
            other=route(truck,b,ready)
            if other is None:continue
            x=plan('externo',([(own,'propio')] if own else [])+[(other,'externo')])
            if x and (ext is None or rank(x)<rank(ext)):ext=x
    assert solo and lateral and ext, (solo,lateral,ext)
    non_ext=min([solo,lateral],key=rank)
    roof=m(d(non_ext['internal_plus_loss'])-d(ext['internal_plus_loss']))
    return dict(**cfg,promised_count=due,break_even=roof,best_without_external=non_ext['id'],
        lateral_units=move,donor_remaining=cfg['lateral']['donor_stock']-move,
        plans=[solo,lateral,ext])
