# Classic Deferred Annuity in Germany: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 21 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–9.5s | `title` | In Germany, a classic deferred annuity turns years of premiums into a pension for life. Here is how it works, and how lifelib models it. |
| 10.5–28.5s | `product` | Take a man of fifty. Every year until sixty-seven, he pays three thousand euros. Then he gets a pension for as long as he lives: here, two hundred and fourteen euros a month. Two things are guaranteed on the day he signs: interest on his savings, and a minimum rate for turning them into a pension. |
| 29.5–45.8s | `rate` | First, the interest. The law limits what a new contract can promise: four percent in the late nineties, one percent today. But once he signs, his rate is fixed for life. So the twenty million classic annuities in force today are a mix of old promises and new ones. |
| 46.7–66.5s | `surplus` | Each year, the insurer also declares what it will really pay: here, two point five five percent. The guarantee is part of that, not on top of it. One percent goes into his guaranteed savings, and the rest into a second account, for surplus. An older contract, guaranteed two point seven five, gets nothing extra. |
| 67.5–87.9s | `account` | Charges come first. The cost of the sale, two and a half percent of all seventeen premiums, comes out of the first one. Of his first three thousand euros, only sixteen hundred are saved. By sixty-seven, the guaranteed interest has just about paid for the charges. His gain is the surplus: almost eight thousand euros. |
| 88.8–107.0s | `leave` | What if he stops early? If he dies, his family gets the premiums back. If he cancels, he gets his savings, but for the first eight years, that is less than he has paid in. Or he can just stop paying, and keep the contract. After ten years, that would still mean a pension of a hundred and thirty-three euros a month. |
| 108.0–127.8s | `convert` | At sixty-seven, his savings become a pension. The annuity factor says how many euros a month he gets for every ten thousand. He was promised at least twenty-eight. In our example, new customers now get thirty-two, so he does too. That makes a hundred and ninety-one euros a month, guaranteed for life. Surplus adds twenty-three more. |
| 128.8–140.4s | `choice` | Or he takes the money at once. In the model, three in ten do. Either way, only part of it is taxed. And the pension is paid for at least ten years: if he dies, his family gets the rest. |
| 141.4–154.5s | `model` | Now, the model. RV_DE_S is built with modelx, and it has two spaces. Data reads eight input files, once. Projection takes a contract number, and projects that contract, month by month. |
| 155.4–172.6s | `clocks` | It runs on two clocks. Money moves once a year: a premium comes in, charges go out, and interest and surplus are added. People move every month: some die, some cancel, and later, the survivors draw their pensions. Whoever leaves during a year gets the value at its end. |
| 173.5–191.0s | `repeat` | That repeats for eight hundred and fifty-two months, up to age one hundred and twenty-one. In month two hundred and four, the savings become a pension, and nobody can cancel any more. For ten years, every payment is due, whoever is alive. So the model counts both: people, and pensions. |
| 192.0–210.0s | `thousand` | How many get that far? Take a thousand contracts. In the model, about four hundred and eighty-five are cancelled, with a jump in year twelve, when a tax break begins. Thirty-five end with a death. Four hundred and eighty reach sixty-seven: seven in ten of them take the pension, and the rest take the money. |
| 210.9–228.5s | `promise` | How much of his pension was certain? On the day he signed, a hundred and forty-three euros a month: two thirds of it. The rest came from surplus, and from a better annuity factor. With lower rates, he would get a hundred and seventy. The promise is the floor. The insurer's results decide the rest. |
| 229.4–249.5s | `cash` | Last, the insurer's cash flows. For seventeen years, premiums come in, and more and more goes out to those who cancel. At sixty-seven, the lump sums go out, and then the pensions, fading over more than fifty years. In all, thirty-six thousand euros come in, and forty-five thousand go out. Interest covers the difference. |
| 250.4–257.9s | `end` | The classic deferred annuity, opened up. You'll find the model, its specification, and its sources in delib, part of lifelib. |

delib is spoken as “D E lib”, and RV_DE_S as “R V, D E S”.

The contract on screen is model point 1 throughout: a man of 50 who pays €3,000 a year for 17 years and draws a pension from 67. The older contract, with 2.75% guaranteed, is model point 6. The thousand contracts are whole numbers that follow the model's counts.

The declared rate of 2.55%, the annuity factors of 28 and 32, the charges, the cancellation rates and the three in ten who take the money are the model's assumptions. The €143 a month that was certain on the day he signed is not a figure of the model: it is the guaranteed savings at 67, €51,070, turned into a pension at the promised factor of 28.

Two runs are not part of delib, and are labelled on screen. In one, he stops paying after ten years (€133 a month). In the other, model point 1 gets delib's own low scenarios for the declared rate and the annuity factor (€170 a month).

Three facts come from outside delib: the history of the maximum rate (German Association of Actuaries, https://aktuar.de/content/PDF/Fachwissen/H%C3%B6chstrechnungszins_in_der_Lebensversicherung.pdf), the 19.8 million contracts (GDV, https://www.gdv.de/gdv/statistik/altersvorsorge-in-zahlen/zahl-der-klassischen-rentenversicherungen-im-jahr-2025-sinkt-199752) and the market's average declared rates for 2026 (https://www.cash-online.de/a/zinsanstieg-staerkt-lebensversicherer-klassische-policen-verlieren-im-neugeschaeft-713307/). The market's annuity factors, the tax rules and the minimum surrender value are in the `product-spec.md` and `sources.md` of the product in delib.

Figures: `RV_DE_S` of lifelib 0.17.8, run with modelx 0.33.0.
