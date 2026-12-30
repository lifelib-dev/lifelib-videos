# Universal Life: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 2 min 51 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–7.6s | `title` | Universal life is life insurance with an account inside. Here is how it works, and how lifelib models it. |
| 8.6–20.0s | `product` | In a traditional policy, the premium and the coverage are fixed together. Universal life pulls them apart. The owner decides how much to pay, and when, and the money goes into an account. |
| 20.9–36.1s | `flows` | Each premium goes in, less a small load. Every month, charges come out: a policy fee, a charge based on the face amount, and the cost of insurance. What is left earns interest, at a rate the insurer declares, but never below a guarantee. |
| 37.1–47.7s | `risk` | The cost of insurance is a rate, times the amount at risk: the gap between the death benefit and the account. The rate climbs with age. But as the account grows, the gap shrinks. |
| 48.7–66.4s | `options` | The death benefit comes in two forms. Option A stays level, so the account fills it up from inside. Option B pays the face amount, plus the account. And if the account gets too close to the death benefit, a tax rule pushes the benefit up, so the policy still counts as life insurance. |
| 67.4–74.7s | `surrender` | If the owner leaves early, a surrender charge comes off the account. In this design, it fades to zero over nine years. |
| 75.6–88.6s | `model` | Now, the model. UL_US_S is built with modelx, and it has two spaces. Data reads eight input files, once. Projection takes a policy number, and projects that policy, month by month. |
| 89.6–111.9s | `month` | Every month runs in the same order. Take the very first one. A premium of a hundred and fifty dollars leaves a hundred and forty-one after the load. The death benefit is set, and the amount at risk follows. The monthly deduction takes out about forty dollars. Interest adds thirty-three cents. And the account closes the month at a hundred and one dollars and eighty cents. |
| 112.8–122.3s | `repeat` | That closing balance opens the next month. So each month builds on the one before, for one thousand and thirty-two months, up to age one hundred and twenty. |
| 123.3–133.0s | `pair` | Now run two policies side by side. Same person, same premium, different option. Under option A, the amount at risk shrinks, and the account keeps growing. |
| 133.9–146.1s | `dry` | Under option B, the amount at risk never shrinks. The cost of insurance climbs with age, the account peaks at seventy-seven, and at ninety-one, it runs dry. The model flags the shortfall. |
| 147.0–159.3s | `cash` | Last, every amount is weighted by the chance that the policy is still in force, after deaths and lapses. Out come the insurer's cash flows: premiums in, and claims, surrenders, and expenses out. |
| 160.3–167.3s | `end` | Universal life, opened up. You'll find the model, its specification, and its sources in uslib, part of lifelib. |

UL_US_S is spoken as “U L, U S S”.

The policies on screen are model points 1 and 2.

Figures: `UL_US_S` of lifelib 0.17.8, run with modelx 0.33.0.
