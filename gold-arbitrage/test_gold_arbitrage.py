"""Test del calcolatore: python3 -m unittest discover gold-arbitrage"""
import copy, json, os, unittest

import gold_arbitrage as ga

HERE = os.path.dirname(os.path.abspath(__file__))


def bracelet(**lot):
    d = json.load(open(os.path.join(HERE, "bracciale_16_50g.json")))
    d["lot"].update(lot)
    return d


class PriceBasis(unittest.TestCase):
    def test_18k_price_equals_fine_price_over_075(self):
        d18 = bracelet()
        dfine = copy.deepcopy(d18)
        del dfine["morocco"]["price_mad_per_g_18k"]
        dfine["morocco"]["price_mad_per_g_fine"] = 1050.0 / 0.75
        self.assertAlmostEqual(ga.evaluate(d18)["rev_mad"], ga.evaluate(dfine)["rev_mad"], places=6)

    def test_18k_lot_at_18k_price_is_weight_times_price(self):
        d = bracelet()
        d["morocco"]["dealer_discount_pct"] = 0.0
        self.assertAlmostEqual(ga.evaluate(d)["rev_mad"], 16.5 * 1050.0, places=6)

    def test_needs_exactly_one_price(self):
        d = bracelet()
        d["morocco"]["price_mad_per_g_fine"] = 1400.0
        with self.assertRaises(ValueError):
            ga.evaluate(d)
        del d["morocco"]["price_mad_per_g_fine"], d["morocco"]["price_mad_per_g_18k"]
        with self.assertRaises(ValueError):
            ga.evaluate(d)

    def test_breakeven_reported_in_user_basis(self):
        d = bracelet()
        be_fine = ga.breakeven_price_fine(d)
        self.assertAlmostEqual(ga.evaluate(d, price_ma=be_fine)["profit_eur"], 0.0, places=6)
        self.assertIn("MAD/g 18k", ga.report(d))


class PhiVat(unittest.TestCase):
    def test_phi_adds_vat_on_hammer(self):
        plain, phi = ga.evaluate(bracelet(phi=False)), ga.evaluate(bracelet(phi=True))
        self.assertEqual(plain["vat_hammer_eur"], 0.0)
        self.assertAlmostEqual(phi["vat_hammer_eur"], 1005.0 * 0.22, places=6)
        self.assertAlmostEqual(phi["cost_eur"] - plain["cost_eur"], 1005.0 * 0.22, places=6)

    def test_phi_vat_rate_override(self):
        d = bracelet(phi=True)
        d["auction"]["vat_on_hammer_pct"] = 10.0
        self.assertAlmostEqual(ga.evaluate(d)["vat_hammer_eur"], 100.5, places=6)

    def test_max_hammer_hits_target_roi_with_and_without_phi(self):
        for phi in (False, True):
            d = bracelet(phi=phi)
            h = ga.max_hammer(d, 5.0)
            self.assertAlmostEqual(ga.evaluate(d, hammer=h)["roi_pct"], 5.0, places=6)
        self.assertLess(ga.max_hammer(bracelet(phi=True), 5.0), ga.max_hammer(bracelet(phi=False), 5.0))


class AffideDefault(unittest.TestCase):
    def test_default_premium_is_25(self):
        self.assertEqual(ga.AFFIDE_PREMIUM_PCT, 25.0)
        self.assertEqual(ga.EXAMPLE["auction"]["buyer_premium_pct"], 25.0)
        d = bracelet()
        del d["auction"]["buyer_premium_pct"]
        self.assertAlmostEqual(ga.evaluate(d)["premium_eur"], 1005.0 * 0.25 * 1.22, places=6)


class WorkedExample(unittest.TestCase):
    """Bracciale 18k 16,50 g, martello = base 1.005 EUR. Numeri di mercato segnaposto."""

    def test_not_phi(self):
        r = ga.evaluate(bracelet(phi=False))
        # costo: martello + commissione 25% con IVA 22% + 30 spedizione
        # ricavo: 16,5 g x 1050 MAD x 0,97 = 16.805,25 MAD / 10,80 x 0,985 = 1.532,70 EUR
        self.assertAlmostEqual(r["cost_eur"], 1005 + 306.525 + 30, places=6)
        self.assertAlmostEqual(r["rev_mad"], 16.5 * 1050 * 0.97, places=6)
        self.assertAlmostEqual(r["profit_eur"], 191.18, places=2)
        self.assertAlmostEqual(ga.max_hammer(bracelet(phi=False), 5.0), 1095.6, places=1)

    def test_phi(self):
        r = ga.evaluate(bracelet(phi=True))
        self.assertAlmostEqual(r["cost_eur"], 1005 + 221.1 + 306.525 + 30, places=6)
        self.assertLess(r["profit_eur"], 0)
        self.assertAlmostEqual(ga.max_hammer(bracelet(phi=True), 5.0), 937.5, places=1)


if __name__ == "__main__":
    unittest.main()
