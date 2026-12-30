# Deferred Income Annuity: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 3 min 25 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–9.3s | `title` | A deferred income annuity turns savings into income for life, starting years from now. Here is how it works, and how lifelib models it. |
| 10.2–20.8s | `product` | Most deferred annuities are built around an account. This one has none. Each premium buys a slice of future income, and that slice is guaranteed from the day it is paid for. |
| 21.8–39.3s | `slices` | Take a woman of sixty, who wants an income from eighty. She pays a hundred thousand dollars, and it buys thirty-two thousand a year. At sixty-five, she adds fifty thousand, and it buys another twelve. The slices stack up: almost thirty-seven hundred dollars a month, for as long as she lives. |
| 40.3–54.4s | `wait` | Until then, the money is locked in. There is no cash value, no withdrawals, and no loans. If she dies first, her premiums are paid back, without interest. And once, she can move the start date, by up to five years, earlier or later. |
| 56.1–73.0s | `payout` | From eighty, a payment arrives every month. If she dies early, a cash refund returns what is left of her premiums. In under three and a half years, the payments have returned everything she paid in. And they keep coming. By a hundred, they add up to almost six times her premiums. |
| 73.9–87.1s | `model` | Now, the model. DIA_US_S is built with modelx, and it has two spaces. Data reads six input files, once. Projection takes a contract number, and projects that contract, month by month. |
| 88.1–111.6s | `price` | When a premium arrives, the model prices it. At eighty, a dollar a year for life is worth eight dollars sixty. Discount that for twenty years of interest, and for the chance of not living that long, and the price today is two dollars forty-three. Now take a dollar of premium. Six cents go to expenses and profit, and about sixteen to the death benefit. The rest buys income: thirty-two cents a year, for life. |
| 112.6–136.7s | `month` | Every month runs in the same order. Here are two, side by side: when the second premium arrives, and when the income starts. First, the chance that she is alive. Then a premium, if one is due, priced and added to her income. From eighty, a payment goes out. If she dies during the month, her premiums are paid back, or what is left of them. Then come expenses. And the chance of being alive moves on to the next month. |
| 137.7–151.9s | `repeat` | Repeat that for seven hundred and twenty months, up to age one hundred and twenty. There is no balance to roll forward. And there are no lapses: with no cash value, there is nothing to surrender. Only the chance of being alive moves on. |
| 152.9–165.5s | `pair` | Now run two contracts side by side. Same person, same premiums. One pays the premiums back, if she dies before eighty. The other pays nothing, and that buys twenty-one percent more income. |
| 166.4–180.5s | `move` | Or change the date. At seventy, she moves the start from eighty to eighty-five. The model reprices her income at equal value, and every payment is eighty-eight percent larger. If she lives to ninety-one, she comes out ahead. |
| 181.9–193.1s | `cash` | Last, every amount is weighted by the chance that it is paid. Out come the insurer's cash flows: two premiums, small death benefits for twenty years, and then the income, for decades. |
| 194.0–201.5s | `end` | Deferred income annuity, opened up. You'll find the model, its specification, and its sources in uslib, part of lifelib. |

DIA_US_S is spoken as “D I A, U S S”.

The contract on screen is model point 1 throughout, with model point 4 for the contract without a death benefit, and model points 3 and 13 for the change of start date. Points 3 and 13 compute their pricing factors from the mortality table, so their income starts from $44,107 a year, not from the $44,260 of point 1.

Figures: `DIA_US_S` of lifelib 0.17.8, run with modelx 0.33.0.
