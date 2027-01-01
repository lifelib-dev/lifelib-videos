# Occupational Disability: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 48 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–13.9s | `title` | About one in four people in Germany will, at some point, be too ill or injured to do their job. Occupational disability insurance can pay them an income. Here is how it works, and how lifelib models it. |
| 14.8–28.7s | `job` | Take a woman of thirty, who works in an office. If illness or injury takes away half of what she did there, for six months or more, the policy pays her fifteen hundred euros a month. It doesn't matter that she could still do another job. |
| 29.6–43.0s | `state` | The state is much stricter. For its pension, any job counts. A surgeon who loses the use of one hand could still do other work, six hours a day. So the state pays nothing. A policy like hers pays in full. |
| 43.9–54.0s | `until` | While she is in claim, she pays no premiums, and the benefit rises by two percent a year. It goes on until she can work again, dies, or turns sixty-seven. |
| 55.0–67.7s | `back` | And if she recovers? By law, the insurer has to pay for three more months. Her policy adds six months' benefit, in one sum, to help her start again. Then she pays her old premium, and is covered as before. |
| 68.6–81.0s | `price` | The price depends a lot on the job. In an office, it's sixty-two euros a month. In a skilled manual trade, the same cover costs a hundred and eighty-two. And if she never claims, nothing comes back. |
| 81.9–96.8s | `prices` | Her contract shows two prices. Eighty-nine euros is the guaranteed maximum. Sixty-two is what she pays, because the insurer expects a surplus, and hands it back in advance. That discount can shrink, and then her premium goes up. |
| 97.8–110.8s | `model` | Now, the model. BU_DE_S is built with modelx, and it has two spaces. Data reads seven input files, once. Projection takes a policy number, and projects that policy, month by month. |
| 111.8–127.5s | `states` | A policy starts out active, and pays premiums. When a claim begins, it moves over here, and the insurer pays. After a recovery, it doesn't go straight back. First come the three months that the law asks for. Along the way, some people die, and some cancel. |
| 129.4–146.2s | `often` | How often does a claim begin? That climbs steeply with age: from about one in a thousand a year at thirty, to twenty-seven at sixty-six. A heavier job multiplies it, by up to four and a half. And one claim in five is turned down. All of these are stand-ins, for you to replace. |
| 147.2–162.0s | `length` | And how long does it last? In delib's table, a quarter recover in the first year, and then fewer and fewer. So the model keeps each month's new claims together. Every group has its own clock, for recoveries, and for the next rise in the benefit. |
| 163.0–179.0s | `premium` | The model also works out the price. It runs the policy a second time, on cautious assumptions: more claims, fewer recoveries, and nobody cancels. Then it finds the premium that just covers the benefits and the costs. That is the guaranteed maximum. |
| 179.9–193.3s | `month` | Every month runs in the same order. Take a hundred thousand policies, thirty years on. Forty-five thousand are active, and three thousand are in claim. First comes the money: premiums in, benefits and costs out. |
| 194.3–203.0s | `steps` | Then, people move. Twenty of the active die, seventy-six cancel, and fifty start a claim. In claim, nine die, and eighteen recover. |
| 204.0–212.7s | `repeat` | The next month starts from there. After four hundred and forty-four months, she is sixty-seven, and everything ends, even the benefits still being paid. |
| 213.7–227.9s | `fates` | Now follow a thousand policies, sold on the same day. More than half are cancelled along the way, and seventy people die. A hundred and fifteen claims begin. Forty-five end in recovery, and fifty run to the very last day. |
| 229.2–241.1s | `money` | Look at those claims alone. Almost four in five begin after fifty, and most of them are short. One in five begins earlier. Those can run for decades, and they take more than half of the money. |
| 242.5–257.5s | `cash` | What is left for the insurer? The first year is a loss, because selling a policy costs money. Then, for twenty-one years, more comes in than goes out. From fifty-two on, the benefits use it up again. In the end, it comes out almost exactly even. |
| 259.2–274.5s | `whatif` | Now, what if thirty percent more claims begin? At sixty-two euros, the insurer would end up four thousand euros short, on every policy. So it would cut the discount. At seventy-seven euros, it breaks even again. That is why there are two prices. |
| 276.9–284.6s | `end` | Occupational disability, opened up. You'll find the model, its specification, and its sources in delib, part of lifelib. |

BU_DE_S is spoken as “B U, D E S”, and delib as “D E lib”.

The policy on screen is model point 1, a woman with an office job (class 1). delib also ships her in a manual trade (class 4), as point 3. Her prices in the other three classes come from runs that `data.py` makes in a temporary copy of the model. So does the last scene, in which 30% more claims begin while the premium stays as it is.

delib's rates for the start and the end of a claim are stand-ins, and so are the margins with which the premium is worked out.

The thousand policies are drawn one by one so that their numbers follow the model's expected counts. The office worker's day, the claim that begins at 35 and the surgeon are examples.

Facts from outside delib, checked on 1 January 2027: one person in four (German Association of Actuaries, DAV, press slides of 8 July 2021), the state's pension for reduced earning capacity (§ 43 SGB VI), the three months after a recovery (§ 174 VVG), and the rare cases in which the guaranteed maximum can rise (§ 163 VVG).

Figures: `BU_DE_S` of lifelib 0.17.8, run with modelx 0.33.0.
