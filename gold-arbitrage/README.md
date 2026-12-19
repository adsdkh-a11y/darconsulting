# Gold arbitrage: asta Italia -> Marocco

    python3 gold_arbitrage.py --example > lot.json   # modifica con i dati reali
    python3 gold_arbitrage.py lot.json
    python3 -m unittest discover gold-arbitrage      # test (dalla radice del repo)

Offline, senza dipendenze. Spot, cambio e prezzo marocchino li inserisci tu.
Tutti i valori in `--example` sono segnaposto, non dati di mercato.
Agente Claude Code: `.claude/agents/gold-arbitrage.md` (usa lo script).

## Campi che contano

- `morocco.price_mad_per_g_18k`: prezzo per grammo di 18k (750), come lo quotano i bijoutiers marocchini.
  In alternativa `morocco.price_mad_per_g_fine` (oro fino). Uno dei due, non entrambi.
  Il pareggio e la tabella di sensibilità vengono mostrati nella stessa base che hai usato.
- `lot.phi: true` per i lotti marcati φ in catalogo: IVA anche sul martello, non solo sulla commissione.
  Aliquota: `auction.vat_on_hammer_pct`, se manca vale `vat_on_premium_pct` (22%).
- `auction.buyer_premium_pct`: se manca, 25% (diritti d'asta Affide online).

## Esempio svolto: bracciale 16,50 g, base 1.005 EUR

File: `bracciale_16_50g.json`. Ipotesi da verificare: oro 18k, 16,50 g netti (il catalogo può dare il
peso lordo), martello = base d'asta (caso migliore: nessun rilancio), spedizione 30 EUR.
Spot 3.900 EUR/oz, cambio 10,80, 1.050 MAD/g 18k e sconto bijoutier 3% sono **segnaposto**.

| | non φ | φ |
|---|---:|---:|
| Martello | 1.005 | 1.005 |
| Commissione 25% + IVA 22% | 307 | 307 |
| IVA 22% sul martello | 0 | 221 |
| Spedizione | 30 | 30 |
| **Costo totale** | **1.342** | **1.563** |
| Incasso MA (16,5 x 1.050 x 0,97 = 16.805 MAD, cambio 10,80, spread 1,5%) | 1.533 | 1.533 |
| **Profitto** | **+191 (ROI +14%)** | **-30 (ROI -2%)** |
| Offerta massima per ROI 5% | 1.096 | 938 |
| Pareggio MA | 919 MAD/g 18k | 1.070 MAD/g 18k |

Lettura: la base d'asta non è il prezzo. Con fusione a ~1.550 EUR il lotto quasi certamente
viene rilanciato; non φ si può salire fino a ~1.096 EUR, φ non conviene nemmeno alla base.
