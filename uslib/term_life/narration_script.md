# Term Life: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 3 min 30 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–9.4s | `title` | Term life is life insurance at its simplest: a fixed premium, for a fixed number of years. Here is how it works, and how lifelib models it. |
| 10.3–26.4s | `product` | If the insured person dies during those years, the policy pays the face amount. If not, nothing comes back. There is no account inside, and no cash value. So it costs little: here, a hundred and forty dollars a year, for a hundred thousand dollars of coverage. |
| 27.4–44.9s | `level` | That premium has two parts: a rate for each thousand dollars of coverage, and a flat policy fee. It is guaranteed to stay level, here for ten years. But the chance of dying climbs with age. In the early years, the premium is more than that risk costs. In the last two, it is less. |
| 45.8–59.5s | `choices` | As the level period runs out, the owner has three choices. One: convert to a permanent policy, with no new health check. Two: let the coverage go. Three: keep it, and it renews every year, up to age ninety-five. |
| 60.5–74.9s | `jump` | But keeping it gets expensive. In year eleven, the premium jumps from a hundred and forty dollars, to seven hundred and sixty-four. From then on, it rises every year. In the very last one, it is almost seventy-five thousand dollars. |
| 75.9–87.0s | `stay` | So most owners leave. Those in good health can usually find a new policy for less. Those in poor health have good reason to stay. What is left is a smaller group, and a less healthy one. |
| 88.0–100.8s | `model` | Now, the model. Term_US_S is built with modelx, and it has two spaces. Data reads five input files, once. Projection takes a policy number, and projects that policy, month by month. |
| 101.7–125.8s | `month` | Every month runs in the same order. Take the very first one. The premium comes in. Commission takes eighty percent of it, and premium tax takes two. Setting up the policy costs three hundred dollars. Then the claims: the chance of dying that month, times the face amount, is six dollars and sixty-seven cents. Last come the lapses. And about ninety-nine and a half percent of the policies go on to the next month. |
| 126.7–137.0s | `repeat` | The next month starts from there. And so it goes, for seven hundred and twenty months, up to age ninety-five. But one month is not like the others: the last one of the level period. |
| 137.9–157.6s | `shock` | There, the model compares the next premium with the last one. Here, it is about five and a half times as much. A table turns that jump into a lapse rate: eighty percent, all in one month. And the jump also lifts the mortality of those who stay, to about three and a half times the base rate, easing to twice over ten years. |
| 158.5–176.9s | `thousand` | Now follow a thousand policies, all sold on the same day. Over ten years, about three hundred and forty lapse, and nine end in a death claim. Then the jump: five hundred and twenty leave at once. The rest thin out, year by year. In the end, only about eighteen of the thousand ever pay a claim. |
| 177.8–198.8s | `cash` | Last, the insurer's cash flows. The first year is an outlay: commission and set-up costs outweigh the premium. After that, claims climb, premiums shrink, and in year nine, they cross. After the jump, only thirteen percent of the policies are left. But over the years that follow, they bring in more premium than the first ten years did, and more claims. |
| 199.8–206.3s | `end` | Term life, opened up. You'll find the model, its specification, and its sources in uslib, part of lifelib. |

Term_US_S is spoken as “term, U S S”.

The policy on screen is model point 2. The two ranges in the scene “Who stays?” are from the SOA study cited there, as recorded in uslib's `product-spec.md`; the hundred figures beside them are an illustration.

Figures: `Term_US_S` of lifelib 0.17.8, run with modelx 0.33.0.
