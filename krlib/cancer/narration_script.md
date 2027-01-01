# Cancer Insurance: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 1 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–10.7s | `title` | Cancer insurance pays when cancer is found. In Korea, how much it pays depends on the kind of cancer. Here is how it works, and how lifelib models it. |
| 11.7–37.4s | `product` | This policy covers a man of forty until he's a hundred. He pays forty-five thousand won a month, for twenty years, and if he stops early, he gets nothing back. It pays fixed amounts, whatever the treatment costs, and it sorts cancers into four groups. Leukemia, brain and bone cancer pay the most: sixty million won. Most others, like stomach or lung cancer, pay thirty. Colon, breast and prostate cancer, eighteen. And thyroid cancer, just six. |
| 38.3–49.5s | `why` | Why so little for the thyroid? It's the cancer found most often in Korea: about one in eight. And five years later, those patients are as likely to be alive as anyone else their age. |
| 50.5–65.6s | `start` | The cover starts in steps. The last group counts from day one. The others have to wait for ninety days. A diagnosis before that makes their cover void, and the premiums for it are paid back. And in the first year, every diagnosis pays only half. |
| 66.6–83.8s | `claim` | After that, a diagnosis does two things. It pays, and, in the first two groups, it ends the premiums, for good. The cover goes on. The first chemotherapy or radiotherapy pays ten million won, once. Every operation pays too, and so does every day in the hospital. |
| 84.7–99.7s | `risk` | How likely is a claim? In Korea, more than two men in five, and more than one woman in three, get cancer at some point in life. At forty, a woman's chance of a diagnosis is two and a half times a man's. By eighty, it's the other way around. |
| 100.7–113.7s | `model` | Now, the model. Cancer_KR_S is built with modelx, and it has two spaces. Data reads eight input files, once. Projection takes a policy number, and projects that policy, month by month. |
| 114.7–131.6s | `states` | Each policy can be in one of three states. Never diagnosed. Diagnosed with a cancer of the third group, and still paying. Or diagnosed with one of the first two, and free of premiums. The fourth group doesn't count: it pays its six million, and the policy stays where it is. |
| 132.5–150.0s | `clock` | The other three start a clock. The danger is greatest in the first years, and so is the need for care. So the model follows the first five years one by one, and then the rest together. In the first year, care pays out almost a million won a month. After the fifth, less than twenty thousand. |
| 150.9–173.6s | `month` | Every month runs in the same order. Take one ten years in, at age fifty. Seventy-eight percent of the policies are left, and almost all of them pay. Then come the lump sums, for new diagnoses, and the care, for earlier ones. When someone dies, what was saved up for the policy is paid out. Expenses and commission come off. Last, some die, some lapse, and the rest go on to the next month. |
| 174.5–180.6s | `repeat` | The next month starts from there. And so it goes, for seven hundred and twenty months, until he would be a hundred. |
| 181.5–202.1s | `thousand` | Now follow a thousand of these policies. Three hundred and thirteen are given up, most of them before sixty, with nothing back. Four hundred and eleven are kept to the end, without a diagnosis in the first three groups. The other two hundred and seventy-six get one: more than one in four. And for four out of five of those, it comes after sixty. |
| 203.1–213.4s | `cash` | Last, the insurer's cash flows. After the first year, more comes in than goes out. But at sixty, the premiums stop, and four fifths of the benefits are still to come. |
| 214.3–229.5s | `price` | So, is forty-five thousand won enough? It's krlib's own example, not a market price. Even with interest of two and a half percent, the money runs out at seventy-six. To last until a hundred, it would take about sixty-six thousand. |
| 230.5–237.8s | `end` | Cancer insurance, opened up. You'll find the model, its specification, and its sources in krlib, part of lifelib. |

krlib is spoken as “K R lib”, Cancer_KR_S as “cancer, K R S”, and “won” as “wahn”.

The policy on screen is model point 1: a man of 40, a sum insured of ₩30,000,000, ₩45,000 a month for 20 years, covered to 100. The premium is krlib's own example and not a market price. The diagnosis at 54 in “The first diagnosis” is an illustration.

The product's terms are as recorded in krlib's `product-spec.md`, which describes no single insurer's contract. The groups are what krlib calls 고액암, 일반암, 특정소액암 and 유사암. In the last one, each of five kinds of cancer pays once; the model counts one payment for all five.

The new cases by site, the lifetime risk and the survival rates are Korea's national cancer statistics for 2024, released on 27 December 2026 by the Ministry of Health and Welfare and the National Cancer Center: cases and risk from cancer.go.kr, survival from the press coverage of the release. krlib's own notes still have the 2023 figures (12.3%, 44.6% and 38.2%, 100.2%). The chance of a diagnosis by age and sex is the reference rate of the Korea Insurance Development Institute (KIDI), in force since April 2024, which krlib's `incidence_table.csv` has too. It leaves out thyroid and other skin cancer.

The extra risk of dying after a diagnosis adds up, over five years, to the survival rate that the same statistics published for men diagnosed from 2019 to 2023, without thyroid cancer: 65.9%. How it is spread over those years is krlib's own assumption, and so is how often a patient needs care.

The premium of ₩66,289 a month is solved by `data.py`, with the model in memory. It is the one at which the money lasts to 100, with interest of 2.5% a year. krlib's `technical-notes.md` gives the same figure. No model point has it.

Figures: `Cancer_KR_S` of lifelib 0.17.8, run with modelx 0.33.0.
