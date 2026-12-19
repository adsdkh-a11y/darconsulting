#!/usr/bin/env python3
"""Valutatore di arbitraggio: oro comprato in asta (EUR) e rivenduto in Marocco (MAD).

Nessuna rete: tutti i prezzi li inserisci tu (spot, cambio, prezzo marocchino).
Uso:
    python3 gold_arbitrage.py lot.json
    python3 gold_arbitrage.py --example > lot.json
Tutti i parametri di costo sono ASSUNZIONI da verificare, non fatti.

Prezzo in Marocco: metti UNO tra
  morocco.price_mad_per_g_fine  (MAD per grammo di oro fino, 999)
  morocco.price_mad_per_g_18k   (MAD per grammo di 18k/750, come quotano i bijoutiers)
Lotti φ: lot.phi = true -> IVA anche sul martello (auction.vat_on_hammer_pct,
default = vat_on_premium_pct). Commissione Affide di default: 25%.
"""
import argparse, json, sys

OZ = 31.1034768  # grammi per oncia troy
K18 = 0.750       # titolo dell'oro 18 carati
AFFIDE_PREMIUM_PCT = 25.0  # diritti d'asta Affide (aste online), default se non indicato

EXAMPLE = {
    "lot": {"weight_g": 100.0, "purity": 0.750, "hammer_eur": 8000.0, "phi": False},
    "auction": {"buyer_premium_pct": AFFIDE_PREMIUM_PCT, "vat_on_premium_pct": 22.0,
                "shipping_insurance_eur": 80.0, "assay_eur": 0.0},
    "market": {"spot_eur_per_oz": 3900.0},
    "fx": {"eur_mad_buy": 10.80, "eur_mad_sale": 10.80, "spread_pct": 1.5},
    "morocco": {"price_mad_per_g_18k": 1050.0, "dealer_discount_pct": 3.0,
                "import_taxes_pct": 0.0, "hallmark_and_other_mad": 0.0},
    "target_roi_pct": 5.0,
}


def ma_price_fine(ma):
    """Prezzo marocchino in MAD per grammo di oro FINO, da qualunque base sia quotato."""
    fine, k18 = ma.get("price_mad_per_g_fine"), ma.get("price_mad_per_g_18k")
    if (fine is None) == (k18 is None):
        raise ValueError("morocco: indica esattamente uno tra price_mad_per_g_fine e price_mad_per_g_18k")
    return fine if fine is not None else k18 / K18


def ma_quote_basis(ma):
    """(nome campo, fattore) per riportare un prezzo fino alla base in cui l'utente quota."""
    return ("price_mad_per_g_18k", K18) if ma.get("price_mad_per_g_18k") is not None else ("price_mad_per_g_fine", 1.0)


def rates(d):
    """Aliquote come frazioni: commissione, IVA su commissione, IVA su martello, dazi."""
    lot, a, ma = d["lot"], d["auction"], d["morocco"]
    p = a.get("buyer_premium_pct", AFFIDE_PREMIUM_PCT) / 100
    v = a["vat_on_premium_pct"] / 100
    vh = a.get("vat_on_hammer_pct", a["vat_on_premium_pct"]) / 100 if lot.get("phi") else 0.0
    return p, v, vh, ma["import_taxes_pct"] / 100


