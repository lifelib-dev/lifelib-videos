# Pension Savings in South Korea: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 29 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–9.7s | `title` | In Korea, pension savings insurance turns monthly premiums into an income for life. Here is how it works, and how lifelib models it. |
| 10.7–31.7s | `product` | Take a man of forty. Every month until sixty, he pays five hundred thousand won. For five more years, he pays nothing, and the money keeps growing. Then, from sixty-five, he gets an income for life: here, five hundred and sixty-four thousand won a month. The premiums are fixed. The income is not: it depends on the interest along the way. |
| 32.7–55.6s | `tax` | More than eight million Koreans have a pension savings plan. The main reason is tax. Each year, he gets sixteen and a half percent of his premiums back: almost a million won. In return, the state wants to see a real pension. Paid out bit by bit, from fifty-five on, the money is taxed at five and a half percent at most. Taken out early, it is taxed at sixteen and a half. |
| 56.6–79.0s | `account` | Where does the money go? Charges come out of each premium: four and a half percent in the first seven years, then three. The rest goes into an account, and earns a rate that the insurer declares every month: here, two point one five percent a year. It can fall, but never below a guaranteed minimum. By sixty-five, a hundred and twenty million won has grown to a hundred and sixty. |
| 80.0–98.6s | `leave` | What if he leaves early? If he dies, his family gets the account, and nothing more. If he cancels, he gets the account too. After a little more than four years, that is more than he has paid in. But now the tax takes sixteen and a half percent of all of it. In effect, his tax credits go back, along with a share of the growth. |
| 99.5–119.5s | `payout` | At sixty-five, the account becomes an income. First, a guarantee: it counts for at least what he has paid in. Then, a choice. Over ten years, it pays almost one and a half million won a month. For life, it pays much less, but it never stops. And if he dies in the first ten years, his family gets the rest of those payments. |
| 120.4–133.7s | `model` | Now, the model. Pension_KR_S is built with modelx, and it has two spaces. Data reads nine input files, once. Projection takes a contract number, and projects that contract, month by month. |
| 134.6–155.9s | `month` | Every month runs in the same order. Take the first month of his sixth year. A premium comes in, less the charges, and interest is added. Then come the exits: first deaths, then cancellations. Both are paid the same thing: the account. So until sixty-five, there is no life insurance here, only savings. What is left goes on to the next month. |
| 156.9–175.8s | `factor` | In month three hundred, the account becomes an income. The model divides it by a single number: the price of each won of yearly income. It depends on interest, and on how long people live. Insurers publish only a few numbers from their life tables, so lifelib built its own, to match a published example. |
| 176.7–195.9s | `repeat` | The model runs for nine hundred and seventy-two months, up to age one hundred and twenty. After sixty-five, nobody can cancel, and for ten years, the payments are due, whoever is alive. So it counts both: people, and contracts. The tax has a table of its own: it is between him and the state, not the insurer. |
| 196.9–217.0s | `thousand` | How many make it to the income? Start with a thousand contracts. In the model, four percent cancel in the first year, and fewer after that. Before the income starts, about three hundred and sixty-five cancel, and twenty-five die. Six hundred and ten make it. At the rates of ordinary savings, without the tax, it would be fewer than four hundred. |
| 217.9–237.5s | `rate` | What could change his income? Above all, the interest rate. At three percent all the way, he would get seven hundred and twenty-nine thousand won a month. At the guaranteed minimum, only three hundred and thirty-eight. The rate works twice: it grows the account, and it sets how much income the account buys. Next to that, the rest is small. |
| 238.5–257.7s | `cash` | Last, the insurer's cash flows. For twenty years, premiums come in, and more and more goes out to those who cancel. Then come decades of income: level for ten years, and then fading. In total, ninety-four million won comes in, and a hundred and sixty-one million goes out. Interest has to cover the difference. |
| 258.6–265.8s | `end` | Pension savings, opened up. You'll find the model, its specification, and its sources in krlib, part of lifelib. |

krlib is spoken as “K R lib”, Pension_KR_S as “pension, K R S”, and the currency, won, as “wahn”.

The contract on screen is model point 1: a man of 40 who pays ₩500,000 a month for 20 years, and takes an income for life from 65 with the first ten years guaranteed. Three more contracts run as krlib ships them: a woman in his place (model point 2), the guarantee at work (6) and a newer life table (7).

Five runs are not part of krlib, and the video says so on screen: his account paid out over ten years, a rate of 3% all the way, the guaranteed minimum rate all the way, twenty years guaranteed, and his contract at the cancellation rates of ordinary savings (krlib has these rates, but for model point 5).

The cancellation rates are krlib's assumptions, as no figures by year are public. The life table is krlib's too: it follows the few rates that two insurers publish, and matches a published example of the income that an account buys. The thousand contracts are whole numbers that follow the model's counts.

The tax rules and the number of savers are in the `product-spec.md` and `sources.md` of the product in krlib. The tax rates were checked again on 1 January 2027.

Figures: `Pension_KR_S` of lifelib 0.17.8, run with modelx 0.33.0.
