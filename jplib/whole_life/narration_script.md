# Whole Life (Japan): narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 3 min 48 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–10.2s | `title` | In Japan, you can pay for whole life insurance in fifteen years, and stay covered for the rest of your life. Here is how it works, and how lifelib models it. |
| 11.1–25.7s | `product` | This policy pays five million yen when the insured dies, whenever that is. A severe disability pays the same amount, and ends the policy. The premium never changes, and after fifteen years, it stops. The cover doesn't. |
| 26.7–44.6s | `value` | At age thirty, the risk of dying costs about three thousand yen a year. The premium is a hundred and seventy-five thousand. Most of the rest is kept, and earns interest. This is the policy value. By the time the premiums stop, it is so large that the interest alone pays for the cover. |
| 46.3–59.7s | `low` | An owner who leaves gets the surrender value. This policy is of a type that keeps it low. While premiums are due, leaving pays only seventy percent of the full value. In return, the premium is sixteen percent lower. |
| 60.7–72.9s | `step` | When the premiums end, so does the cut. In a single day, the surrender value jumps, from two million yen to two point nine. That is from seventy-eight percent of the premiums paid, to a hundred and twelve. |
| 74.4–92.3s | `loan` | And if a premium goes unpaid, the policy doesn't just lapse. The insurer lends the premium, against the surrender value, and the cover goes on. This automatic loan grows with interest, and comes off whatever the policy pays. Only when the value can't carry it any more, does the policy end. |
| 93.9–107.1s | `model` | Now, the model. WholeLife_JP_S is built with modelx, and it has two spaces. Data reads three input files, once. Projection takes a policy number, and projects that policy, month by month. |
| 108.0–129.2s | `calc` | First come the contract's own values, one for each anniversary. Take the tenth. The cover still to come is worth two point seven million yen. The premiums still to come are worth eight hundred and fifty-six thousand. The difference is the policy value. Take off a small charge for leaving, and then thirty percent, and the owner gets one point three million. |
| 130.7–149.1s | `months` | Then the model runs the months. In year fifteen, the last premium comes in. Every month, a few policies end, by death or surrender. Then the premiums are over, and the surrender value steps up. The model assumes that fifteen percent of the owners have waited for this, and leave in a single month. |
| 151.0–159.8s | `repeat` | The next month starts from there. And so it goes, for nine hundred and forty-nine months, up to age a hundred and nine, where the mortality table ends. |
| 160.7–181.2s | `pair` | Now run two policies side by side. Same person, same cover. One is the low type. The other always pays the full value, and costs thirty-four thousand yen more a year. For an owner who leaves early, the full value is better. But from year fifteen, the two are worth the same, and the low type has cost half a million yen less. |
| 183.7–196.3s | `unpaid` | Now let the owner pay once, and stop. The loan steps in. But it can only lean on the surrender value. At the full value, it carries the policy for thirteen more years. At seventy percent, for just one. |
| 198.9–215.1s | `cash` | Last, every amount is weighted by the chance that the policy is still in force. Out come the insurer's cash flows: fifteen years of premiums, one wave of surrenders, then claims and expenses, for decades. Three quarters of the death claims come after year forty. |
| 217.3–224.8s | `end` | Whole life from Japan, opened up. You'll find the model, its specification, and its sources in jplib, part of lifelib. |

The policy on screen is model point 1: male, 30, ¥5,000,000, premiums for 15 years, low surrender value. Point 2 is the same person and cover with the full surrender value, at the higher premium of the one insurer that publishes both prices. The unpaid premiums in the product part are point 5 with an owner who stops after four premiums. In the results, points 5 and 6 have the same premium and an owner who stops after one, so that the 30% cut is the only difference between them.

The bars of that last comparison show what the model tests before it lends a premium: the loan so far, and the new premium with its interest, against the surrender value at the next anniversary.

`WholeLife_JP_S` is spoken "whole life, J P S".

Figures: `WholeLife_JP_S` of lifelib 0.17.8, run with modelx 0.33.0.
