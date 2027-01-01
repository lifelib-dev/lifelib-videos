# Survivor Income Term: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 3 min 39 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–10.0s | `title` | Survivor income term is life insurance that pays like a salary: every month, not all at once. Here is how it works, and how lifelib models it. |
| 10.9–28.7s | `product` | Take a man of thirty, covered up to age sixty-five. If he dies in that time, his family receives a hundred and fifty thousand yen a month, until the cover would have ended. If he lives, nothing comes back. There is no cash value. So it costs little: two thousand five hundred and sixty-five yen a month. |
| 29.6–48.0s | `fall` | The earlier he dies, the longer the income lasts. In the first month, that is sixty-three million yen in all. At forty-five, thirty-six million. At sixty, nine. Every month that passes takes one payment away. And that suits a family: as the children grow up, there is less left to provide for. |
| 49.0–63.3s | `level` | It also keeps the premium low. His chance of dying climbs almost fourteen-fold by the end. But there is less and less left to pay. So the cost of the risk never even doubles, and one level premium can last for thirty-five years. |
| 64.2–77.2s | `guarantee` | But what if he dies just before the end? One or two payments would be little help. So at least two years are guaranteed, even past the end of the cover. A death in the very last month still pays three point six million yen. |
| 78.1–90.5s | `claim` | Once the income starts, the premiums stop. And nothing cuts it short: if the person receiving it dies, the heirs get the rest. Or the family can take it all at once: a little less, because it comes early. |
| 91.5–104.9s | `model` | Now, the model. IncomeTerm_JP_S is built with modelx, and it has two spaces. Data reads four input files, once. Projection takes a policy number, and projects that policy, month by month. |
| 105.8–120.2s | `month` | The model keeps two counts: the policies in force, and the incomes in payment. Take a hundred thousand policies, twenty-five years in. Twenty-five thousand are still in force, and pay their premiums. Then, five of the insured die. |
| 120.5–135.7s | `paid` | Those five policies leave the first count, and their incomes join the second. So a thousand and ten families are paid this month: a hundred and fifty-one million yen. About a hundred policies lapse, and nothing is paid. The rest go on to the next month. |
| 136.7–152.6s | `repeat` | Month after month, the first count shrinks. The second one grows, because no income stops before its last payment. After four hundred and twenty months, the cover ends. But the model keeps going, for another twenty-three, until the last guaranteed payment is made. |
| 153.5–170.3s | `thousand` | Now follow a thousand policies, all sold on the same day. In thirty-five years, eight hundred and thirty-nine lapse, and a hundred and forty-four run to the end. Only seventeen end in a claim. But those families are paid twenty-six million yen each, on average. |
| 171.2–190.9s | `cash` | Out come the insurer's cash flows. Premiums come in early, and shrink as policies lapse. The incomes add up, and in year nineteen, they overtake the premiums. So early premiums pay for incomes decades later, and interest matters. Without it, this policy loses money. At two percent a year, it almost breaks even. |
| 191.8–207.0s | `whatif` | Change one input, and run it again. A guarantee of five years, instead of two, adds just three percent to the incomes paid. If every family takes the lump sum, the total falls by seven. But for a smoker in average health, it almost doubles. |
| 208.0–215.6s | `end` | Survivor income term, opened up. You'll find the model, its specification, and its sources in jplib, part of lifelib. |

IncomeTerm_JP_S is spoken as “income term, J P S”.

The policy on screen is model point 1: a man of 30, a non-smoker in good health, covered to 65, with an income of ¥150,000 a month and two years guaranteed. `data.py` adds four model points in a temporary copy of the model. One is the same policy, sold a hundred thousand times, for the month and its repetition. The other three each change one input, for the last scene.

In “A thousand policies”, the 839 lapses and the 17 deaths are spread over the months as the model expects them. In “The insurer’s cash flows”, `data.py` adds the interest, because the model projects cash flows without any.

Figures: `IncomeTerm_JP_S` of lifelib 0.17.8, run with modelx 0.33.0.
