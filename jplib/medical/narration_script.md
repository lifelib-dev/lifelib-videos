# Medical Insurance: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 3 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–11.2s | `title` | Medical insurance is the most common policy from Japan's life insurers. It pays cash for each day in hospital. Here is how it works, and how lifelib models it. |
| 12.1–29.6s | `product` | The amount per day is fixed: here, five thousand yen, whatever the treatment costs. Surgery pays twenty times that, or five times without a hospital stay. And a rider covers advanced treatments that public health insurance leaves out. There is no death benefit, and no cash value. |
| 30.6–49.2s | `limits` | Two limits apply. A single stay is paid for up to sixty days. And if the same illness means another stay within a hundred and eighty days, the two count as one. Over a lifetime, the policy pays for up to one thousand and ninety-five days of illness: three full years. And as many again for accidents. |
| 50.1–72.1s | `level` | The premium never changes: for a man of forty, two thousand one hundred yen a month, for life. But hospital stays come more often with age, and last longer. At forty, the benefits average about five thousand yen a year. At ninety, a hundred thousand. So the early premiums help to pay for the later years. And if he stops paying, the policy ends, and nothing comes back. |
| 73.0–86.2s | `model` | Now, the model. Medical_JP_S is built with modelx, and it has two spaces. Data reads five input files, once. Projection takes a policy number, and projects that policy, month by month. |
| 87.1–110.7s | `chance` | First, the chance of a hospital stay. Japan has no published table for it, so the model starts from a national survey. On any one day, of every hundred thousand people in their early forties, two hundred and fifty-eight are in hospital. A stay lasts twenty days on average, so in a year, each of those beds serves about eighteen patients. That makes four point seven stays a year, for every hundred people. |
| 111.7–132.6s | `stay` | Next, how long a stay lasts. Most are short, but a few go on for months. The model uses five lengths, from two days to a hundred and sixty. The sixty day limit cuts only the longest. On average, fifteen of the twenty days are paid. The order matters: cap every stay first, then take the average. The average alone would never reach the limit. |
| 133.6–159.3s | `month` | Every month runs in the same order. Take the very first one. The premium comes in. Commission takes a year and a half of premiums, and setting up the policy costs twenty thousand yen. Then the benefits. The chance of a stay, times the days paid, times five thousand yen, comes to two hundred and ninety-five yen. Surgery adds about a hundred and fifty. Last come the deaths and the lapses. And ninety-nine percent of the policies go on to the next month. |
| 160.2–177.6s | `repeat` | The next month starts from there. And so it goes, for nine hundred and twenty-four months, up to age one hundred and sixteen. Alongside, a ledger adds up the days paid, to check them against the lifetime limit. On average, it never fills: even at the very end, it is only half full. |
| 178.5–198.9s | `thousand` | Now follow a thousand policies, all sold on the same day. Over the years, about eight hundred lapse, and two hundred end in death. Nothing is paid for either. The cost lies in the hospital stays: more than eighteen hundred of them. And over half of the paid days come after sixty-five, when only twenty-eight percent of the policies are left. |
| 199.8–218.7s | `cash` | Out come the insurer's cash flows. The first year is an outlay: commission and set-up costs outweigh the premiums. For the next twenty-nine years, more comes in than goes out. From seventy, it turns around. And from seventy-five, the benefits alone exceed the premiums. That is what the early years were for. |
| 219.6–230.2s | `more` | And if people go into hospital more often than expected? Raise the chance by a tenth, and half of the insurer's margin is gone. Raise it by a fifth, and nothing is left. |
| 231.9–239.1s | `end` | Medical insurance, opened up. You'll find the model, its specification, and its sources in jplib, part of lifelib. |

Medical_JP_S is spoken as “medical, J P S”, and jplib as “J P lib”.

The policy on screen is model point 1: a man of 40, ¥5,000 a day, ¥2,100 a month for life. The policies in force in the first scene are from the Life Insurance Association of Japan: of the individual policies of Japan's life insurers on 31 March 2025, 45.45 million were medical insurance, more than of any other kind. The chance of a hospital stay and the average length of a stay are from the Patient Survey of October 2023. All of these are cited in jplib's `product-spec.md` and `sources.md`. The five lengths of a stay are jplib's own simplification, and their average is the survey's.

The last scene before the end shows two runs that jplib does not ship: `data.py` raises the number of people in hospital by a tenth, and by a fifth, in a temporary copy of the model's input. In the scene “A thousand policies”, chance decides which policy ends and which goes into hospital; how many do is the model's own figure, in whole policies and stays.

Figures: `Medical_JP_S` of lifelib 0.17.8, run with modelx 0.33.0.
