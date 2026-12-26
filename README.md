# Solar PV and Battery Sizing with NPV, IRR and Cash Flow Analysis

Which PV array and battery combination produces the highest net present value under a time-of-use tariff? A grid search compares 118 configurations including the grid-only case.

**The strongest tested combination was 400 kW PV and 500 kWh storage. Modeled NPV was USD 415,646 at an 8% real discount rate.** Screen PV and storage sizes on hourly dispatch and discounted project cash flows.

![Solar and storage sizing results](assets/engineering-result.png)

[Read the three-page case study](assets/case-study.pdf)

## Engineering decision

Collect interval data, roof limits and an actual export agreement. Re-run the sizing grid with installed quotes and a degradation curve before making an investment recommendation.

## Inputs and assumptions

A synthetic 8,760-hour commercial load faces USD 0.12/kWh off peak and 0.34 during hours 17–21. Exports earn 0.035. Installed costs are USD 950/kW PV and 260/kWh storage.

## Method

The battery charges only from solar surplus and discharges during the evening peak at 95% efficiency each way. Daily energy closes at zero. Annual operating costs equal 1.5% of capital and battery renewal occurs in year 11.

> NPV = −initial investment + Σ net cash flow(t) / (1 + real rate)ᵗ

## Run locally

Use a clean Python 3.12 virtual environment. Run these commands from the repository root. Tests use the included example outputs.

~~~bash
pip install -r requirements.txt
python -m pytest -q
python study.py
~~~

The editable Solar-BESS-Financial-Model.xlsx workbook links both size inputs to the Sizing sheet. Check for a matched pair before using the returns. The Python model generates the load, irradiance proxy and price arrays. It screens 0–650 kW in 50 kW steps and 0–800 kWh in 100 kWh steps, excluding storage-only designs. The LCOE denominator includes exports net of conversion losses. Year 11 renewal costs USD 130/kWh.

## Evidence and sensitivity

The selected system costs USD 510,000. The 20-year unlevered IRR was 17.97%. Discounted payback occurred in year eight. Discounted generation and storage cost was USD 0.0930 per delivered kWh including exports.

Reducing the purchase tariff by 20% lowered NPV to USD 221,598 at the same size. The initial search selected its largest option, so the expanded search covers up to 650 kW and 800 kWh.

See [calculation outputs](evidence/) and [the independent output check](tests/test_portfolio_evidence.py). The input assumptions, calculation and output writer live in [study.py](study.py). See the acceptance test for independent consistency checks.

## Limitations

Synthetic screening assumptions exclude financing, tax, degradation, escalation and outages. Fixed dispatch rules make this a discrete design comparison rather than a global continuous optimum.

## Attribution

Independent portfolio model prepared for Matin Jalali. No client data or field engagement.
