# Guaranteed Universal Life: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 3 min 23 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–11.1s | `title` | Guaranteed universal life is built for one promise: a death benefit that lasts, even if the account runs out. Here is how it works, and how lifelib models it. |
| 12.1–29.7s | `product` | It starts as universal life. Premiums go into an account, and charges come out every month. But the account is kept thin. With age, the cost of insurance climbs, and the account runs dry. In ordinary universal life, the coverage would soon end, unless the owner pays more. |
| 30.7–44.6s | `shadow` | Here, a guarantee takes over. Beside the real account, the policy keeps a second one: the shadow account. It is only a measure. It never pays out. It has one job: as long as it stays above zero, the policy cannot lapse. |
| 45.6–57.9s | `terms` | Both accounts work the same way, but on different terms. The shadow account takes a smaller load from each premium. Its charges are lower, and its interest rate is higher. So it outlasts the real one. |
| 58.8–74.5s | `forgone` | So what happens when the real account is empty? Each monthly deduction takes whatever is there, and the insurer gives up the rest. It is not a loan. When the next premium arrives, it goes into the account as usual, and nothing from the past is taken back. |
| 75.5–91.8s | `exits` | The owner can also leave. A surrender pays the account, less a charge that fades to zero over fifteen years. And at two points, after twenty and twenty-five years, the owner can take back premiums instead: half, then all, up to forty percent of the face amount. |
| 92.7–106.3s | `model` | Now, the model. ULSG_US_S is built with modelx, and it has two spaces. Data reads eight input files, once. Projection takes a policy number, and projects that policy, month by month. |
| 107.2–132.8s | `month` | Every month, both accounts go through the same steps, side by side. Take the very first one. The premium goes in, less each account's load. Expense charges come out. Next comes the amount at risk, and the cost of insurance on it. Then a check: can the real account pay? If not, and the shadow account is still positive, the insurer gives up the shortfall. Interest is added. And the month ends with the test: is the shadow account above zero? |
| 133.8–155.9s | `long` | Repeat that for seven hundred and thirty-two months, up to age one hundred and twenty-one. This policy pays level premiums from age sixty. The account peaks at seventy-two, and first runs dry at eighty. The shadow account carries the policy for twenty-one more years. At a hundred and one, the guarantee fails, and after a short grace period, the policy lapses. |
| 156.8–173.3s | `solve` | So how much premium would it take to last for life? The model solves for it. Too little, and the shadow account runs out early. For this policy, the answer is about ten thousand, eight hundred dollars a year. Pay just two percent less, and the guarantee ends at a hundred and one. |
| 174.3–190.7s | `cash` | Last, the insurer's cash flows, weighted by the chance that the policy is still in force. Premiums come first. Most claims come decades later. And few owners give up a guarantee like this, so the model keeps lapses low, and lower still when the account is empty. |
| 191.6–199.4s | `end` | Guaranteed universal life, opened up. You'll find the model, its specification, and its sources in uslib, part of lifelib. |

ULSG_US_S is spoken as “U L S G, U S S”.

The policy on screen is model point 2.

Figures: `ULSG_US_S` of lifelib 0.17.8, run with modelx 0.33.0.
