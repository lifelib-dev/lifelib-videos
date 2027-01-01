# Pension Annuity: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 3 min 52 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–8.8s | `title` | In the UK, a pension annuity turns a pension pot into an income for life. Here is how it works, and how lifelib models it. |
| 9.8–32.9s | `product` | Take a man of sixty-five, with a hundred and thirty-three thousand pounds in his pension pot. He can take a quarter of it in cash, tax-free. The rest, a hundred thousand pounds, buys the annuity. In return, he gets an income for as long as he lives. It starts at five thousand four hundred pounds a year. But after thirty days, there is no way back. The terms are fixed for good, and there is nothing to cash in. |
| 33.8–59.6s | `grow` | He has some choices to make first. Should the income grow? It can stay level, or rise by a fixed rate: here, three percent a year. Or it can follow RPI, the retail prices index. If prices fall, as they did in 2009, it is frozen, until the index passes its old peak. Another version caps each rise at five percent. In 2022, prices rose by more than twelve. And the more an income can grow, the lower it starts. |
| 61.3–69.9s | `half` | What happens when he dies? On its own, the annuity just stops. So he can add an income for his wife: here, half of his, for the rest of her life. |
| 71.2–91.7s | `early` | And if he dies early, say, in the second year? He can cover that too, in one of two ways. Value protection pays a lump sum: here, half of the price, less the payments so far. That is forty-three thousand pounds. Or a guarantee period keeps the full income going: here, for ten years from the start. Her half then follows, or runs alongside. |
| 93.0–112.6s | `health` | In life insurance, poor health costs more. Here, it pays more. Smokers, and people with a serious illness, tend to live shorter lives. So the same money buys them a higher income: here, seven thousand nine hundred pounds a year, instead of six thousand six hundred and fifty-seven. It is called an enhanced annuity. |
| 113.5–130.2s | `model` | Now, the model. PA_UK_S is built with modelx, and it has two spaces. Data reads two input files, once. Projection takes a contract number, and projects that contract, month by month. There is no file for people who cancel, because nobody can. |
| 131.2–156.5s | `month` | Every month runs in the same order. Take one from year six, when he is seventy. A quarterly payment is due: one thousand five hundred and sixty-five pounds. With a chance of ninety-four percent, he is alive, and draws it in full. If he has died, and she is alive, she draws half. And if he dies in this very month, value protection still pays twenty-one thousand pounds. The model multiplies each amount by its chance, and adds the expenses. |
| 157.4–169.5s | `repeat` | The next month starts from there. And so it goes, for six hundred and thirty-six months, until she would turn a hundred and fifteen. Bit by bit, his full income gives way to her half, and her half to nothing. |
| 170.4–189.6s | `cash` | Out come the insurer's cash flows. The income rises every year, but fewer people are left to draw it. For twenty-one years, the payments grow. Then they fade away. In all, the insurer expects to pay two hundred and fifty-nine thousand pounds, for the hundred thousand it was given. Investments have to earn the rest. |
| 190.6–203.1s | `match` | That is easier when nobody can cash in early. The insurer can buy bonds that pay out as the payments fall due, and hold them to the end. UK rules give credit for that. It is called the matching adjustment. |
| 204.4–220.2s | `longer` | One risk remains: that people live longer than expected. The model lets death rates fall by one and a quarter percent a year. If they fell twice as fast, each of the two would live about two years longer, on average. And the insurer would pay out an eighth more. |
| 221.1–228.3s | `end` | The pension annuity, opened up. You'll find the model, its specification, and its sources in uklib, part of lifelib. |

uklib is spoken as “U K lib”, and PA_UK_S as “P A, U K S”.

The contract on screen is model point 2: a man of 65 who pays £100,000 for £5,400 a year, paid quarterly and rising by 3% a year, with half for his wife of 62 and value protection of half the price. The pot of £133,333 is that price before a quarter is taken in cash. The early death in the second year is model points 1, 3 and 4, which are the same contract with the death given. The incomes of £6,657 and £7,900 are model points 5 and 8. All of these are example figures, not quotes, and the last two are not paid on the same day of the month. Notes on screen say so.

Two runs are not part of uklib. The chart of past inflation gives the model's own formulas the retail prices index of each September from 2006 to 2026 (Office for National Statistics, series CHAW, under the Open Government Licence v3.0), where uklib assumes 3% a year. All four incomes start at £5,400 there, so that their growth compares. The last scene lets death rates fall by 2.5% a year instead of 1.25%. Both are labelled on screen.

The cancellation period, the limit on tax-free cash, the rules for RPI and for the cap, the two kinds of cover for an early death, and the matching adjustment are in the `product-spec.md` and `sources.md` of the product in uklib.

Figures: `PA_UK_S` of lifelib 0.17.8, run with modelx 0.33.0.
