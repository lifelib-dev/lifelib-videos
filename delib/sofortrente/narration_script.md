# Immediate Life Annuity (Germany): narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 34 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–10.7s | `title` | In Germany, an immediate annuity, or Sofortrente, turns one payment into a monthly income for life. Here is how it works, and how lifelib models it. |
| 11.6–29.6s | `product` | Take a man of sixty-five, who pays in a hundred thousand euros. In return, he gets three hundred and ninety-nine euros a month, for as long as he lives. Only eighteen percent of that is taxable. But after thirty days, there is no way out. He can't cancel, and he can't ask for his money back. |
| 30.5–45.3s | `parts` | And only part of his income is certain. Three hundred and sixty-three euros are guaranteed, for life. The other thirty-six come from the insurer's surplus, and are only promised for a year at a time. If the insurer earns less, they can be cut. |
| 46.2–66.6s | `shape` | He chooses how the surplus is paid, once and for all. It can be a level amount, from the first month. That is called constant, but it only stays level if the insurer earns what it expects. Or his income starts at the guaranteed amount, and rises with each year's surplus. Once it has gone up, it can't fall back. Our contract is a mix. |
| 67.9–89.1s | `rate` | What sets the guaranteed amount? First, an interest rate, with a legal limit. In the nineties, the limit was four percent. It fell to a quarter of a percent. In 2025, it rose for the first time in thirty years, to one percent. The rate on the day he buys stays with him for life. At the old one, his guaranteed income would be a tenth lower. |
| 90.5–110.5s | `table` | Second, how long he will live. The insurer pays until he dies, so it has to be careful. The price assumes that he reaches ninety, on average. The model expects eighty-six. Half of that gap is caution. The other half is a rule: since the end of 2012, men and women pay the same price. And women live longer. |
| 112.2–131.9s | `share` | People may die earlier than that, or investments may earn more. By law, at least ninety percent of such gains must be set aside for the customers. That is where the surplus comes from. Nobody knows how much it will be, so the model takes it as an input: here, a tenth of the guaranteed amount, rising by one percent a year. |
| 133.3–155.3s | `death` | What if he dies early? On its own, the income just stops. So he can trade some of his income for cover. A guarantee period, as in our contract, keeps the payments going for ten years at least: two percent less. Or his family gets back the rest of his hundred thousand: nineteen percent less. Or his wife gets sixty percent of his income, for life: fourteen percent less. |
| 156.7–178.3s | `model` | Now, the model. Sofort_DE_S is built with modelx, and it has two spaces. Data reads five input files, once. Projection takes a contract number, and projects that contract, month by month. It uses two sets of death rates: careful ones for the price, and realistic ones for the payments. And nobody cancels, because nobody can. |
| 179.5–201.3s | `month` | Every month runs in the same order. Take one from year six, when he is seventy. The guaranteed amount and the surplus make four hundred and one euros. With a chance of ninety-three percent, he is alive, and gets it. If he has died, his family does, because the ten years are still running. The model multiplies each amount by its chance, and adds the expenses. |
| 202.2–213.0s | `repeat` | Repeat that for six hundred and seventy-two months, until he would turn a hundred and twenty-one. After ten years, the guarantee period ends. From then on, only the living are paid. |
| 213.9–227.7s | `cash` | Out come the insurer's cash flows, year by year. In all, it expects to pay out a hundred and five thousand euros, for the hundred thousand it was given. Ninety-four thousand of that is guaranteed. The rest is surplus. |
| 229.1–243.3s | `even` | And what does he get? At eighty-five, he has had his hundred thousand back. More than half of the men live that long. At ninety-five, almost one in five is still being paid. That is what he buys: an income that can't run out before he does. |
| 244.2–261.5s | `woman` | Now, the same contract for a woman. Her income is the same, to the cent. But in the model, she lives four years longer, on average, and the insurer expects to pay her eighteen percent more. So it matters who buys. This price assumes forty-five men in every hundred customers. |
| 263.0–270.8s | `end` | The German immediate annuity, opened up. You'll find the model, its specification, and its sources in delib, part of lifelib. |

delib is spoken as “D E lib”, Sofort_DE_S as “zo-FORT, D E S”, and Sofortrente as “zo-FORT-ren-tuh”.

The man on screen is 65 and pays €100,000. His contract is model point 1 of delib. The covers for an early death are model points 2 (none), 1 (a guarantee period of ten years), 3 (money back) and 4 (an income for his wife of 62). All of these are example figures, not quotes, and a note on screen says so. Real offers can be lower. An example that one insurer has published, for a person of 65 with a guarantee period of twenty years, comes to €302 a month for €100,000, before surplus (source S8 in delib). The model gives €337 on the same terms, 11% more.

Three things are not part of delib, and the screen says so: his guaranteed amount at 0.25%, the limit that applied until the end of 2024, the same contract for a woman, and the level and the rising income in the scene on how the surplus is paid. These two are worked out so that they are worth as much as the surplus of his contract. In two scenes the surplus is cut. That is only drawn as an example, as the model never cuts it.

The death rates are an example set made for delib, not the table that German insurers use. So the ages of 86 and 90 are what the model gives, and not a statistic.

The rules are in the `product-spec.md` and `sources.md` of the product in delib: the share of 18% that is taxable, the thirty days, the limit on the interest rate, one price for men and women since 21 December 2012, and the 90% of the gains that go to the customers. The three ways to pay the surplus are there too. The limit is still 1% in 2026 and 2027, which is from a German news report of 25 November 2026, https://www.cash-online.de/a/dav-empfiehlt-hoechstrechnungszins-von-einem-prozent-auch-fuer-2028-731581/.

Figures: `Sofort_DE_S` of lifelib 0.17.8, run with modelx 0.33.0.
