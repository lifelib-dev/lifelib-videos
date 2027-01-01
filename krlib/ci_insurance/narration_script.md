# Critical Illness Insurance (South Korea): narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 11 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–10.1s | `title` | In South Korea, critical illness insurance is usually whole life insurance that can pay early. Here is how it works, and how lifelib models it. |
| 11.1–32.5s | `product` | Take a man of forty. He's insured for a hundred million won, for life, and pays about three hundred and seven thousand won a month for twenty years. When he dies, his family gets the hundred million. But if a critical illness comes first, he gets eighty million of it at once, and his family gets the last twenty when he dies. It's the same hundred million, in two parts. |
| 33.4–43.4s | `critical` | So what counts as critical? The contract lists eight diseases, four operations, severe burns, and the need for long-term care. And its definitions are strict. |
| 44.4–64.9s | `strict` | A cancer has to have grown into the tissue around it, and thyroid and prostate cancer don't count. A heart attack has to show three signs at once: chest pain, a changed ECG, and raised enzymes. And a stroke has to leave a lasting disability. If he still walks, eats, washes and dresses without help, there's no early payment. |
| 65.8–78.1s | `after` | Once it has paid early, the premiums stop, for good. But the policy doesn't. In Korea, a policy can't end while it still covers a risk. So it goes on until he dies, and then the last part is paid. |
| 79.1–101.0s | `model` | Now, the model. CI_KR_S is built with modelx, and it has two spaces. Data reads four input files, once. Korea publishes no table of critical illness rates, so the rates here start from one insurer's figures, at three ages, and lifelib fills in the rest. Projection takes a policy number, and projects that policy, month by month. |
| 101.9–121.0s | `groups` | In most models, a claim ends a policy. Here, it only moves it. Everyone starts in the first group, and pays premiums. A critical illness moves a policy to the second: no premiums, no second early payment, and, in this model, three times the risk of dying. Only a death or a cancellation takes it out. |
| 121.9–146.2s | `month` | Every month runs in the same order. Take the last one with a premium, just before he turns sixty. Six policies in ten are still here. The first group pays its premiums. Costs and commission come off. Then come the critical illnesses, at eighty million won each. At this age, they're seven times as likely as a death. Then the deaths, in both groups, and the cancellations. The rest go on to the next month. |
| 147.2–157.6s | `repeat` | From there on, no more premiums come in. But the model goes on, for eight hundred and fifty-two months in all, up to age a hundred and ten, where the mortality table ends. |
| 158.6–176.9s | `thousand` | Now follow a thousand of these policies. Four hundred and thirty-three are cancelled before any claim, two thirds of them in the first five years. A hundred and forty are paid once, at death. And four hundred and twenty-seven are paid early. For most of those, the last part follows, about fourteen years later. |
| 177.8–194.2s | `early` | So what does it cost to be paid early? Price the policy twice: once with everything paid at death, and once with eighty percent paid early. It's the same hundred million. But money that goes out early stops earning interest. So the premium has to be twenty-four percent higher. |
| 195.1–212.4s | `cash` | Now the insurer's cash flows. Premiums come in for twenty years, and payments go out for fifty more. The biggest block isn't the early payments, at thirty-four million won for each policy sold. It's the last parts, at thirty-six. How can twenty percent cost more than eighty? |
| 213.4–237.6s | `last` | Because the last part can grow. The contract promises twenty million, or a hundred and five percent of the savings inside the policy, if that's more. This model lets the savings grow on after a claim, as if nothing had been paid, and the last part comes to eighty-nine million, on average. But each insurer has its own rule for that. If it stayed at twenty million, the thirty-six would be eight. So check this assumption first. |
| 239.0–247.6s | `end` | Critical illness insurance from Korea, opened up. You'll find the model, its specification, and its sources in krlib, part of lifelib. |

krlib is spoken as “K R lib”, CI_KR_S as “C I, K R S”, and the currency, won, as “wahn”.

The policy on screen is model point 1: a man of 40, ₩100 million for life, premiums for 20 years, and 80% of the cover paid early. The price, ₩306,740 a month, is one insurer's from 2019, for a similar policy with somewhat wider definitions. The rates start from one insurer's published figures at ages 20, 40 and 60, and krlib fills in the rest. So the cash flows show how the model works and not whether such a policy makes money. The ages in the product scenes (52, 66 and 81) are examples.

The product's terms are as recorded in krlib's `product-spec.md`. The list and the definitions are one insurer's, shortened. The insurer is not named. In the stroke example the points are 20 for walking, 5 for washing and 5 for dressing, which are steps of the table that the contract uses.

That a policy can't end while it still covers a risk is article 7-60, item 8, of Korea's Regulation on Supervision of Insurance Business. It makes one exception, for a severe illness or injury that makes further cover impracticable.

The two premiums under “What does it cost to be paid early?” are a what-if that `data.py` runs in memory: benefits only, at the model's 2.5% interest, with 80% and then 0% of the cover paid early. krlib's own policies pay 50% or 80% early.

The last part is the larger of 20% of the cover and 105% of the savings inside the policy (계약자적립금). In CI_KR_S the savings go on after a claim as if nothing had been paid. That is an assumption of the model: insurers set the rule in calculation manuals that they do not publish, and one insurer's terms from 2015 say that the savings and the cash value can be lower after an early payment than before it. “The thirty-six would be eight” holds the last part at ₩20 million.

Figures: `CI_KR_S` of lifelib 0.17.8, run with modelx 0.33.0.
