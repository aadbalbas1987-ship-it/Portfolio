"""Projection for the synthetic replenishment scenarios. No external data."""
from decimal import Decimal as D
from math import ceil, floor
HORIZON=13

def mode(s, include_unserved):
    n=len(s['sales'])
    demand=D(sum(s['sales'])+(sum(s['unserved']) if include_unserved else 0))/n
    assert demand>0
    stock,lead,interval,safety,pack=(s[k] for k in ('start_stock','supplier_lead','interval','safety_days','pack'))
    min_=ceil(demand*safety)
    trigger=ceil(demand*(lead+safety))
    target=ceil(demand*(lead+interval+safety))
    donor=s.get('donor_stock'); dd=s.get('donor_daily')
    floor_=dd*s['donor_cover_days'] if donor is not None else None
    max_t=min(max(0,donor-floor_),max(0,target-stock)) if donor is not None else 0
    states=[]
    for t in range(max_t+1):
        pos=stock+t
        order_by=max(0,floor(D(pos-trigger)/demand))
        # Never delay procurement solely on a transfer that arrives after its own point of stockout.
        # If this simulation cannot pre-cover the trip, the recommendation is to order now.
        if t and stock < demand*(s['transfer_lead']-1):
            order_by=0
        buy=pack*ceil(D(max(0,target-pos))/pack)
        buy_day=lead+order_by if buy else None
        move_day=s['transfer_lead'] if t else None
        first=min([x for x in (buy_day,move_day) if x is not None],default=HORIZON+1)
        balance=D(stock); balances=[stock]; worst=0
        for day in range(1,HORIZON+1):
            if day==buy_day:balance+=buy
            if day==move_day:balance+=t
            balance-=demand
            balances.append(float(balance))
            if day<first:worst=max(worst,ceil(max(D(0),-balance)))
        states.append(dict(transfer=t,buy=buy,position=pos,coverage=float(pos/demand),
         on_hand_doh=float(stock/demand),donor_after=None if donor is None else donor-t,
         donor_doh=None if donor is None else float(D(donor-t)/dd),
         over_target=max(0,pos+buy-target),shortfall=worst,order_by=order_by,
         purchase_arrival=buy_day,transfer_arrival=move_day,balances=balances))
    return dict(id='ajustada' if include_unserved else 'base',demand=float(demand),min=min_,trigger=trigger,max=target,
        donor_stock=donor,donor_daily=dd,donor_floor=floor_,suggested_transfer=max_t,states=states,
        sample_stock_mean=float(D(sum(s['end_stocks']))/n),historic_sales=sum(s['sales']),
        historic_unserved=sum(s['unserved']),historic_days=n,out_of_stock_days=s.get('out_of_stock_days',0))

def generate(raw):
    return {**raw,'horizon':HORIZON,'scenarios':[
        {**s,'modes':[mode(s,False)]+([mode(s,True)] if sum(s['unserved']) else [])}
        for s in raw['scenarios']]}
