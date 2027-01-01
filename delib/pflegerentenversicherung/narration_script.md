# Long-Term Care Annuity: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 34 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–11.3s | `title` | A long-term care annuity pays a monthly income when someone can no longer manage daily life alone. Here is how it works in Germany, and how lifelib models it. |
| 12.2–34.3s | `grades` | In Germany, care insurance is compulsory. When someone needs help, an assessor scores how much, and that leads to one of five care grades. The public scheme then pays a set amount for the grade, but not the full cost. In a nursing home, residents pay more than three thousand euros a month themselves in the first year, on average. A private annuity can help to close that gap. |
| 35.3–56.7s | `pays` | Take a woman of forty-five. She agrees on one amount: a thousand euros a month. At grade five, she gets all of it. At grade four, three quarters. At three, half. At two, thirty percent. And at grade one, nothing. The annuity follows her grade, up and down, for life. While it is paid, she pays no premiums. If she recovers, it stops, and the premiums start again. |
| 57.6–80.7s | `price` | For this, she pays about sixty-four euros a month, for life. The premium stays the same, while the risk climbs. In their early seventies, about one person in eight needs care. Past ninety, almost nine in ten. So the early years pay for the late ones. If she cancels, she gets little back: nothing in the first two years, and never more than seventy percent of her premiums. And there is no death benefit. |
| 81.7–94.7s | `model` | Now, the model. Pflege_DE_S is built with modelx, and it has two spaces. Data reads nine input files, once. Projection takes a policy number, and projects that policy, month by month. |
| 95.7–118.7s | `states` | It sorts people into six groups: the healthy, and the five care grades. Each month, some of the healthy come to need care. Most start at grade one or two, but a stroke can lead straight to grade three or higher. From there, people can move one grade up, one grade down, or die. Getting worse is more likely than getting better. And at grade five, the model assumes nine times the death rate of the healthy. |
| 119.6–134.8s | `mix` | Why keep the grades apart? People new to care would get thirty-eight percent of the agreed amount, on average. But many get worse. Across all the months in care, it is fifty-four percent. A model that used the first figure would miss thirty percent of the cost. |
| 135.7–154.8s | `basis` | The model also works out the price. It balances the premiums against the annuities and the costs, at one percent interest, on cautious assumptions: more people come to need care, fewer recover, and nobody cancels. The projection then switches to best estimates. The difference is the insurer's safety margin. |
| 155.8–167.4s | `month` | Every month runs in the same order. Take a thousand of these policies, thirty-five years on. The women are eighty now. Two hundred and seventy-seven are left, and ninety-two of them are in care. |
| 168.3–187.0s | `steps` | First, premiums come in: from the healthy, and from those at grade one. Then the annuities go out, grade by grade: four times as much, at this age. Then the costs. Next, people move: new cases, one grade up, one grade down. Then come the deaths. And last, the cancellations, only among the healthy. |
| 188.8–195.4s | `repeat` | What is left opens the next month. And so on, for seven hundred and eighty months, up to age one hundred and ten. |
| 196.3–200.4s | `thousand` | Now follow a thousand of these policies, from the first day to the last. |
| 202.8–220.4s | `fates` | About half are cancelled, most of them within ten years. A hundred and eighty-one women die without ever receiving an annuity. Three hundred and thirteen do receive one. It starts at seventy-six, on average, runs for almost six years, and adds up to about forty-two thousand euros each. |
| 221.8–241.1s | `cash` | Now the insurer's side. The first month is a loss, because the cost of the sale falls due at once. Then, for twenty-one years, more comes in than goes out. From sixty-six on, it is the other way round. In total, about a tenth more goes out than comes in. Interest closes the gap: one percent a year is enough. |
| 242.1–261.3s | `unisex` | One more thing. Women live longer than men, and need care for longer. But since the end of 2012, insurers in the EU must charge both the same price. For the same sixty-four euros, a man of forty-five is expected to receive only about half as much. So the insurer's result depends on who buys. |
| 263.1–270.6s | `end` | The long-term care annuity, opened up. You'll find the model, its specification, and its sources in delib, part of lifelib. |

delib is spoken “D E lib”, and Pflege_DE_S “PFLAY-guh, D E S”. The year 2012 is said “twenty twelve”.

The woman and the man are model points 1 and 2 as shipped, and every model figure is from a run that delib ships. The premium of €64.20 a month is the model's own: delib found no German price list for such a policy. The chances of needing care, of moving from grade to grade, of dying in care and of cancelling are delib's assumptions. So are the cancellation values, the costs and the margins in the price. German insurers share their surplus with their customers, and the model leaves that out.

The model counts who is in care, and not who has ever been paid an annuity. `data.py` works that out from the model's own monthly probabilities. The thousand policies are drawn one by one so that their numbers follow these expected counts. Those who are paid an annuity are shown dying in the order in which they were first paid, which the model does not say.

Two pictures are illustrations: the assessment that ends with 60 points, and the woman's course from 72 to 86.

Four facts are not in delib, whose pages were written before them, and were checked on 1 January 2027. The grades begin at 15, 30, 50, 70 and 90 points since that day (section 15 of the Eleventh Book of the Social Code, as amended by the act in BGBl. 2026 I no. 438). A grade that someone already has stays until a new assessment. Residents of a nursing home pay €3,364 a month themselves in their first year, on average, on 1 July 2026 (vdek, the association of substitute health funds). And 12% of the people aged 70 to 74, and 88% of those aged 90 and over, needed care in December 2025 (Federal Statistical Office, 17 December 2026).

Figures: `Pflege_DE_S` of lifelib 0.17.8, run with modelx 0.33.0.
