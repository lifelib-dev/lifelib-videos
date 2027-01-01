# Term Life in Japan: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 3 min 50 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–8.2s | `title` | In Japan, a ten-year term life policy can last for fifty years. Here is how it works, and how lifelib models it. |
| 9.1–27.0s | `product` | If the insured person dies during the term, the policy pays: here, ten million yen. A severe disability, such as losing the sight of both eyes, pays the same. Whichever comes first, it pays once, and the policy ends. If neither happens, nothing comes back. There is no cash value. |
| 28.0–43.4s | `level` | So it costs little. For a man aged thirty, it is nine hundred and seventy-four yen a month, a price from a published rate card. That is a flat fee, plus a rate for the coverage. It stays level for ten years, while the chance of a claim climbs with age. |
| 44.3–59.4s | `renew` | When the ten years are up, the policy renews by itself, unless the owner says no. The coverage stays the same, for ten more years, with no new health check. It can renew again at fifty, at sixty, and at seventy. At eighty, it ends for good. |
| 60.3–76.3s | `ladder` | But each renewal brings a new premium, for the age reached by then. At forty, it is about eighteen hundred yen a month. At fifty, and again at sixty, it more than doubles. And at seventy, it is almost twenty-four thousand: more than twenty-four times where it began. |
| 77.2–84.6s | `kinds` | Those who want one price to the end can buy coverage to a stated age instead, such as sixty-five. It never renews. |
| 85.6–101.4s | `model` | Now, the model. Term_JP_S is built with modelx, and it has two spaces. Data reads four input files, once. Projection takes a policy number, and projects that policy, month by month. Nine sample policies cover both kinds. |
| 102.3–127.5s | `month` | Every month runs in the same order. Take the very first one. The premium comes in. Setting up the policy costs fifteen thousand yen. Commission takes half of the first year's premium. Then the claims. One rate covers both death and severe disability. Times ten million yen, it comes to four hundred and fifty-three yen that month. Last come the lapses. And about ninety-nine percent of the policies go on to the next month. |
| 128.4–141.0s | `repeat` | The next month starts from there. And so it goes, for six hundred months: five terms, up to age eighty. But four of those months are not like the others. They are the ones where a term runs out, and the policy renews. |
| 141.9–160.5s | `renewal` | There, two things happen. First, some owners say no. The model takes out fifteen percent, all at once. Insurers do not publish that figure, so it is an assumption. Then comes the new premium. The flat fee stays as it was. The rate for the coverage is looked up again, at age forty, and it more than doubles. |
| 162.0–180.0s | `thousand` | Now follow a thousand policies, all sold on the same day. After the first renewal, fewer than half are left. After the last one, just fifty-four. At age eighty, the coverage of the last twenty-six simply ends. Over all those years, only about thirty of the thousand ever pay a claim. |
| 181.0–201.0s | `cash` | Last, the insurer's cash flows. The first year is an outlay: set-up costs and commission outweigh the premium. After that, every term follows the same pattern. It starts with a surplus. Then premiums shrink, as owners leave, while claims hold up, as the rest grow older. And the last three years of each term run at a loss. |
| 202.0–217.1s | `boundary` | So, where does the contract end? Stop at ten years, and it has lost sixteen thousand yen. Count every renewal, up to age eighty, and it earns forty-seven thousand. Actuaries call this the contract boundary. In the model, it is a single setting. |
| 218.8–226.3s | `end` | Term life in Japan, opened up. You'll find the model, its specification, and its sources in jplib, part of lifelib. |

jplib is spoken as “J P lib”, and Term_JP_S as “term, J P S”.

The policy on screen is model point 1: a man of 30, ¥10,000,000, and ten-year terms that renew up to 80. The answer for “the first term only” is model point 5, the same policy with `contract_boundary` set to `current_term`.

The premiums at 30, 40 and 50 are from a published rate card, and those at 60 and 70 are the model's extension of it, as recorded in jplib's `product-spec.md`. The thousand policies are whole numbers that follow the model's counts. The heights of the premiums in the scene “The other kind” are an illustration.

Figures: `Term_JP_S` of lifelib 0.17.8, run with modelx 0.33.0.
