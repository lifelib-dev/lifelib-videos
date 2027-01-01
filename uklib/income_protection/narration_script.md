# Income Protection: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 26 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–11.6s | `title` | When illness or injury stops someone from working, income protection pays them an income, month after month. Here is how it works in the UK, and how lifelib models it. |
| 12.6–27.9s | `product` | Take a man of thirty-five, who earns forty thousand pounds a year. If he can't do his own job, the policy pays him two thousand pounds a month, tax-free. It never replaces his full pay: the limit is sixty-five percent of it, and less for higher earners. |
| 28.9–43.0s | `wait` | The payments don't start at once. First comes a wait, the deferred period: here, twenty-six weeks. Sick pay can help to bridge it. He could choose four weeks, or a full year. The longer the wait, the fewer the claims, and the lower the price. |
| 43.9–57.0s | `until` | Then the premiums stop, and the payments start. They go on until he recovers, dies, or turns sixty-five. That could take a few months. It could take almost thirty years. And every year, they rise with inflation. |
| 58.0–69.5s | `price` | For this, he pays thirty-five pounds a month. That rises every year too, one and a half times as fast as prices. And there is no cash value. If he never claims, nothing comes back. |
| 70.5–83.6s | `model` | Now, the model. IP_UK_S is built with modelx, and it has two spaces. Data reads five input files, once. Projection takes a policy number, and projects that policy, month by month. |
| 84.6–103.6s | `states` | In most models, a policy can only leave. In this one, it can also come back. Active policies pay premiums. When an illness outlasts the wait, the policy moves into claim, and the insurer pays. After a recovery, it moves back. On both sides, some people die. And active policies can lapse. |
| 104.5–121.6s | `often` | How often does a claim start? That depends on sex, the kind of work, the wait, and most of all, age. For him, it's about one in a thousand in the first year, and fourteen in the last. The industry's own rates are for subscribers only, so uklib comes with stand-ins for you to replace. |
| 123.1–135.0s | `length` | And how long does a claim last? Most recoveries come early: forty percent in the first year. From the fifth year on, just five. So the longer a claim has lasted, the longer it is likely to go on. |
| 136.5–147.3s | `cohorts` | That is why the model sorts the claims by how long they have lasted: one month, two months, and so on. Every month, they all move up one place, and new claims join behind them. |
| 148.2–159.3s | `month` | Every month runs in the same order. Take a hundred thousand policies, twenty years on. About thirty-four and a half thousand are active, and pay their premiums. Eight hundred are in claim. |
| 160.2–175.5s | `steps` | Then people move. A few of the active die, more of them lapse, and nineteen start a claim. On the other side, thirteen recover, and two die. Everyone still in claim is paid: three thousand six hundred pounds each. Costs come off, and the month is done. |
| 177.5–185.7s | `repeat` | The next month starts from there. And so it goes, for three hundred and sixty months. At sixty-five, all cover ends, and every claim with it. |
| 187.0–190.5s | `thousand` | Now follow a thousand policies, all sold on the same day. |
| 192.8–205.9s | `fates` | By sixty-five, seven hundred and twenty-five have lapsed, and sixty people have died. Along the way, fifty-six claims begin. Thirty-eight end in recovery. Twelve are still being paid on the very last day. |
| 207.6–218.5s | `money` | Which claims cost the most? Almost half are over within a year, and take just five percent of the money. One in five goes on for five years or more. Those take about seventy percent. |
| 220.3–237.4s | `cash` | Out come the insurer's cash flows. Premium income falls only slowly: fewer people pay, but each pays more. The claims climb, year after year. For nineteen years, more comes in than goes out. Then it turns around, and the early premiums have to pay for the late claims. |
| 239.3–252.8s | `dial` | And in a recession? Insurers expect more claims, and slower recoveries. The model has one dial for both. Turn it up by a tenth, and the claims cost over a fifth more. The insurer's margin turns into a loss. |
| 255.0–262.2s | `end` | Income protection, opened up. You'll find the model, its specification, and its sources in uklib, part of lifelib. |

IP_UK_S is spoken as “I P, U K S”, and uklib as “U K lib”.

The policy on screen is model point 1. For the recession, `data.py` turns the model's `cycle_factor` from 1.0 to 1.1 in a second copy of the model. uklib does not ship that run.

uklib's rates for the start and the end of a claim are placeholders, because the industry's own rates are for subscribers of the Continuous Mortality Investigation (CMI) only. The premium is a placeholder too, as insurers quote each customer separately. The inflation of 3% a year is uklib's assumption.

The three courses in the scene “For as long as it takes” are an illustration. The thousand policies are drawn one by one so that their numbers follow the model's expected counts.

Figures: `IP_UK_S` of lifelib 0.17.8, run with modelx 0.33.0.
