# Term Life in South Korea: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 20 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–12.6s | `title` | In South Korea, term life comes in two kinds: a level price for the whole term, or a lower price that is set again every ten years. Here is how they work, and how lifelib models them. |
| 13.5–27.5s | `product` | Both pay for one thing: a death during the term. Here, that is a hundred million won. Outlive the term, and nothing comes back. A severe disability doesn't pay out. Instead, it switches the premium off, and the coverage goes on. |
| 28.5–40.6s | `surrender` | An owner who stops paying gets nothing back. The price counts on that, so it is a little lower. For comparison, insurers have to show a standard form, which would pay something. But no one can buy it. |
| 41.6–59.7s | `price` | What does it cost? That is public. Insurers have to publish a price for the same sample policy: a man aged forty, twenty years, a hundred million won. Seven sell it online, for fourteen to eighteen thousand won a month. lifelib uses one of those prices: fifteen thousand and eighty. |
| 60.6–80.0s | `renew` | The renewable kind starts lower, at nine thousand won. After ten years, it renews by itself, with no questions about health. But the premium is set again, for the age reached by then: twenty-one thousand at fifty, fifty-six thousand at sixty, and over two hundred thousand at seventy. At eighty, it ends. |
| 80.9–90.9s | `same` | Which one costs more? Over the first twenty years, neither. What you save in the first ten, you pay back in the next ten. Either way, it is about three point six million won. |
| 91.9–107.7s | `model` | Now, the model. Term_KR_S is built with modelx, and it has two spaces. Data reads five input files, once. Projection takes a policy number, and projects that policy, month by month. Ten sample policies cover both kinds. |
| 108.6–134.2s | `month` | Every month runs in the same order. Take the very first one, for the level kind. The premium comes in. Setting up the policy costs a hundred and twenty thousand won. Commission takes sixty percent of the first year's premium. Then the claims: the chance of dying that month, times a hundred million won, is about forty-six hundred. Last come the lapses, which pay nothing. And ninety-nine point six percent of the policies go on to the next month. |
| 135.1–144.5s | `repeat` | The next month starts from there. And so it goes, for two hundred and forty months. Along the way, the chance of dying goes up, and the chance of a lapse goes down. |
| 145.5–164.5s | `renewal` | The renewable kind runs on, to age eighty. Each time a term ends, three things happen. Some owners say no: the model takes out twenty percent, all at once. No insurer publishes that figure, so it is an assumption. The others get a new premium. And if a disability had switched the premium off, it comes back on. |
| 165.9–181.4s | `thousand` | Now follow a thousand policies of the level kind, all sold on the same day. Over twenty years, two hundred and twenty-one lapse, most of them early. Twenty-one pay a claim. And seven hundred and fifty-eight reach the end, where the coverage simply stops. |
| 182.4–201.4s | `cash` | Next, the insurer's cash flows. The first month is an outlay of more than two hundred thousand won. It takes two and a half years to earn that back. For thirteen years, the total climbs. Then rising claims bring it down again, by three quarters. What is left, in the end, is about a hundred and nine thousand won. |
| 202.4–225.7s | `lapse` | So the last years are the expensive ones. And an owner who quits before them does the insurer a favor. In the first year, four point six percent leave. If that went on every year, the insurer would be left with almost twice as much. Insurers had assumed high lapses, right to the end. So in 2024, Korea's regulators set the curve: by the last year, just one owner in a thousand leaves. |
| 227.3–246.5s | `boundary` | And the renewable kind? That depends on where the contract ends. Stop after ten years, and it has lost a hundred and eighty-one thousand won. Count every renewal, up to eighty, and it has earned two point nine million, most of it after seventy. Actuaries call this the contract boundary. In the model, it is a single setting. |
| 248.3–256.2s | `end` | Term life in South Korea, opened up. You'll find the model, its specification, and its sources in krlib, part of lifelib. |

krlib is spoken as “K R lib”, and Term_KR_S as “term, K R S”. The currency is spoken “wahn”.

The two policies on screen are model points 1 and 3, both for a man of 40 and ₩100,000,000: twenty years at one price, and ten-year terms that renew up to 80. The answer for “the first term only” is model point 4, the same as 3 with `contract_boundary` set to `current_term`.

Their prices are published ones, and so are the seven online prices, the standard form and its surrender values, as recorded in krlib's `product-spec.md` and `sources.md`. The prices of the two kinds come from two different insurers. That insurers had assumed high lapses, and that the regulators set the curve in 2024, is from the press release cited there as [REG-R27].

One thing is not part of krlib, and the screen says so: the run in which 4.6% of the owners leave every year. `data.py` makes it by changing one cell of `lapse_table.csv` in a copy of the model. The thousand policies are whole numbers that follow the model's counts.

Figures: `Term_KR_S` of lifelib 0.17.8, run with modelx 0.33.0.
