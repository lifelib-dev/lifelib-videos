# Endowment (Germany): narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 34 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–10.9s | `title` | In Germany, an endowment comes in two parts: an amount that's guaranteed, and a share of the surplus, which isn't. Here is how it works, and how lifelib models it. |
| 11.9–33.5s | `product` | A man of thirty-seven buys one for twenty-five years, with fifty thousand euros guaranteed. If he dies before sixty-two, his family gets it. If not, he does. He pays two thousand and four euros a year. In all, that's fifty thousand, too. So the guarantee gives him his money back, and covers his family on the way. Anything more comes from the surplus. |
| 35.0–55.6s | `surplus` | Where does that come from? The insurer invests his savings. It has promised one percent a year on them, but it usually earns more. So each year, it declares a rate: here, two point seven percent. That's the total, not an extra. The first one percent is the guarantee. The rest is surplus. It goes into a second account, and earns interest there. |
| 57.0–78.0s | `rate` | The guaranteed rate is fixed when he buys, for all twenty-five years. Today, the most the rules allow is one percent. In the late nineties, it was four. So an insurer has all of these policies side by side. If it declares two point seven, this one gets one point seven on top. One from the nineties gets nothing on top, but it keeps its four. |
| 79.6–99.1s | `costs` | Selling the policy costs money, above all commission. Here, that's one thousand two hundred and fifty-three euros, and it comes out of his savings first. So they start below zero, and the first premium fills the hole. But if he leaves early, the law takes his side: the insurer must count as if these costs were spread over five years. |
| 100.0–115.9s | `leave` | Even so, leaving early is expensive. There's also a deduction, of ten percent at first. After one year, he'd get back seven hundred and nine of his two thousand euros. After ten, it's still less than he paid in. Only after thirteen years is it more. |
| 117.4–128.2s | `tax` | If he stays to the end, there's a tax break. Only half of the gain is taxed, once the policy has run for twelve years, and he is sixty-two. That's why this one ends at sixty-two. |
| 129.7–144.8s | `stop` | And if he can't go on paying? He can stop, and keep the policy. Its value buys a smaller guarantee, with no more premiums. After ten years, that's twenty-one thousand four hundred euros, at sixty-two or when he dies. And it still earns surplus. |
| 145.8–159.1s | `model` | Now, the model. KLV_DE_S is built with modelx, and it has two spaces. Data reads seven input files, once. Projection takes a policy number, and projects that policy, on two clocks. |
| 160.0–177.5s | `year` | The first clock is the contract, and it ticks once a year. Take the twelfth anniversary. His savings opened the year at nineteen thousand seven hundred euros. Add the premium, less expenses, and one percent interest. Take off the cost of the cover. That makes twenty-one thousand seven hundred. |
| 178.5–191.6s | `credit` | One point seven percent of that is surplus: three hundred and sixty-nine euros, for the second account. If he left now, he'd get twenty-three thousand seven hundred and fifty-five, from both accounts, less the deduction. |
| 193.3–204.3s | `months` | The second clock is the money, and it ticks every month. A few owners die, and a few leave. What they get stands still between two anniversaries. And so it goes, for three hundred months. |
| 205.2–220.4s | `thousand` | Now follow a thousand of these policies. Forty-three end in a death claim, and four hundred and forty-one are paid out at sixty-two. But more than half, five hundred and sixteen, are given up before that, four out of five of them for less than was paid in. |
| 221.4–238.0s | `cash` | For each policy sold, the insurer takes in thirty-three thousand euros of premiums, over the years. Then, in a single month, it pays out almost twenty-nine thousand. In all, it pays out more than it takes in. So it has to earn the difference: about two and a half percent a year. |
| 239.4–260.7s | `whatif` | But part of that is its own choice. If it declares two point seven percent every year, he gets sixty-five thousand euros: two percent a year on his premiums. At one point two, it's fifty-two thousand. At zero, only the guarantee, and then the insurer has to earn just half a percent. So in bad times, the surplus gives way. The guarantee doesn't. |
| 262.7–270.0s | `end` | Endowments from Germany, opened up. You'll find the model, its specification, and its sources in delib, part of lifelib. |

The policy on screen is model point 1: a man of 37, €50,000 over 25 years, and a declared rate of 2.7% every year. When he stops paying after ten years, he is model point 11. Both run as shipped. Points 2, 9 and 10 are only named, in the scene on the model.

The last comparison is not a run that delib ships. Its scenarios "low" (1.2%) and "nil" (0%) are switched on for model point 1 in a temporary copy, and the screen says so. Two yearly returns are worked out in `data.py`: the owner's on his premiums, and the one at which the insurer's cash flows come out even.

Of a thousand policies, the model expects 43.6 to end in a death claim, 440.8 to be paid out at 62, and 515.7 to be given up. They are rounded so that they add up. How many leave, and when, is delib's own assumption, which the screen says too, and so is the deduction.

Three things come from outside delib's model. The highest guaranteed rates are those of its `deckrv_table.csv`, with the middle of 1994 and of 2000 as the dates of two changes (DAV, the actuaries' association). The 16.7 million classic endowments in force at the end of 2023 are from GDV, the insurers' association ("Die deutsche Lebensversicherung in Zahlen 2024"). The tax rule is § 20 (1) no. 6 of the Income Tax Act, for policies bought since 2012.

`KLV_DE_S` is spoken "K L V, D E S", and delib "D E lib".

Figures: `KLV_DE_S` of lifelib 0.17.8, run with modelx 0.33.0.
