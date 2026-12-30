# Fixed Indexed Annuity: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 3 min 53 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–9.4s | `title` | A fixed indexed annuity links savings to a stock index, and can pay an income for life. Here is how it works, and how lifelib models it. |
| 10.4–22.9s | `deposit` | It begins with a single payment: here, a hundred thousand dollars, at age sixty-two. The insurer adds a seven percent bonus. But the bonus has to be earned: ten percent of it each year, over ten years. |
| 23.9–42.4s | `credit` | The money is not invested in stocks. But once a year, it earns interest that follows a stock index. If the index rises twelve percent, a cap stops the credit at five and a quarter. If it falls, a floor holds the credit at zero. And if it rises three percent, the account is credited all three. |
| 45.0–62.1s | `base` | The lifetime income is an optional rider. It adds a second number beside the account: the benefit base. It is not money. It only sets the size of the income. In this design, it grows every year by five percent of the payment, plus one and a half times the interest credited. |
| 63.1–72.4s | `charge` | The rider has a price: just under one percent of the benefit base, every year, taken out of the account. So as the promise grows, the charge grows with it. |
| 73.4–87.6s | `income` | When the owner is ready, the income begins. The age sets the rate: at seventy, five point two percent of the benefit base, every year, for life. The payments come out of the account. But if the account runs out, the insurer keeps paying. |
| 88.5–105.1s | `leave` | Leaving early has a cost: a surrender charge that fades to zero over ten years, the part of the bonus not yet earned, and an adjustment for interest rates. But there is always a guaranteed minimum. And if the owner dies, the whole account is paid out, with no charges. |
| 106.0–119.3s | `model` | Now, the model. FIA_US_S is built with modelx, and it has two spaces. Data reads seven input files, once. Projection takes a contract number, and projects that contract, month by month. |
| 120.2–139.5s | `month` | The contract moves once a year, on its anniversary, and always in the same order. Take the eighth one. The index is up seven percent, so the cap applies, and the credit is about sixty-six hundred dollars. The rider charge takes out about seventeen hundred. And the benefit base grows to a hundred and ninety-one thousand. |
| 140.5–152.9s | `begin` | The owner is seventy now, so the income begins: just under ten thousand dollars a year, for life. That leaves about a hundred and twenty thousand in the account. And the contract moves into its income phase. |
| 153.8–164.8s | `repeat` | In the months between, the account stands still. But some owners die, and some leave. So the model counts the contracts still in force, every month, up to age one hundred and twenty-one. |
| 165.8–183.0s | `life` | Now follow this contract for life. The account grows slowly, while the benefit base climbs. At seventy, the income begins, and the account drains. At eighty-four, it is empty. But the income does not stop. From here, the insurer pays it, for as long as the owner lives. |
| 183.9–201.7s | `pair` | But it matters how the account runs out. Say the owner takes five percent more than the guaranteed amount, every year. Each time, the excess shrinks the benefit base. This account is empty at eighty-four, too. But this time, the owner emptied it. So the guarantee is lost, and the payments stop. |
| 202.7–220.7s | `cash` | Last, every amount is weighted by the chance that the contract is still in force. Out come the insurer's cash flows: one premium in, then decades of income, surrenders, and death benefits out. Few owners give up a guarantee like this. So when the account runs dry, four in ten are still there. |
| 221.6–229.2s | `end` | The fixed indexed annuity, opened up. You'll find the model, its specification, and its sources in uslib, part of lifelib. |

FIA_US_S is spoken as “F I A, U S S”.

One contract runs through the whole video: the specification's example, a man of 62 paying $100,000 and taking the income from age 70, on the model's own index path `growth`. No model point has exactly that combination, so `data.py` takes model point 9 and moves its `income_start_age` from 85 to 70; the screen says “Projection[9], income from 70”. The contract that takes 5% too much is the same one with `utilization_intensity` at 1.05, and the contract without the income rider is model point 6 as it is.

Figures: `FIA_US_S` of lifelib 0.17.8, run with modelx 0.33.0.