def evaluate(d, hammer=None, fx_sale=None, price_ma=None):
    """price_ma, se dato, è in MAD per grammo di oro fino."""
    lot, a, m, fx, ma = d["lot"], d["auction"], d["market"], d["fx"], d["morocco"]
    h = lot["hammer_eur"] if hammer is None else hammer
    rate = fx["eur_mad_sale"] if fx_sale is None else fx_sale
    price = ma_price_fine(ma) if price_ma is None else price_ma
    p, v, vh, t = rates(d)
    ship, assay = a["shipping_insurance_eur"], a["assay_eur"]
    fine_g = lot["weight_g"] * lot["purity"]

    premium = h * p * (1 + v)
    vat_hammer = h * vh
    customs_base = h * (1 + p) + ship
    customs = customs_base * t
    cost = h + vat_hammer + premium + ship + assay + customs
    melt = fine_g * m["spot_eur_per_oz"] / OZ

    rev_mad = fine_g * price * (1 - ma["dealer_discount_pct"] / 100) - ma["hallmark_and_other_mad"]
    rev_eur = rev_mad / rate * (1 - fx["spread_pct"] / 100)
    profit = rev_eur - cost
    return {"fine_g": fine_g, "melt_eur": melt, "hammer_eur": h, "vat_hammer_eur": vat_hammer,
            "premium_eur": premium, "customs_eur": customs, "cost_eur": cost,
            "paid_vs_melt_pct": (cost / melt - 1) * 100,
            "rev_mad": rev_mad, "rev_eur": rev_eur, "profit_eur": profit,
            "roi_pct": profit / cost * 100,
            "ma_price_vs_spot_pct": (price / (m["spot_eur_per_oz"] / OZ * rate) - 1) * 100}


def max_hammer(d, roi_pct):
    """Martello massimo per ottenere il ROI richiesto (il costo è lineare nel martello)."""
    c0 = evaluate(d, hammer=0.0)
    k = evaluate(d, hammer=1.0)["cost_eur"] - c0["cost_eur"]
    return (c0["rev_eur"] / (1 + roi_pct / 100) - c0["cost_eur"]) / k


def breakeven_price_fine(d):
    """Prezzo MA (MAD/g fino) a cui il profitto è zero. Il ricavo è lineare nel prezzo."""
    r0, r1 = evaluate(d, price_ma=0.0), evaluate(d, price_ma=1.0)
    return -r0["profit_eur"] / (r1["profit_eur"] - r0["profit_eur"])


def report(d):
    r = evaluate(d)
    out = []
    w = out.append
    w(f"Oro fino nel lotto:        {r['fine_g']:.2f} g")
    w(f"Valore fusione (spot):     {r['melt_eur']:,.0f} EUR")
    phi = " (lotto φ)" if d["lot"].get("phi") else " (lotto non φ)"
    w(f"Costo totale in Italia:    {r['cost_eur']:,.0f} EUR  ({r['paid_vs_melt_pct']:+.1f}% vs fusione)")
    w(f"  di cui: martello {r['hammer_eur']:,.0f} + commissione+IVA {r['premium_eur']:,.0f}"
      f" + IVA martello {r['vat_hammer_eur']:,.0f}{phi}")
    w(f"Prezzo MA vs spot:         {r['ma_price_vs_spot_pct']:+.1f}%  <- il margine nasce solo da qui")
    w(f"Incasso netto in Marocco:  {r['rev_mad']:,.0f} MAD = {r['rev_eur']:,.0f} EUR (dopo spread cambio)")
    w(f"PROFITTO:                  {r['profit_eur']:+,.0f} EUR   ROI {r['roi_pct']:+.1f}%")
    tgt = d.get("target_roi_pct", 5.0)
    mh = max_hammer(d, tgt)
    w(f"Offerta massima (martello) per ROI {tgt:.0f}%: {mh:,.0f} EUR  (ora: {d['lot']['hammer_eur']:,.0f})")
    key, f = ma_quote_basis(d["morocco"])
    unit = "MAD/g 18k" if f != 1.0 else "MAD/g fino"
    w(f"Prezzo MA di pareggio:     {breakeven_price_fine(d) * f:,.0f} {unit} (ora: {d['morocco'][key]:,.0f})")
    w(f"\nSensibilità del profitto (EUR): righe = cambio EUR/MAD alla vendita, colonne = prezzo {unit}")
    base_fx, base_p = d["fx"]["eur_mad_sale"], d["morocco"][key]
    cols = [base_p * m for m in (0.95, 0.975, 1.0, 1.025, 1.05)]
    w("          " + "".join(f"{c:>10.0f}" for c in cols))
    for fxm in (0.97, 0.985, 1.0, 1.015, 1.03):
        fx = base_fx * fxm
        w(f"{fx:>8.3f}  " + "".join(f"{evaluate(d, fx_sale=fx, price_ma=c / f)['profit_eur']:>+10.0f}" for c in cols))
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
