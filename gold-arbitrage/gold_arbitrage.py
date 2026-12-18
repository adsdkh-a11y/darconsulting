#!/usr/bin/env python3
"""Valutatore di arbitraggio: oro comprato in asta (EUR) e rivenduto in Marocco (MAD).

Nessuna rete: tutti i prezzi li inserisci tu (spot, cambio, prezzo marocchino).
Uso:
    python3 gold_arbitrage.py lot.json
    python3 gold_arbitrage.py --example > lot.json
Tutti i parametri di costo sono ASSUNZIONI da verificare, non fatti.
"""
import argparse, json, sys

OZ = 31.1034768  # grammi per oncia troy

EXAMPLE = {
    "lot": {"weight_g": 100.0, "purity": 0.750, "hammer_eur": 8000.0},
    "auction": {"buyer_premium_pct": 22.0, "vat_on_premium_pct": 22.0,
                "shipping_insurance_eur": 80.0, "assay_eur": 0.0},
    "market": {"spot_eur_per_oz": 3900.0},
    "fx": {"eur_mad_buy": 10.80, "eur_mad_sale": 10.80, "spread_pct": 1.5},
    "morocco": {"price_mad_per_g_fine": 1400.0, "dealer_discount_pct": 3.0,
                "import_taxes_pct": 0.0, "hallmark_and_other_mad": 0.0},
    "target_roi_pct": 5.0,
}


def evaluate(d, hammer=None, fx_sale=None, price_ma=None):
    lot, a, m, fx, ma = d["lot"], d["auction"], d["market"], d["fx"], d["morocco"]
    h = lot["hammer_eur"] if hammer is None else hammer
    rate = fx["eur_mad_sale"] if fx_sale is None else fx_sale
    price = ma["price_mad_per_g_fine"] if price_ma is None else price_ma
    p, v = a["buyer_premium_pct"] / 100, a["vat_on_premium_pct"] / 100
    t = ma["import_taxes_pct"] / 100
    ship, assay = a["shipping_insurance_eur"], a["assay_eur"]
    fine_g = lot["weight_g"] * lot["purity"]

    premium = h * p * (1 + v)
    customs_base = h * (1 + p) + ship
    customs = customs_base * t
    cost = h + premium + ship + assay + customs
    melt = fine_g * m["spot_eur_per_oz"] / OZ

    rev_mad = fine_g * price * (1 - ma["dealer_discount_pct"] / 100) - ma["hallmark_and_other_mad"]
    rev_eur = rev_mad / rate * (1 - fx["spread_pct"] / 100)
    profit = rev_eur - cost
    return {"fine_g": fine_g, "melt_eur": melt, "cost_eur": cost,
            "paid_vs_melt_pct": (cost / melt - 1) * 100,
            "rev_mad": rev_mad, "rev_eur": rev_eur, "profit_eur": profit,
            "roi_pct": profit / cost * 100,
            "ma_price_vs_spot_pct": (price / (m["spot_eur_per_oz"] / OZ * rate) - 1) * 100}


def max_hammer(d, roi_pct):
    """Martello massimo per ottenere il ROI richiesto (il costo è lineare nel martello)."""
    lot, a, ma = d["lot"], d["auction"], d["morocco"]
    r0 = evaluate(d, hammer=0.0)
    p, v, t = a["buyer_premium_pct"] / 100, a["vat_on_premium_pct"] / 100, ma["import_taxes_pct"] / 100
    k = 1 + p * (1 + v) + (1 + p) * t
    b = r0["cost_eur"]
    return (r0["rev_eur"] / (1 + roi_pct / 100) - b) / k


def report(d):
    r = evaluate(d)
    out = []
    w = out.append
    w(f"Oro fino nel lotto:        {r['fine_g']:.2f} g")
    w(f"Valore fusione (spot):     {r['melt_eur']:,.0f} EUR")
    w(f"Costo totale in Italia:    {r['cost_eur']:,.0f} EUR  ({r['paid_vs_melt_pct']:+.1f}% vs fusione)")
    w(f"Prezzo MA vs spot:         {r['ma_price_vs_spot_pct']:+.1f}%  <- il margine nasce solo da qui")
    w(f"Incasso netto in Marocco:  {r['rev_mad']:,.0f} MAD = {r['rev_eur']:,.0f} EUR (dopo spread cambio)")
    w(f"PROFITTO:                  {r['profit_eur']:+,.0f} EUR   ROI {r['roi_pct']:+.1f}%")
    tgt = d.get("target_roi_pct", 5.0)
    mh = max_hammer(d, tgt)
    w(f"Offerta massima (martello) per ROI {tgt:.0f}%: {mh:,.0f} EUR  (ora: {d['lot']['hammer_eur']:,.0f})")
    # prezzo MA di pareggio
    lo, hi = 0.0, 10000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        (lo, hi) = (mid, hi) if evaluate(d, price_ma=mid)["profit_eur"] < 0 else (lo, mid)
    w(f"Prezzo MA di pareggio:     {hi:,.0f} MAD/g fino (ora: {d['morocco']['price_mad_per_g_fine']:,.0f})")
    w("\nSensibilità del profitto (EUR): righe = cambio EUR/MAD alla vendita, colonne = prezzo MA/g")
    base_fx, base_p = d["fx"]["eur_mad_sale"], d["morocco"]["price_mad_per_g_fine"]
    cols = [base_p * f for f in (0.95, 0.975, 1.0, 1.025, 1.05)]
    w("          " + "".join(f"{c:>10.0f}" for c in cols))
    for fxm in (0.97, 0.985, 1.0, 1.015, 1.03):
        fx = base_fx * fxm
        w(f"{fx:>8.3f}  " + "".join(f"{evaluate(d, fx_sale=fx, price_ma=c)['profit_eur']:>+10.0f}" for c in cols))
    return "\n".join(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--example", action="store_true")
    a = ap.parse_args()
    if a.example:
        print(json.dumps(EXAMPLE, indent=2)); sys.exit()
    if not a.file:
        ap.error("serve un file JSON (vedi --example)")
    print(report(json.load(open(a.file))))
