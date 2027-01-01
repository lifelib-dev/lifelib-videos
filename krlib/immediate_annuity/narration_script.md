# Immediate Annuity (South Korea): narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 10 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–10.7s | `title` | In South Korea, an immediate annuity turns one payment into a monthly income, starting one month later. Here is how it works, and how lifelib models it. |
| 11.7–33.2s | `product` | Take a man of sixty, who pays in a hundred million won. He can choose between three kinds of income. For life: four hundred and three thousand won a month. For a fixed term, here ten years: eight hundred and ninety-five thousand. Or only the interest: a hundred and fifty-nine thousand. That looks small. But after ten years, he gets his hundred million back. |
| 34.1–51.9s | `inherit` | This third kind is called the inheritance type, because the money is kept for the family. If he dies before the end, they get what is in the fund, and ten percent of his payment on top. In the US, most buyers want an income for life. In one Korean study, almost three in four chose this one. |
| 53.4–70.6s | `fund` | What happens to his payment? First, three and a half percent goes to expenses, and about one and a half percent pays for the cover on death. The rest goes into a fund: ninety-five million won. It earns a rate that the insurer declares each month: here, two and a half percent a year. |
| 71.6–89.0s | `deduct` | That makes a hundred and ninety-six thousand won of interest a month. But he does not get all of it. The fund starts at ninety-five million, and has to reach a hundred million in ten years. So every month, part of the interest stays in: at first, thirty-seven thousand won. He gets the rest. |
| 90.0–111.7s | `rate` | And if the rate falls, his income is hit twice. The fund earns less, and more of that has to stay in. One percentage point less, and his income is cut in half. It has happened: from 2012 to 2017, one customer's income fell by fifty-five percent. There was a guaranteed minimum rate. But it protected the fund, not the income. |
| 113.1–139.2s | `dispute` | The contract did not mention the deduction. In 2017, a dispute committee sided with the customer: the insurer should pay the interest in full. Others refused to do the same, and it went to court. In 2025, the Supreme Court decided: customers should have been told, but the insurers do not have to pay the difference. A year later, seventeen insurers agreed to pay some compensation anyway. Today, the contracts spell it out. |
| 140.8–159.5s | `model` | Now, the model. Immediate_KR_S is built with modelx, and it has two spaces. Data reads four input files, once. Projection takes a contract number, and projects that contract, month by month. Even the dispute is in there: contracts six and seven are the same, with the deduction, and without. |
| 160.9–183.5s | `month` | Every month runs in the same order. Take one from year six. The fund earns its interest, part of it stays in, and the rest is his income. With a chance of eighty-nine percent, the contract is still running, and pays it. A few people die, and their families are paid. A few cancel, and take out the fund, with no charge. The model multiplies each amount by its chance, and adds them up. |
| 184.4–196.0s | `repeat` | Repeat that for a hundred and twenty months, and the fund arrives at exactly a hundred million won. By then, about one contract in five has ended early. The others get their money back. |
| 196.9–215.4s | `cash` | Here are the three kinds side by side. The fixed term pays the money back evenly, and is done after ten years. The inheritance type pays a little at a time, and then most of it at once. The income for life takes twenty-two years to get there. But it goes on for as long as he lives, and pays the most in the end. |
| 217.2–236.4s | `switch` | And the dispute? Flip one switch, and the same contract runs without the deduction. His income goes up by twenty-three percent. But the fund never grows. After ten years, it still holds ninety-five million won, and the insurer owes him a hundred. The missing five million has to come from the insurer itself. |
| 237.9–245.9s | `end` | The Korean immediate annuity, opened up. You'll find the model, its specification, and its sources in krlib, part of lifelib. |

krlib is spoken as “K R lib”, and Immediate_KR_S as “Immediate, K R S”. The currency “won” is said “wahn”, so that it is not heard as “one”.

The man on screen is 60 and pays ₩100,000,000. His three kinds of income are model points 1 (for life), 9 (a fixed term) and 6 (the inheritance type), and model point 7 is the same contract as 6, without the deduction. All of these are example figures, not quotes, and a note on screen says so.

One run is not part of krlib, and the screen says so: in the scene on falling rates, model point 6 earns a declared rate of 1.5% a year instead of 2.5%.

The terms of the product, the market study, the real contract whose income fell by 55%, the dispute up to the Supreme Court’s judgment of 2025, and the words of the contract before and after 2018 are in the `product-spec.md` and `sources.md` of the product in krlib. The words of the contract are translated and shortened for the video.

The compensation that 17 insurers agreed to pay is later than those files. It is from a Korean news report of 5 December 2026, https://www.dailian.co.kr/news/view/1723602/, and it covers the difference between the minimum amount that was shown at the sale and what was paid.

Figures: `Immediate_KR_S` of lifelib 0.17.8, run with modelx 0.33.0.
