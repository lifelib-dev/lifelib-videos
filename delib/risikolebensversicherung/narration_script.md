# Term Life in Germany: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 32 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–11.6s | `title` | In Germany, term life insurance usually comes with two premiums: the most you can ever be charged, and what you actually pay. Here is how it works, and how lifelib models it. |
| 12.6–28.5s | `product` | Take a man of thirty-five, covered for twenty-five years. If he dies in that time, the policy pays three hundred thousand euros. It pays once, and ends. If he lives to sixty, nothing comes back. And if he stops paying along the way, he gets little or nothing. |
| 29.5–40.5s | `shapes` | Here, the sum insured stays level. But it can also fall by the same amount every year. Or it can follow a mortgage: slowly at first, then faster, down to nothing at the end. |
| 41.5–60.6s | `two` | Now, the two premiums. The most he can ever be charged is twelve hundred and seventy-five euros a year. In German, that is the Bruttobeitrag, and it is guaranteed for all twenty-five years. But his bill, the Zahlbeitrag, is only seven hundred and thirty-three. That is a discount of more than forty percent. |
| 63.1–83.0s | `why` | Why such a gap? A price that has to hold for twenty-five years is set with caution. For every four deaths expected, this one allows for nine. If fewer people die than that, money is left over. By law, at least ninety percent of it goes back to the policyholders. In term life, they usually get it right away, as that discount. |
| 84.4–96.5s | `rise` | But only the maximum is guaranteed. The insurer sets the discount again every year. If it shrinks, the bill goes up, for the same cover. And if it disappears, he pays seventy-four percent more. |
| 97.9–117.6s | `model` | Now, the model. RLV_DE_S is built with modelx, and it has two spaces. Data reads six input files, once. Projection takes a policy number, and projects that policy, month by month. Fourteen sample policies cover all three shapes, and options like a second life, or monthly payments. |
| 118.5–137.5s | `tariff` | German insurers don't publish their rates, so the model works out both premiums itself. First, the maximum: cautious death rates, one percent interest, and the insurer's costs. Almost half of that price is for deaths that no one expects. Take ninety percent of that part off again, and what is left is the bill. |
| 138.5–146.3s | `rates` | Then the projection starts, and the caution is gone. It uses the death rates that the insurer really expects, for a man of his age. |
| 147.6–172.8s | `month` | Every month runs in the same order. Take the very first one. The premium for the whole year comes in. Setting up the policy and running it costs a hundred and eighty-nine euros. Commission takes two percent of all twenty-five premiums, up front. Then the claims: the chance of dying that month, times the sum insured, is about fifteen euros. Last come the lapses. And ninety-nine and a half percent of the policies go on to the next month. |
| 173.7–184.8s | `repeat` | The next month starts from there. And so it goes, for three hundred months. The premium comes in once a year, and the claims go on in between. Then the cover stops, and so does the model. |
| 185.8–196.8s | `thousand` | Now follow a thousand policies, all sold on the same day. More than half lapse. Four hundred and thirty-one reach the end, and simply stop. Only thirty-three ever pay a claim. |
| 197.8–219.6s | `cash` | Next, the insurer's cash flows. The first year is an outlay: commission and set-up costs outweigh the premium. Then, for twelve years, money is left over. But it isn't profit yet. Claims grow with age, and the premium doesn't. From year fourteen on, more goes out than comes in. In all, before interest, this policy loses six hundred and forty-five euros. |
| 221.1–240.0s | `pair` | Now the same policy, for a woman. Since the end of 2012, new policies have to cost men and women the same. So her premium is equal to his, to the cent. But at every age, she is half as likely to die, and the insurer is left with over four thousand euros. The price is made for a mix of both. |
| 241.7–259.3s | `double` | And if more people die than expected? Double every death rate, and run the model again. Now that mix loses more than five thousand euros a policy. But the insurer can take the discount away. At the maximum premium, over three thousand euros are left. That is what the gap is for. |
| 261.5–268.8s | `end` | Term life in Germany, opened up. You'll find the model, its specification, and its sources in delib, part of lifelib. |

delib is spoken as “D E lib”, and RLV_DE_S as “R L V, D E S”. The two German words, Bruttobeitrag and Zahlbeitrag, are each said once. After that they are “the maximum” and “the bill”.

The policies on screen are model points 1 and 2, a man and a woman of 35 with €300,000 of level cover for 25 years. The two falling shapes are those of points 4 and 5. German insurers don't publish their rates, so both premiums are worked out by the model on delib's illustrative rates, and are not market prices. That the price allows for nine deaths where four are expected is delib's assumption too. The published pair of premiums, €18.21 and €8.20 a month, is the specimen policy cited as [S2] in delib's `sources.md`.

Two runs are not part of delib, and the screen says so. For the scene “What the gap is for”, `data.py` doubles every expected death rate (`mort_be_factor = 2`), and then takes the discount away as well (`decl_scale = 0`). The results are averages of points 1 and 2. The cut in the discount in “What is guaranteed, and what isn’t” is an example, and the picture that opens “Where the discount comes from” is a sketch.

In the first month the claim is worked out on €291,000, which is the sum insured less 3%. delib takes that off for the exclusion in the first three years (section 161 of the insurance contract act, VVG). The thousand policies are whole numbers that follow the model's counts.

Figures: `RLV_DE_S` of lifelib 0.17.8, run with modelx 0.33.0.
