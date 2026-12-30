# Variable Annuity: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 3 min 57 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–10.4s | `title` | A variable annuity invests retirement savings in the markets, with an insurer's guarantees on top. Here is how it works, and how lifelib models it. |
| 11.3–30.9s | `product` | The savings go into an account. The owner chooses the funds, and takes the investment risk. The insurer adds guarantees. This contract has two: an income for life, and a minimum payment at death. Each is measured by a benefit base: a number on paper, not money in the account. When the markets fall, the base does not. |
| 31.8–46.0s | `income` | The income base starts at the premium. Every year without a withdrawal, it gains a six percent bonus. And on each anniversary, if the account is worth more, the base steps up to match. So gains are locked in, and losses are ignored. |
| 46.9–62.3s | `payout` | When the income starts, age sets the rate: four percent of the base at sixty, five and three quarters at seventy. That much can come out every year, for life. If the account runs out, the insurer keeps paying. But take out more, and the guarantee shrinks. |
| 63.2–75.7s | `death` | The death guarantee has its own base, growing six percent a year until age eighty. At death, the family gets the base or the account, whichever is higher. But if the account runs out, this promise ends. |
| 76.7–95.2s | `charges` | Charges pay for all this. Some are a percentage of the account: the insurer's asset charge, and the funds' own expenses. But the guarantee fees are a percentage of the bases. So when the markets fall, the account shrinks, and those fees do not. Leaving in the first seven years also costs a surrender charge. |
| 96.2–111.5s | `model` | Now, the model. VA_US_S is built with modelx, and it has two spaces. Data reads eight input files, once, and one of them holds the fund returns. Projection takes a contract number, and projects that contract, month by month. |
| 112.4–136.1s | `month` | Every month runs in the same order. Take the second anniversary, when everything happens. The funds earn one percent. The asset charge and fund expenses come off, then the quarterly guarantee fees. The account closes at a hundred and twelve thousand, five hundred dollars. The death base grows six percent. The income base gets its bonus. The account is still higher, so the base steps up to match. |
| 137.1–143.6s | `repeat` | Each closing balance opens the next month, for seven hundred and twenty months, up to age one hundred and twenty. |
| 144.6–166.0s | `life` | Here is one contract, for life. A hundred thousand dollars goes in at sixty. For ten years, charges take most of the growth, but the income base climbs by two thirds. At seventy, the income starts: about nine thousand, six hundred dollars a year. At seventy-nine, the account runs dry. From then on, the insurer pays, for as long as the owner lives. |
| 167.0–177.4s | `falling` | In a falling market, the account runs dry at seventy-one. But the income hardly changes: nine thousand, two hundred a year. The market's loss is now the insurer's. |
| 178.3–196.4s | `random` | But no one knows which market is coming. Here are four hundred random ones, with the same average growth. The income never drops below that level. The account runs dry anywhere from the early seventies to past a hundred. One path shows how the guarantee works. It takes many to show what it costs. |
| 197.4–212.9s | `cash` | Last, every amount is weighted by the chance that the contract is still in force. Owners with a valuable guarantee tend to stay, so the model lowers their surrender rate, by up to half. The premium flows back out, as surrenders, death benefits, and income. |
| 213.8–225.2s | `net` | But most of that is the owner's own money. The insurer's own view looks like this. Charges come in while the account lasts. When it runs dry, they stop, just as the income payments begin. |
| 226.2–233.4s | `end` | The variable annuity, opened up. You'll find the model, its specification, and its sources in uslib, part of lifelib. |

VA_US_S is spoken as “V A, U S S”. The benefit bases of the two guarantees (GLWB and GMDB) are called the “income base” and the “death base”.

The contracts on screen are model points 1, 3 (the falling market) and 4 (the excess withdrawal). The 400 random markets are not in uslib: `data.py` adds random swings to the return path of model point 1, in memory only, with a volatility of 16% a year for the equity fund and 5% for the bond fund, and leaves the average compound growth of each fund as it is. They show how the guarantee behaves; they do not value it. The bumpy market in the income base and death guarantee scenes is one of them (seed 165). The market lines in the opening and product scenes are illustrations.

Figures: `VA_US_S` of lifelib 0.17.8, run with modelx 0.33.0.
