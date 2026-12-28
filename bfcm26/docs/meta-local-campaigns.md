# Meta country campaigns (Eli, Dec 28)

- **Attribution: always Incremental** on every new ad set in Cavaier SE, FI, NO, PL and NLB (`is_incremental_attribution_enabled: true`). Read it back after creating. If Meta refuses it, tell Eli; never fall back to standard attribution silently. EU and US are not covered by this rule.
- **Links always use the country's own domain**, never cavaier.com:

| Campaign name | Ad account | Pixel | Country | Domain |
|---|---|---|---|---|
| 🇸🇪 TCPA \| Adv+ \| Sweden | `act_454061928942744` | `1626952465379610` | SE | cavaier.se |
| 🇳🇴 TCPA \| Adv+ \| Norway | `act_695088561182403` | `1139192245071609` | NO | cavaier.no |
| 🇫🇮 TCPA \| Adv+ \| Finland | `act_241111826` (Los Angeles time; Eli may replace it) | `1475638654542038` | FI | cavaier.fi |
| 🇵🇱 TCPA \| Adv+ \| Poland | `act_1585114409343909` | `1020892391066229` (not the Andersson Stone pixel) | PL | cavaier.pl |
| 🇳🇱 TCPA \| Adv+ \| Netherlands | `act_227440543146690` | `4191841874390859` | NL | cavaier.nl |
| 🇧🇪 TCPA \| Adv+ \| Belgium | `act_227440543146690` | `4191841874390859` | BE, **Flanders region only, Dutch ads only** (Eli, Dec 28) | cavaier.be |

- Other settings (not budget or attribution) copy campaign ⚫BF26 (`120250036004480617`) in Cavaier - EU. Create everything paused. No Black Friday copy or offer.
- **Starting budget: 1,000 SEK a day per campaign, always one shared campaign-level budget, never per ad set** (Eli, Dec 28), 6,000 SEK a day across all six. Cost cap 500 SEK.
