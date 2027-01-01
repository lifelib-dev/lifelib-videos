# Individual Annuity in Japan: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 3 min 41 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–10.1s | `title` | In Japan, an individual annuity turns years of small savings into an income for retirement. Here is how it works, and how lifelib models it. |
| 11.0–28.4s | `product` | Take a man of thirty. Every year until sixty, he pays a hundred and eighty thousand yen. For five more years, he pays nothing, and the money keeps growing. Then, from sixty-five, he gets six hundred and thirty-eight thousand yen a year, for ten years. It is all fixed on the day he signs. |
| 29.4–45.0s | `tax` | Almost a quarter of Japanese households have one. One reason is tax: the premiums have a deduction of their own. But the contract has to qualify: at least ten years of premiums, and an income that starts at sixty or later, and lasts ten years or more. |
| 46.0–67.5s | `fund` | What happens to the money? Six and a half percent goes to expenses. The rest goes into a fund, and earns one percent a year. If he dies before sixty-five, his family gets the premiums back, without interest. Anything more stays in the fund, for those who live on. By sixty-five, five point four million yen has grown to almost six point three. |
| 68.4–82.3s | `cancel` | And if he cancels? In the first year, he gets nothing back. A charge comes out of his fund, and it takes ten years to fade away. And there is a ceiling: he never gets back more than he has paid in. The growth is only for those who wait. |
| 83.2–102.2s | `payout` | At sixty-five, the fund becomes an income. The insurer keeps one percent, and spreads the rest over ten yearly payments. With a little more interest, they come to almost six point four million yen: eighteen percent more than he paid. And they are certain. If he dies after the third, the other seven go to his family. |
| 103.2–116.6s | `model` | Now, the model. Annuity_JP_S is built with modelx, and it has two spaces. Data reads seven input files, once. Projection takes a contract number, and projects that contract, month by month. |
| 117.5–137.5s | `month` | Every month runs in the same order. Here are two: one with a premium, and one with an annuity payment. First, the contracts still in force. Then the money due: a premium in, or a payment out. Then expenses and commission. Last come the exits: first deaths, then cancellations. What is left goes on to the next month. |
| 138.4–155.5s | `repeat` | Repeat that for five hundred and forty months, up to age seventy-five. But at sixty-five, the rules change. Nobody can cancel any more, and the ten payments are due, whoever is alive. So people still die, but the number of contracts stops falling. The model keeps count of both. |
| 156.5–173.6s | `thousand` | How many get that far? Start with a thousand contracts. In the model, six percent cancel in the first year, easing to three percent after ten. It adds up. By sixty-five, about six hundred and sixty have cancelled, and forty have died. Only about three hundred reach the income. |
| 174.6–192.3s | `pair` | At sixty-five, there is a choice. The same fund can buy an income for life, with the first ten payments guaranteed. But it is smaller: two hundred and eighty-one thousand yen a year. To get more out of it, he has to reach eighty-seven. In the model, about half of the men who reach sixty-five do. |
| 193.3–209.1s | `cash` | Last, the insurer's cash flows. For thirty years, premiums come in, and more and more goes out to those who cancel. Then come the ten payments. In total, the insurer pays out more than it takes in. Interest, earned over decades, has to cover the difference. |
| 210.0–217.5s | `end` | The individual annuity, opened up. You'll find the model, its specification, and its sources in jplib, part of lifelib. |

jplib is spoken as “J P lib”, and Annuity_JP_S as “annuity, J P S”.

The contract on screen is model point 1 throughout: a man of 30 who pays ¥180,000 a year for 30 years and takes ten yearly payments from 65. The income for life is model point 9, the same contract paid for life with the first ten payments guaranteed. The model prices it on the rates of the day he signs, while in practice the amount is set at 65, as a note on screen says.

The 6.5% for expenses, the 1% kept at 65 and the cancellation rates are the model's assumptions. The first two are set to match a published example. The cancellation rates average 3.4% a year, the rate of the whole market in fiscal 2024. The thousand contracts are whole numbers that follow the model's counts.

The household survey and the tax rules are in the `product-spec.md` and `sources.md` of the product in jplib.

Figures: `Annuity_JP_S` of lifelib 0.17.8, run with modelx 0.33.0.
