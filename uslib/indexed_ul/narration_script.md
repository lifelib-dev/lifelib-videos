# Indexed Universal Life: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 3 min 32 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–10.2s | `title` | Indexed universal life links a life insurance account to the stock market, without investing it there. Here is how it works, and how lifelib models it. |
| 11.2–26.8s | `base` | It starts as universal life. Flexible premiums go into an account, charges come out every month, and the account sits behind a death benefit. What changes is the interest. Instead of a rate the insurer declares, it follows a stock index. |
| 27.7–44.3s | `credit` | The index here is the S&P 500, measured from one point to the next, a year apart. If it rises six percent, the account is credited six. If it rises twelve, a cap stops the credit at ten. And if it falls fifteen, a floor holds the credit at zero. |
| 45.3–56.3s | `cap` | So the owner gives up the best years, to be spared the worst ones. And the cap can move. The insurer can reset it each time new money goes in, though never below a guaranteed two percent. |
| 57.3–65.7s | `floor` | But the floor protects the credit, not the account. Charges still come out every month. So in a year when the index falls, the account can shrink. |
| 66.6–81.4s | `segments` | Money joins the index in segments. Once a month, whatever is waiting in a fixed account is swept into a new segment, with its own starting level, and its own twelve months. When a segment matures, it earns its credit, and rolls into the next one. |
| 82.3–94.8s | `rest` | The insurance around it is standard universal life: a cost of insurance on the amount at risk, a death benefit that is level or increasing, and a surrender charge that fades away over ten years. |
| 95.8–109.1s | `model` | Now, the model. IUL_US_S is built with modelx, and it has two spaces. Data reads seven input files, once. Projection takes a policy number, and projects that policy, month by month. |
| 110.1–134.2s | `month` | Every month runs in the same order. Take the first anniversary. The second premium adds nine thousand, three hundred and ten dollars, after the load. The first segment matures, with a credit of five hundred and nineteen. The death benefit sets the amount at risk. The monthly deduction takes out a hundred and eighteen. And what is left, about seventeen thousand, eight hundred dollars, is swept into a new segment. |
| 135.2–148.6s | `repeat` | And so it goes for nine hundred and twelve months, up to age one hundred and twenty-one. With a yearly premium, one segment runs at a time. With monthly premiums, the model tracks twelve at once, each with its own start. |
| 149.5–166.1s | `pair` | Now run two policies side by side. Same person, same premium. One stays in the fixed account, at four and a half percent. The other follows an index that grows a steady six point four percent a year. By age eighty-five, it holds about two thirds more. |
| 167.0–186.5s | `path` | But a real index is never that steady. In the model, the index is a single formula, so swap in a bumpy path, with the same average growth. The cap trims the good years, the floor catches the bad ones, and the average credit drops to just over five percent. By eighty-five, the account is over a quarter smaller. |
| 187.5–199.8s | `cash` | Last, every amount is weighted by the chance that the policy is still in force, after deaths and lapses. Out come the insurer's cash flows: premiums in, and claims, surrenders, and expenses out. |
| 200.8–208.4s | `end` | Indexed universal life, opened up. You'll find the model, its specification, and its sources in uslib, part of lifelib. |

IUL_US_S is spoken as “I U L, U S S”.

The policies on screen are model points 1, 3 and 4. The bumpy index is a made-up path, not market history: yearly volatility of 16%, scaled to the same average growth of 6.40% a year. It was picked as a typical draw, with an average credit equal to the mean of 20,000 such paths.

Figures: `IUL_US_S` of lifelib 0.17.8, run with modelx 0.33.0.
