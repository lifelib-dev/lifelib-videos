# Variable Universal Life: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 3 min 42 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–9.4s | `title` | Variable universal life is life insurance, with an account invested in the markets. Here is how it works, and how lifelib models it. |
| 10.3–25.4s | `product` | It is built like universal life: flexible premiums go into an account, and the account pays for the coverage. But in universal life, the insurer declares an interest rate. Here, the owner chooses the funds, and takes the investment risk. |
| 26.4–40.0s | `accounts` | The money is split between subaccounts, held apart from the insurer's own assets, and each one invests in a fund. This design has two: equity, and bond. There is also a fixed option, which earns a declared rate. |
| 41.0–55.2s | `charges` | Charges come out in three places. A load, from each premium. A monthly deduction, for the policy fees and the cost of insurance. And a small slice of the funds themselves, for fund expenses, and the insurer's risk charge. |
| 56.1–69.0s | `risk` | The cost of insurance is a rate, times the amount at risk: the gap between the death benefit and the account. Here, that gap moves with the markets. When the funds fall, the gap widens, and the insurance costs more. |
| 70.0–87.1s | `options` | The death benefit comes in two forms. Option A stays level. Option B pays the face amount, plus the account, so it moves with the funds. And if the account gets too close to the death benefit, a tax rule pushes the benefit up, so the policy still counts as life insurance. |
| 88.1–97.3s | `surrender` | If the owner leaves early, a surrender charge comes off the account. In this design, it steps down every year, and reaches zero after fourteen years. |
| 98.2–113.8s | `model` | Now, the model. VUL_US_S is built with modelx, and it has two spaces. Data reads ten input files, once, and one of them holds the market returns. Projection takes a policy number, and projects that policy, month by month. |
| 114.7–133.1s | `month` | Every month runs in the same order. Take a policy in its third year, with fifty thousand dollars in two funds. A premium of five hundred dollars adds four hundred and eighty, after the load. The death benefit is set, and the amount at risk follows. The monthly deduction takes a share from each fund. |
| 134.1–145.9s | `market` | Then the markets move. This month, equities gain one percent, and bonds lose half a percent. Fund charges come off, and the account closes at fifty thousand, four hundred and sixty-six dollars. |
| 146.8–155.5s | `repeat` | That closing balance opens the next month. So each month builds on the one before, for nine hundred months, through age one hundred and twenty-one. |
| 156.5–170.6s | `pair` | Now run the same policy through three markets. Same person, same premium, different returns. At six percent a year, the account outgrows the face amount, and lifts the death benefit with it. At four percent, it levels off. |
| 171.6–184.7s | `dry` | At two percent, the charges win. The amount at risk stays high, and the cost of insurance climbs with age. The account peaks at seventy-four, and at ninety-one, it runs dry. The model flags the shortfall. |
| 185.7–197.3s | `cash` | Last, every amount is weighted by the chance that the policy is still in force, after deaths and lapses. Out come the cash flows: premiums in, and claims, surrenders, and expenses out. |
| 198.2–209.8s | `net` | But most of that money comes out of the account itself. So the model adds a second view, the insurer's own: the charges it collects, against the amount at risk it pays on death, and its expenses. |
| 210.8–218.5s | `end` | Variable universal life, opened up. You'll find the model, its specification, and its sources in uslib, part of lifelib. |

VUL_US_S is spoken as “V U L, U S S”.

The policies on screen are model points 2 and 3. In the three-markets scene the 6% case is model point 2 as shipped; the 4% and 2% return paths are not in uslib and are added by `data.py` in a temporary copy. The market lines in the opening, product, subaccount and death benefit scenes are illustrations.

Figures: `VUL_US_S` of lifelib 0.17.8, run with modelx 0.33.0.
