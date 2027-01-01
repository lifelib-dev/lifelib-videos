# Whole Life (South Korea): narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 25 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–11.1s | `title` | In South Korea, whole life insurance often comes at a lower price, with a catch: don't leave before the last premium. Here is how it works, and how lifelib models it. |
| 12.1–26.2s | `product` | A man of forty buys a hundred million won of cover. That is paid when he dies, whenever that is. He pays two hundred and thirty-one thousand won a month, for twenty years. Then the premiums are over, but the cover goes on for life. |
| 27.2–40.9s | `value` | Most of each premium goes into an account, which earns two and a half percent a year, and pays for the cover. For an owner who leaves, there is a surrender value: this money, less a charge. By law, the charge is gone after seven years. |
| 41.9–57.1s | `forms` | But this is a low surrender value policy. Until the last premium, half of that value is locked, and he'd get only the other half. In return, the policy costs ten percent less than one that pays in full. Other types go further, and lock up all of it. |
| 58.6–67.9s | `step` | Then comes the step. With the last premium, the lock opens. In a single month, what he'd get for leaving doubles, from twenty-six million won to fifty-two. |
| 69.6–90.3s | `refund` | Now compare that with the premiums he has paid. A month earlier, he'd get back forty-seven percent of them. Now it's ninety-four. The policy that pays in full would give back only eighty-four, because it costs more. Policies like this sell well. By 2024, they brought in nearly two thirds of the premiums on new protection policies. |
| 92.0–107.2s | `stop` | And if he stops paying? The insurer sends a notice. At least fourteen days later, the policy ends, with half its value still locked. But if a serious disability stops him, the premiums are waived. They count as paid, and the lock still opens. |
| 108.9–122.1s | `model` | Now, the model. WholeLife_KR_S is built with modelx, and it has two spaces. Data reads three input files, once. Projection takes a policy number, and projects that policy, month by month. |
| 123.0–142.7s | `calc` | Take the sixtieth month. The account opens with ten point eight million won. In goes the premium, without the part for expenses. Interest comes on top. The cost of one month's risk comes off. That makes eleven million. Take off what is left of the charge, and then the locked half. For leaving now, he'd get five million. |
| 144.4–164.6s | `lapse` | So how many owners leave? In this policy, a lot depends on it. The model starts with ten percent a year. But who would go, just before the value doubles? So the rate falls, along a curve that Korea's supervisor made the standard in 2024, to a tenth of a percent in the last year of premiums. After that, it's eight tenths. |
| 166.0–182.1s | `months` | Now run the months around the step. The last premium comes in, and at the end of the month, the value doubles. A month later, there is no premium, and eight times as many owners leave. They have nothing left to wait for. From here on, more goes out than comes in, every month. |
| 183.9–192.5s | `repeat` | The next month starts from there. And so it goes, for nine hundred and twelve months, up to age a hundred and fifteen, where the mortality table ends. |
| 193.5–207.3s | `thousand` | Now follow a thousand of these policies. Before the step, three hundred and seventy-six owners leave, most of them in the first five years, and twenty-nine die. Five hundred and ninety-five are still there when the lock opens. |
| 209.1–224.8s | `cash` | For the insurer, each policy starts with a loss of almost three million won, mostly commission. Then premiums come in for twenty years. And after that, money only goes out, for decades. Ninety-four percent of the death claims come after the last premium. |
| 226.7–251.4s | `whatif` | Now suppose that an insurer expects four percent to leave, every year. Then only four hundred and twenty-two reach the step. Those who leave give up the locked half, and the later they go, the more that is. So in today's money, the policy looks worth five and a half million won to the insurer. On the supervisor's curve, it's two point one. For the policy that pays in full, it makes little difference. That is why the supervisor stepped in. |
| 253.8–261.8s | `end` | Whole life from South Korea, opened up. You'll find the model, its specification, and its sources in krlib, part of lifelib. |

The policy on screen is model point 1: male, 40, ₩100,000,000, premiums for 20 years, half the surrender value until the last premium. Point 2 is the same person and cover with the full surrender value, a product that insurers show for comparison and do not sell. The 10% between the two premiums is krlib's rounding of a ratio of 89.9% that one insurer publishes. In the scene about the premiums that stop, year 10 is an example and not a run of the model.

In the lapse curve, the shape, the 0.1% in the last year of premiums and the 0.8% after it are the supervisor's standard, from the Financial Services Commission's release of 7 November 2024 (https://www.fsc.go.kr/no010101/83351). The same release has the share of low and no surrender value types in the first premiums of new protection policies: 11.4% in 2018, 30.4% in 2021, 47.0% in 2023 and 63.8% in the first half of 2024. The 10% in the first year is krlib's choice, the top of the range of 1% to 10% that one insurer publishes.

The last comparison is not a run that krlib ships. Its lapse basis of 4% a year is switched on for points 1 and 2 in a temporary copy of the model. krlib does not discount its cash flows: `data.py` works out the present values, at the 2.5% of the policy's own account.

The thousand policies are the model's expected lapses and deaths, in whole numbers.

`WholeLife_KR_S` is spoken "whole life, K R S", and "krlib" is spoken "K R lib".

Figures: `WholeLife_KR_S` of lifelib 0.17.8, run with modelx 0.33.0.
