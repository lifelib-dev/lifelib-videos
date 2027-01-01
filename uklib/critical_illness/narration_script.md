# Critical Illness Cover: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 3 min 40 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–8.7s | `title` | Critical illness cover pays a lump sum when a serious illness is diagnosed. Here is how it works, and how lifelib models it. |
| 9.7–34.9s | `product` | In the UK, about four in five of these policies come with life cover built in. This one covers a man of forty, for a hundred thousand pounds, until he's sixty-five. It costs fifty-five pounds a month. If he's diagnosed with an illness on its list, and survives for fourteen days, it pays the full amount, once, and then it ends. If he dies first, it pays the same. And if neither happens, it pays nothing. There's no cash value, either. |
| 35.9–55.8s | `list` | So, what's on the list? About forty conditions, each with its own definition. A cancer has to have grown into the tissue around it. A heart attack has to have damaged the heart muscle. And a mini-stroke, one that's over within a day, isn't enough. By the industry's own rules, every policy must cover cancer, heart attack and stroke. |
| 56.8–74.0s | `extra` | Two smaller benefits come on top. An early breast or prostate cancer pays a quarter of the cover, and a child's serious illness pays half, each up to twenty-five thousand pounds. Neither one reduces the main cover. That stays at a hundred thousand, and the policy goes on. |
| 75.6–94.2s | `model` | Now, the model. CI_UK_S is built with modelx, and it has two spaces. Data reads three input files, once. The rates in them are placeholders, as the industry's own tables are for subscribers only. Projection takes a policy number, and projects that policy, month by month. |
| 95.2–116.1s | `overlap` | How many claims should it expect? Take ten thousand of these men, at age sixty. In one year, the model expects a hundred and ten diagnoses, and sixty deaths. That looks like a hundred and seventy claims. But six of those who die were diagnosed first, and have been paid already. A policy never pays twice. So the model counts a hundred and sixty-four. |
| 117.1–140.4s | `month` | Every month runs in the same order. Take the first one at that age, twenty years in. A third of the policies are left, and they pay their premiums. Running costs come off. Then comes the main benefit: the chance of a claim in that month, times a hundred thousand pounds. The two smaller benefits add a little, and so does handling the claims. Last, some policies lapse, and the rest go on to the next month. |
| 141.4–148.3s | `repeat` | The next month starts from there. And so it goes, for three hundred months, until he's sixty-five, and the cover runs out. |
| 149.2–166.8s | `thousand` | Now follow a thousand of these policies. Two thirds lapse: people stop paying, and the cover ends. Two hundred and forty run to the end, and nothing is paid. Ninety-four pay out: sixty-three for an illness, and thirty-one for a death. Without the life cover, those thirty-one would get nothing. |
| 167.7–184.4s | `cash` | Last, the insurer's cash flows. The premium never changes, but a claim becomes ten times as likely. So for ten years, more comes in than goes out. After that, it's the other way around. That's what a level premium does: the early years have to pay for the later ones. |
| 185.3–207.8s | `trend` | And what if illness is found more often? Medicine changes, and so do the definitions. If the chance of a diagnosis grew by two percent every year, the insurer would pay out a fifth more. The premium is guaranteed, so it can't ask for more. That's why some insurers sell policies with a premium they can review every five years. And uklib models those, too. |
| 208.7–216.0s | `end` | Critical illness cover, opened up. You'll find the model, its specification, and its sources in uklib, part of lifelib. |

uklib is spoken as “U K lib”, and CI_UK_S as “C I, U K S”.

The policy on screen is model point 1: a man of 40 who does not smoke, £100,000 until he is 65, £55 a month, with life cover. The premium and every rate in the model are uklib's own placeholders, and the industry's tables (CMI) are for subscribers only, so the cash flows show how the model works and not whether such a policy makes money. The ages in the product scenes (52, 58, 46 and 54) are examples.

The product's terms are as recorded in uklib's `product-spec.md`. The 37 conditions are one insurer's list from uklib's research notes, in short names. The insurer is not named.

“About four in five” is 0.4 million new policies with life cover and 88,000 without in 2024: ABI figures in the FCA's market study of pure protection, interim report MS24/1.4, January 2026, paragraph 3.6. That every policy must cover cancer, heart attack and stroke, and the years in which the model definitions changed, are from the ABI Guide to Minimum Standards for Critical Illness Cover, September 2022.

The chance of a diagnosis that grows by 2% a year is a what-if that `data.py` runs in memory with `ci_trend` = 0.02. uklib ships 0.

Figures: `CI_UK_S` of lifelib 0.17.8, run with modelx 0.33.0.
