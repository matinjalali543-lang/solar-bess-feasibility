"""Illustrative USD, real unlevered cash flow. No customer or vendor data."""
from pathlib import Path
import numpy as np
import pandas as pd

OUT = Path("evidence")
LIFE = 20
RATE = .08


def profiles():
    day,h = np.indices((365,24))
    season = np.sin((day-80)*2*np.pi/365)
    load = 60+45*((h>=7)&(h<18))*(day%7<5)+30*((h>=17)&(h<22))+10*season
    solar = np.maximum(0,np.sin((h-6)*np.pi/12))*(.62+.17*season)
    buy = np.where((h>=17)&(h<22),.34,.12)
    return load,solar,buy


def dispatch(pv,capacity):
    """PV-only charging before 17:00. Charge is limited by remaining evening demand."""
    if min(pv,capacity)<0:
        raise ValueError("Negative capacity")
    load,sun,buy=profiles()
    net=load-pv*sun
    soc=np.zeros(365)
    rows=[]
    for h in range(24):
        surplus=np.maximum(-net[:,h],0)
        deficit=np.maximum(net[:,h],0)
        limit=np.maximum(net[:,17:22],0).clip(max=capacity/2).sum(axis=1)/.95
        c=np.minimum(np.minimum(surplus,capacity/2),np.maximum(0,np.minimum(capacity,limit)-soc)/.95) if h<17 else np.zeros(365)
        d=np.minimum(np.minimum(deficit,capacity/2),soc*.95) if 17<=h<22 else np.zeros(365)
        soc=soc+.95*c-d/.95
        imp,exp=deficit-d,surplus-c
        assert np.max(abs(imp+pv*sun[:,h]+d-load[:,h]-c-exp))<1e-7
        assert min(soc)>-1e-7 and max(soc)<=capacity+1e-7
        rows.append(np.column_stack((load[:,h],pv*sun[:,h],buy[:,h],imp,exp,c,d,soc)))
    assert max(abs(soc))<1e-6
    return np.stack(rows,axis=1).reshape(-1,8)


def economics(pv,bess,price_factor=1.,cap_factor=1.,rate=RATE):
    if price_factor<0 or cap_factor<=0 or rate<0:
        raise ValueError("Invalid price, capex or discount rate")
    hourly=dispatch(pv,bess)
    load,gen,price,imp,exp,c,d,soc=hourly.T
    avoided=((load-imp)*price).sum()*price_factor
    export=exp.sum()*.035
    cap=(pv*950+bess*260)*cap_factor
    om=cap*.015
    replacement=bess*130*cap_factor
    net=avoided+export-om
    cf=np.r_[-cap,np.full(LIFE,net)]
    cf[11]-=replacement
    discount=(1+rate)**np.arange(LIFE+1)
    npv=(cf/discount).sum()
    roots=np.polynomial.polynomial.polyroots(cf) if cap else []
    rates=[1/z.real-1 for z in roots if abs(z.imag)<1e-7 and z.real>0]
    cumulative=(cf/discount).cumsum()
    pp=next((i for i in range(1,LIFE+1) if min(cumulative[i:])>=0),None) if cap else None
    factor=sum(1/discount[1:])
    lcoe=(cap+om*factor+replacement/discount[11])/((sum(gen)-sum(c)+sum(d))*factor) if pv else None
    return dict(pv_kW=pv,battery_kWh=bess,price_factor=price_factor,cap_factor=cap_factor,
                rate=rate,capex=cap,opex=om,avoided=avoided,export=export,replacement=replacement,
                delivered_kWh=sum(gen)-sum(c)+sum(d),npv=npv,irr=rates[0] if len(rates)==1 else None,
                payback_year=pp,lcoe=lcoe),cf


def main():
    OUT.mkdir(exist_ok=True)
    cases=pd.DataFrame([economics(p,b)[0] for p in range(0,651,50)
                        for b in range(0,801,100) if p or not b])
    cases.to_csv(OUT/"sizes.csv",index=False)
    best=cases.loc[cases.npv.idxmax()]
    p,b=best.pv_kW,best.battery_kWh
    print(best)
    pd.DataFrame(dispatch(p,b),columns="load_kW pv_kW tariff import_kW export_kW charge_kW discharge_kW soc_kWh".split()).to_csv(OUT/"hourly.csv",index_label="hour")
    pd.DataFrame([economics(p,b,*args)[0] for args in [(1,1),(.8,1),(1.2,1),(1,.8),(1,1.2),(1,1,.12)]]).to_csv(OUT/"sensitivity.csv",index=False)
    cf=economics(p,b)[1]
    pd.DataFrame(dict(year=np.arange(21),cash=cf,cumulative=(cf/1.08**np.arange(21)).cumsum())).to_csv(OUT/"cash.csv",index=False)


if __name__=="__main__":
    main()
