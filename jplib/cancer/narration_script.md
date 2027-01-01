# Cancer Insurance: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 3 min 57 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–9.1s | `title` | Cancer insurance pays when cancer is found, and goes on paying while it is treated. Here is how it works, and how lifelib models it. |
| 10.0–35.1s | `product` | In Japan, cancer insurance is a policy of its own, with no death benefit and no cash value. It pays fixed amounts, whatever the treatment costs. Each is a multiple of a base amount: here, ten thousand yen. A diagnosis pays a hundred times that: one million yen. An operation pays twenty times. A month with chemotherapy or radiotherapy, ten times. And every day in the hospital, once, however long the stay. |
| 36.1–47.0s | `wait` | But not from the first day. For ninety days, the premiums are due, and cancer is not covered. A diagnosis in that time makes the contract void, as if it had never been sold. |
| 48.0–60.2s | `claim` | After that, a first diagnosis does two things. It pays the lump sum, and it ends the premiums, for good. The cover goes on: operations, hospital days, and treatment months are all still paid. |
| 61.1–70.6s | `again` | If the cancer comes back, or a new one is found, the lump sum is paid again, as long as two years have passed since the last one. There's no limit on how often. |
| 71.5–81.4s | `insitu` | One kind of diagnosis is different. Carcinoma in situ has not spread into the tissue around it yet. It pays half, and only once. And the premiums go on. |
| 82.4–100.8s | `risk` | How likely is a claim? In Japan, about six men in ten, and half of all women, get cancer at some point in life. In their late thirties, women are diagnosed more than twice as often as men. In their early seventies, it's the other way around. And almost two thirds survive it for at least five years. |
| 101.7–115.0s | `model` | Now, the model. Cancer_JP_S is built with modelx, and it has two spaces. Data reads seven input files, once. Projection takes a policy number, and projects that policy, month by month. |
| 115.9–133.2s | `states` | Each policy can be in one of three states. Never diagnosed. Diagnosed, with a lump sum in the last two years. Or diagnosed, and open to the next one. The first group pays the premiums. The other two draw the benefits. And when cancer comes back, the two years start over. |
| 134.1–159.3s | `month` | Every month runs in the same order. Take one twenty years in, at age sixty. A third of the policies are left, and the ones never diagnosed pay their premiums. Then come the lump sums, for first diagnoses and for cancers that came back. Everyone already diagnosed draws the other benefits: on average, sixteen thousand yen a month. Expenses and commission come off. Last, some die, some lapse, and the rest go on to the next month. |
| 160.2–169.2s | `repeat` | The next month starts from there. And so it goes, for nine hundred and twenty-four months, up to age one hundred and sixteen, where the mortality table ends. |
| 170.2–185.9s | `thousand` | Now follow a thousand of these policies. About three quarters lapse, most of them before sixty, when the risk is still low. The rest are kept for life. Half of those never see a diagnosis. The other half do: a hundred and twenty-five policies, one in eight. |
| 186.9–205.7s | `cost` | What does a diagnosis cost the insurer? On average, two point eight million yen: almost half in lump sums, a third in treatment months, and the rest in other care. And the longer patients live, the more it pays. If five-year survival rose from sixty-three percent to seventy, that would be three point one million. |
| 206.7–224.9s | `cash` | Last, the insurer's cash flows. In the first ten years, almost half of all the premiums come in, but only seven percent of the benefits go out. Then the premiums fade, and the benefits grow. From year twenty-four on, more goes out than comes in. A ten-year forecast would miss nearly all of that. |
| 225.9–233.1s | `end` | Cancer insurance, opened up. You'll find the model, its specification, and its sources in jplib, part of lifelib. |

jplib is spoken as “J P lib”, Cancer_JP_S as “cancer, J P S”, and “in situ” as “in SIGH-too”.

The policy on screen is model point 1: male 40, a base amount of ¥10,000, ¥3,000 a month. The premium is jplib's own illustrative figure. The dates and the care in the scenes from “The first ninety days” to “When it comes back” are an illustration.

The 25.2 million policies in force (The Life Insurance Association of Japan, March 2025), the lifetime risk, the two ages by sex and the survival rates are as recorded in jplib's `product-spec.md`. The cancer figures need the attribution that the scene “How likely is a claim?” shows: Cancer Statistics. Cancer Information Service, National Cancer Center, Japan (National Cancer Registry, Ministry of Health, Labour and Welfare).

The cost of a diagnosis with a five-year survival of 70% is a what-if that `data.py` runs in memory. jplib does not ship it.

Figures: `Cancer_JP_S` of lifelib 0.17.8, run with modelx 0.33.0.
