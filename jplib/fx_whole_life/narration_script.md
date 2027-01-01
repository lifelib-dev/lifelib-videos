# Foreign-Currency Whole Life: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 1 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–12.1s | `title` | Foreign-currency whole life is life insurance sold in Japan, but written in another currency, almost always the US dollar. Here is how it works, and how lifelib models it. |
| 13.1–27.5s | `product` | The owner pays in yen, and the insurer turns the money into dollars. Inside the policy, everything is in dollars: the premium, the account where savings build up, and the death benefit. And when money comes out, it turns back into yen. |
| 28.5–45.7s | `currency` | The appeal is interest: dollars earn more than yen. The price is currency risk. If the yen gets stronger, the same dollars buy fewer yen. And each conversion costs half a yen per dollar. So a round trip loses six tenths of a percent, even if the exchange rate never moves. |
| 47.3–66.9s | `designs` | There are two designs. In one, the owner pays every month, for a fixed death benefit. The interest rate can change, but never falls below a floor: here, three percent. In the other, the owner pays once. The rate is locked for fifteen years: here, at four point seven two percent. And the death benefit is the account itself. |
| 68.2–85.1s | `leave` | Leaving early costs money. A surrender charge starts at seven percent of the account, and is gone after ten years. The single-payment design adds a market value adjustment. If interest rates have gone up since the start, leaving pays less. If they have come down, it pays more. |
| 86.1–101.4s | `target` | The single payment can also come with a target. After the first year, the insurer keeps checking what the contract would pay out in yen. Once that reaches the target, here a hundred and ten percent of the payment, the contract switches to yen, and the gain is locked in. |
| 102.3–116.2s | `model` | Now, the model. FXWholeLife_JP_S is built with modelx, and it has two spaces. Data reads five input files, once. Projection takes a policy number, and projects that policy, month by month. |
| 117.2–135.3s | `month` | Everything happens in dollars. Take the first month of the sixth year. The premium comes in: two hundred and forty dollars. Three charges take out forty-nine, and interest adds twenty-eight. That gives the closing balance, and what a surrender would pay. Last come the exits: first deaths, then surrenders. |
| 136.3–154.0s | `yen` | Only then does the model turn to yen, and it uses three exchange rates, not one. Premiums convert at half a yen above the market rate. Benefits, at half a yen below. And the insurer's own expenses, at the market rate itself. The gaps add up to the insurer's fee for the exchange. |
| 154.9–163.8s | `repeat` | The closing balance opens the next month, and so on, for eight hundred and forty months, up to age one hundred and nine, where the mortality table ends. |
| 164.8–185.6s | `value` | First, the monthly design, in dollars. After twenty years, the policy is worth almost exactly what was paid in. Then it keeps growing, without another payment. The dots are one insurer's published values. Insurers rarely publish their charges, so lifelib worked them out from those dots. The fit is within two percent, over fifty years. |
| 187.1–205.8s | `paths` | Now the single payment, with a target, and three paths for the yen. If the exchange rate holds, the contract switches after four years and four months. If the yen gets weaker, after three years. If it gets stronger, after more than seven and a half. In dollars, nothing is different. Only the exchange rate decides. |
| 206.7–227.3s | `cash` | Last, the insurer's cash flows. With monthly premiums, money comes in for twenty years, and goes out for seventy. With a single payment, it all comes in at once, and soon leaves. Six in ten contracts are surrendered within four years, in line with what Japan's regulator has reported. Then the target is reached, and the rest switch to yen. |
| 229.2–236.9s | `end` | Foreign-currency whole life, opened up. You'll find the model, its specification, and its sources in jplib, part of lifelib. |

FXWholeLife_JP_S is spoken as “F X whole life, J P S”, and jplib as “J P lib”.

The policies on screen are model point 1, with a premium every month, and model point 3, with a single payment and a target. Of the three paths for the yen, one holds the exchange rate, and the stronger yen is the path that comes with jplib. The weaker yen is that path mirrored. `data.py` adds it in a temporary copy, and also model point 3 after interest rates have moved by one and by two points. The exchange rate in the scene on the target and the monthly rate in the scene on the two designs are made up, and the screen says so.

The two interest rates in the scene `currency` were offered on new contracts in Japan from 16 to 31 August 2026. They come from the product specifications of whole_life and fx_whole_life in jplib.

Figures: `FXWholeLife_JP_S` of lifelib 0.17.8, run with modelx 0.33.0.
