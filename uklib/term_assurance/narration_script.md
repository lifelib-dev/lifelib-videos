# Term Assurance: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 6 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–10.1s | `title` | In the UK, term life insurance is known as term assurance, and it comes in three basic shapes. Here is how it works, and how lifelib models it. |
| 11.1–34.0s | `level` | Start with the simplest: level cover. Take a man of thirty-five, covered for twenty-five years. If he dies in that time, the policy pays a hundred and fifty thousand pounds. If he falls terminally ill, with less than a year to live, it pays the same amount early. Either way, it pays once, and ends. If he lives to sixty, nothing comes back. There is no cash value, and usually, no renewal. |
| 35.0–56.4s | `decreasing` | The second shape is made for a mortgage. The cover shrinks every month, just like the loan: here, one at six percent interest. After five years, it pays a hundred and thirty-five thousand pounds. After fifteen, eighty-six thousand. And once the loan is paid off, there is nothing left to cover. But if the real loan charges more, the cover can fall short. |
| 58.4–73.3s | `income` | The third shape is family income benefit. It pays a thousand pounds a month, from the claim to the end of the term. If he dies in the first month, that is three hundred payments. At fifty, it is a hundred and twenty. In the last month, just one. |
| 75.6–92.3s | `price` | All three have a level premium, guaranteed to the end. But what do they cost? UK insurers don't publish their rates: every price comes from a quote. So lifelib's sample policies use a round figure: twelve pounds a month, for each shape. Is that enough? The model can tell. |
| 93.3–113.3s | `model` | Now, the model. Term_UK_S is built with modelx, and it has two spaces. Data reads four input files, once. Projection takes a policy number, and projects that policy, month by month. Eight sample policies cover the three shapes, and options like a second life, or a cover that rises with inflation. |
| 114.2–140.8s | `month` | Every month runs in the same order. Take the very first one, of the level shape. The premium comes in. Setting up the policy costs a hundred and fifty pounds. Commission takes a year and a half of premiums, up front. Then the claims. One rate covers both death and terminal illness. Times a hundred and fifty thousand pounds, it comes to six pounds eighty-eight that month. Last come the lapses. And about ninety-nine percent of the policies go on to the next month. |
| 141.8–156.5s | `claims` | For the other shapes, only the claims are different. Decreasing cover pays what is left of the loan that month. For the income, the model keeps a second count: the incomes in payment. Every death adds one, and none is taken off before the term ends. |
| 157.7–167.0s | `repeat` | The next month starts from there. And so it goes, for three hundred months. Then the cover stops, and so does the model. No renewal, and no final payment. |
| 168.0–179.5s | `thousand` | Now follow a thousand policies, all sold on the same day. Almost seven hundred lapse. Two hundred and ninety reach the end, and simply stop. Only about twenty ever pay a claim. |
| 180.4–198.6s | `bills` | Those twenty claims are the same, whatever the shape. But the bill is not. With level cover, it more than doubles over the years. With decreasing cover, it stays flat for a while, and then fades away: in total, just over half as much. And the incomes pile up, until they all end on the same day. |
| 200.1–217.2s | `cash` | Last, the insurer's cash flows, for level cover. The first year is an outlay: set-up costs and commission outweigh the premium. For the next three, a little comes back. But from year five on, more goes out than comes in. So no: on these assumptions, twelve pounds is not enough. |
| 218.8–233.2s | `enough` | How much would be enough? Change the premium, and run the model again, until it just covers the claims and the costs. For level cover, that takes about twenty-seven pounds a month. For decreasing cover, seventeen. And for the income, twenty-three. |
| 235.4–242.2s | `end` | Term assurance, opened up. You'll find the model, its specification, and its sources in uklib, part of lifelib. |

uklib is spoken as “U K lib”, and Term_UK_S as “term, U K S”.

The policies on screen are model points 1, 2 and 3, the same man of 35 with each of the three shapes: £150,000 of level cover, £150,000 of decreasing cover at 6%, and £1,000 a month of family income benefit. Each runs for 25 years at £12 a month, a round figure set for the model and not a market price.

Two things are not part of uklib, and the screen says so. The premiums in the scene “How much is enough?” come from runs made for this video: `data.py` adds the same three policies at other premiums to a copy of the model, and finds the premium that brings the whole cash flow to zero, on uklib's illustrative rates, before interest and profit. The loan at 8% in the scene “Decreasing cover” is model point 2 with another `sched_rate`.

The thousand policies are whole numbers that follow the model's counts.

Figures: `Term_UK_S` of lifelib 0.17.8, run with modelx 0.33.0.
