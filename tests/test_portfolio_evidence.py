"""Offline acceptance check for the published scenario tables."""
import csv
from pathlib import Path


def rows(name):
    with (Path(__file__).resolve().parents[1]/name).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def test_portfolio_evidence():
    from study import economics, dispatch
    import numpy as np
    base,_=economics(0,0)
    assert base['npv']==0
    s=max(rows('evidence/sizes.csv'),key=lambda r:float(r['npv']))
    p,b=float(s['pv_kW']),float(s['battery_kWh'])
    metrics,cf=economics(p,b)
    assert abs(metrics['npv']-float(s['npv']))<.01
    assert abs(sum(c/(1+metrics['irr'])**i for i,c in enumerate(cf)))<.01
    assert np.allclose(dispatch(p,b)[23::24,-1],0,atol=1e-6)
