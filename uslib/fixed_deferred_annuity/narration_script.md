# Fixed Deferred Annuity: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 3 min 29 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–8.2s | `title` | A fixed deferred annuity grows a single payment at a guaranteed rate. Here is how it works, and how lifelib models it. |
| 9.2–28.7s | `product` | The owner pays once, and the whole payment goes into an account. The insurer sets the interest rate, and guarantees it for several years. That makes it a multi-year guaranteed annuity, or MYGA. Here, at four point four five percent, a hundred thousand dollars grows to a hundred and twenty-four thousand in five years. |
| 29.7–42.8s | `access` | The money is meant to stay. At death, the full account is paid. Each year, up to ten percent can be taken out for free. But anything more carries a surrender charge. It starts at nine percent, and steps down to five. |
| 43.7–62.7s | `mva` | There is also a market value adjustment. Behind the contract, the insurer holds bonds. When market yields rise, those bonds lose value, and leaving early pays less. When yields fall, it pays more. The more years are left, the bigger the adjustment. But in this design, it can never exceed the surrender charge. |
| 63.7–78.6s | `surrender` | So what does leaving early pay? Start with the account. Apply the adjustment, then take off the charge. But there is a floor. By law, a minimum is guaranteed: here, eighty-seven and a half percent of the payment, growing at two point eight percent a year. |
| 79.5–94.7s | `window` | At the end of the five years, a window opens. For thirty days, the owner can take the full account, with no charge and no adjustment, or turn it into income. Otherwise, the contract renews for five more years, at a new rate, with a new surrender charge. |
| 95.7–108.8s | `model` | Now, the model. MYGA_US_S is built with modelx, and it has two spaces. Data reads seven input files, once. Projection takes a contract number, and projects that contract, month by month. |
| 109.7–133.8s | `month` | Every month runs in the same order. Take the first month of the second year. The free amount is reset, to ten percent of the account. The owner takes out four thousand dollars, so no charge applies. Interest adds three hundred and sixty-five, and gives the closing balance. The guaranteed minimum is updated, and so is the amount that a surrender would pay. Last come the exits: first deaths, then surrenders. |
| 134.8–143.7s | `repeat` | The closing balance opens the next month, and so on, for four hundred and eighty months, up to age one hundred. Every five years, a new term begins. |
| 144.7–165.0s | `market` | Now take one contract, in three different markets. What would leaving pay? If yields hold steady, only the surrender charge comes off. If they fall to two percent, the adjustment can cancel the charge. If they jump to ten, it can double the charge, until the guaranteed minimum stops the fall. After five years, all three meet at the full account. |
| 165.9–185.7s | `shock` | But when do owners leave? In the model, few do at first: about one in a hundred a year. Then the window opens, and a wave goes out: nine in ten, within a year. Those who stay start a new term, and five years later, the wave comes again. Other contracts renew one year at a time, with no new charge. There, it comes only once. |
| 186.7–197.1s | `cash` | That wave shapes the insurer's cash flows. One large payment comes in at the start. For five years, little goes out. Then, in a single year, most of the money leaves. |
| 198.0–205.5s | `end` | The fixed deferred annuity, opened up. You'll find the model, its specification, and its sources in uslib, part of lifelib. |

MYGA is spoken as one word, “MY-ga”, and MYGA_US_S as “MY-ga, U S S”.

The contracts on screen are model points 1, 2 and 3 as shipped, and model point 2 with market yields held at 5%, at 3.5% and at 2%, which `data.py` adds in a temporary copy.

Figures: `MYGA_US_S` of lifelib 0.17.8, run with modelx 0.33.0.
