# Nursing Care Insurance: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 2 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–9.8s | `title` | Nursing care insurance pays when someone can no longer manage daily life alone. Here is how it works in Japan, and how lifelib models it. |
| 10.7–30.3s | `grades` | In Japan, public insurance covers long-term care from age forty. It provides care, not cash. Whoever needs it is assessed by their city or town, and given one of seven grades: two support levels, then five care levels. Private insurance borrows that scale. When someone reaches a set grade, it pays cash. |
| 31.2–51.1s | `ladder` | Take a man of sixty. His policy works like a ladder. At care level one, his premiums stop, for good. At care level two, he receives three million yen, once. And at care level three, yearly payments begin: six hundred thousand yen each, for as long as he lives, up to ten times. With the tenth payment, the contract ends. |
| 52.0–70.9s | `price` | For that, he pays eleven thousand five hundred yen a month, and the price never rises. In his sixties and seventies, that is more than the risk costs. From eighty, it is less. So the early years pay for the late ones. But there is no cash value. If he stops paying, or dies without needing care, nothing comes back. |
| 71.9–85.3s | `model` | Now, the model. LTC_JP_S is built with modelx, and it has two spaces. Data reads five input files, once. Projection takes a policy number, and projects that policy, month by month. |
| 86.3–104.0s | `count` | How likely is care? The government publishes a count. Between sixty-five and seventy-four, about four people in a hundred have a grade. From seventy-five, it is thirty-one. The model draws a curve through those two figures, and splits it by grade. About half are at care level two or above. |
| 105.6–129.8s | `flow` | But a count says how many people are in care. The model needs to know how many enter it. Think of a tank. The count is the level. People flow in as they come to need care, and drain out, because those in care die sooner. So the flow in has to cover both: the rise, and the drain. At seventy, that makes about half a percent a year. At ninety, it is more than eleven percent, and three quarters of that only makes up for the drain. |
| 130.8–143.9s | `month` | Every month runs in the same order. Take a thousand of these policies, twenty-five years on. A hundred and twenty-six are left. Eighty-eight still pay their premiums. The other thirty-eight are in care, and pay nothing. |
| 144.8–163.5s | `steps` | Running costs go out. Then the claims: lump sums for those who have just reached care level two, and the yearly payments now due. Next come the deaths, at almost three times the usual rate for those in care. Then the lapses, only among those who still pay. And any contract that has made its tenth payment ends. |
| 165.7–173.4s | `repeat` | What is left opens the next month. And so it goes, for six hundred and eighty-four months, up to age one hundred and sixteen. |
| 174.3–178.2s | `thousand` | Now follow those thousand policies from the first day to the last. |
| 180.5–200.6s | `fates` | In the end, six hundred and four have lapsed, most of them within ten years. Two hundred and forty-five people have died without reaching care level one. That leaves a hundred and fifty-one. A hundred and twelve get the lump sum. Seventy-eight go on to yearly payments, and receive four or five, on average. Only twelve receive all ten. |
| 202.0–215.6s | `cash` | Last, the insurer's cash flows. The first year is an outlay: commission and set-up costs outweigh the premium. Then, for almost twenty years, more comes in than goes out. At eighty, the claims overtake the premiums. |
| 216.6–228.4s | `lapse` | In total, claims take about a third of the premiums. But that depends on how many people leave. Switch the lapses off, and almost three times as many reach care. Then the claims take more than half. |
| 230.7–238.1s | `end` | Nursing care insurance, opened up. You'll find the model, its specification, and its sources in jplib, part of lifelib. |

LTC_JP_S is spoken letter by letter, “L T C, J P S”, and jplib as “J P lib”.

The policy on screen is model point 1. For the run without lapses, `data.py` sets the lapse rates to zero in a temporary copy of the model. jplib does not ship that run.

The share of people with a grade is the count of Japan's Ministry of Health, Labour and Welfare for 31 March 2024, as cited in jplib's `sources.md`. The care times in the scene “Seven grades of care” are from the ministry's page on the assessment: https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/hukushi_kaigo/kaigo_koureisha/nintei/gaiyo2.html

The man in the scene “A ladder of benefits” is an illustration. The thousand policies are drawn one by one so that their numbers follow the model's expected counts.

Figures: `LTC_JP_S` of lifelib 0.17.8, run with modelx 0.33.0.
