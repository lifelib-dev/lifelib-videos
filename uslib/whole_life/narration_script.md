# Whole Life: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 3 min 37 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–9.4s | `title` | Whole life is life insurance that lasts a lifetime, for a premium that never changes. Here is how it works, and how lifelib models it. |
| 10.4–20.4s | `product` | On the day the policy starts, three things are set for good: the premium, the death benefit, and a cash value for every year ahead. The insurer can't change any of them. |
| 21.4–33.4s | `level` | The risk of dying climbs with age, but the premium stays put. So in the early years, the owner pays more than the risk costs. The extra is set aside for later, when the premium alone won't cover it. |
| 34.4–48.4s | `value` | The owner's share of that money is the cash value. It sits inside the death benefit, and grows every year, until at age one hundred, the two are equal. An owner who leaves can take it along. One who stays can borrow against it. |
| 49.3–67.6s | `dividend` | These guarantees are built on caution. This design assumes four percent interest, and a conservative mortality table. When things turn out better, the insurer shares the difference, as a dividend. It comes from three places: interest, mortality, and expenses. And it is never guaranteed. |
| 68.6–86.4s | `options` | The owner can take the dividend in cash, use it to lower the next premium, or leave it to earn interest. But by default, it buys paid-up additions: small blocks of extra whole life insurance, each paid for just once. They raise the death benefit, and carry a cash value of their own. |
| 87.3–100.5s | `model` | Now, the model. WholeLife_US_S is built with modelx, and it has two spaces. Data reads six input files, once. Projection takes a policy number, and projects that policy, month by month. |
| 101.4–120.2s | `year` | The contract runs on years, but the model runs on months. Take the tenth year. The premium arrives at the start. Every month, a few policies end, by death or surrender, and the cash value moves a twelfth of the way to its next guaranteed amount. Then comes the anniversary, and with it, the dividend. |
| 121.1–143.3s | `anniv` | Interest above the guarantee is worth two hundred and sixteen dollars. Lower mortality adds eighty-five, and lower expenses, twenty-five. That makes a dividend of three hundred and twenty-six dollars. At age fifty-five, forty-two cents buys a dollar of paid-up insurance. So the dividend adds seven hundred and seventy-seven dollars to the death benefit, for life. |
| 144.8–156.0s | `repeat` | The next year starts from there. And so it goes, for six hundred and sixty months, up to age one hundred. That is where the cash value meets the death benefit, and the model pays the policy out. |
| 156.9–174.2s | `pair` | Now run two policies side by side. Same person, same dividends, different choice. In one, the dividends buy additions, and by age eighty-five, the death benefit has grown by half. In the other, they lower the premium, until at eighty-three, there is nothing left to pay. |
| 176.9–188.0s | `switch` | Additions can earn dividends of their own, too. The model leaves that off by default, but one setting turns it on. By age one hundred, it makes the additions sixty percent larger. |
| 188.9–204.4s | `cash` | Last, every amount is weighted by the chance that the policy is still in force, after deaths and surrenders. Out come the insurer's cash flows: premiums in, and claims, surrenders, and expenses out. And whoever reaches one hundred is paid in full. |
| 206.6–213.2s | `end` | Whole life, opened up. You'll find the model, its specification, and its sources in uslib, part of lifelib. |

WholeLife_US_S is spoken as “whole life, U S S”.

The policy on screen is model point 2, which uses its dividends to buy paid-up additions. Model point 5 is the same policy with dividends that lower the premium, and points 3 and 4 give the small charts for cash and for interest.

Figures: `WholeLife_US_S` of lifelib 0.17.8, run with modelx 0.33.0.
