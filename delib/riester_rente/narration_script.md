# Riester Pension in Germany: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 29 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–8.6s | `title` | In Germany, a Riester pension is a savings plan that the state pays into. Here is how it works, and how lifelib models it. |
| 9.6–30.3s | `product` | Take a woman of fifty. She earns forty-two thousand euros a year, and has one child. This year, she pays in twelve hundred and five euros. The state adds four hundred and seventy-five: a hundred and seventy-five for her, and three hundred for the child. At sixty-seven, she gets some of the money in cash, and the rest as an income for life. |
| 31.2–53.0s | `rule` | Why twelve hundred and five? The target is four percent of last year's pay. The state's money counts towards it, and she pays the rest. Once her child is grown up, the three hundred euros stop, and her own share goes up. With low pay, the state does most of the work. A mother of two on twenty thousand euros a year pays just sixty, and the state adds seven hundred and seventy-five. |
| 54.0–73.6s | `account` | Where does the money go? Charges come out first, and the rest earns interest: here, two point three percent a year. In the first years, the charges are higher than the interest, so the account is worth less than what was paid in. But the law gives her a guarantee. On the day her pension starts, every euro must be there: hers, and the state's. |
| 74.6–91.7s | `leave` | What if she wants out? If she cancels, the state takes its money back, and the tax that she has saved. If she moves to another provider, the state's money moves with her. And if she just stops paying, the contract stays, and so does the guarantee. More than one contract in five has gone that way. |
| 92.7–112.3s | `payout` | At sixty-seven, her account stands at almost forty-six thousand euros. She can take up to thirty percent in cash: here, thirteen thousand seven hundred. The rest becomes an income for life: ninety-three euros a month, and it can never fall. If she dies in the first ten years, the payments go on until the ten years are over. |
| 113.3–126.3s | `closed` | In January 2027, Riester pensions closed to new customers. A new plan has taken their place. But more than fourteen million contracts go on, under the old rules. This model is made for them. |
| 127.2–139.3s | `model` | Riester_DE_S is built with modelx, and it has two spaces. Data reads eight input files, once. Projection takes a contract number, and projects that contract, month by month. |
| 140.2–159.1s | `clocks` | The model runs on two clocks. The account moves once a year. Her payment goes in, and so does the state's, which always comes a year late. Charges come out, and interest is added. The number of contracts changes every month. Some end with a death, some are cancelled, some move to another provider, and the rest go on. |
| 160.0–181.7s | `convert` | In month two hundred and four, she turns sixty-seven. Now, and only now, the model tests the guarantee. It takes the account, or everything that was paid in, whichever is more. First, the cash comes off. Then, every ten thousand euros buys her twenty-nine euros a month. That rate was promised on the day she signed. If the rate of the day is better, she gets that one. |
| 182.7–196.8s | `repeat` | The model runs for seven hundred and thirty-two months, up to age one hundred and ten. After sixty-seven, nobody can cancel. For the first ten years, the payments go on even if she dies. After that, they end with her life. |
| 197.7–214.2s | `thousand` | How many get that far? Start with a thousand contracts like hers. By sixty-seven, in the model, forty-one have ended with a death, seventy-six have been cancelled, and a hundred and fifteen have moved to another provider. Seven hundred and sixty-eight reach the pension. |
| 215.1–234.5s | `guarantee` | What does the guarantee cost the insurer? Charges take money out, and interest has to earn it back. In her case, that is easy, because there is time. But take a woman who signed at fifty-seven, with interest at half a percent. At sixty-seven, five hundred and eighteen euros are missing, and the insurer has to add them. |
| 235.5–257.6s | `cash` | Last, the insurer's cash flows. For seventeen years, money comes in, from her and from the state, and a little goes out to those who leave. Then comes the cash, and then decades of small pensions. In total, twenty-nine thousand euros come in, and almost thirty-seven thousand go out. The difference comes from the four thousand that were already in her account, and from interest. |
| 258.6–265.6s | `end` | The Riester pension, opened up. You'll find the model, its specification, and its sources in delib, part of lifelib. |

delib is spoken as “D E lib”, Riester as “REE-ster”, and Riester_DE_S as “Riester, D E S”.

The contract on screen is model point 1: a woman of 50 who signed three years ago, earns €42,000 a year and has one child. Four more contracts run as delib ships them: a mother of two with low pay (model point 4), a man who pays half of what he should (7), a woman who signed at 57, at an interest rate of 0.5% (11), and a man who signed at 60 and takes his pension at 62 (13). Model point 10, a woman who stops paying, is only named.

One thing is not part of delib, and the video says so on screen: the lines that show the account at other interest rates, for model points 1, 11 and 13.

The interest rate, the charges, the pension rate and the numbers of people who leave are delib's assumptions. The thousand contracts are whole numbers that follow the model's counts.

The rules on the state's money, the guarantee and the ways out are in the `product-spec.md` and `sources.md` of the product in delib. Two things were looked up on 1 January 2027. The number of contracts, and the share of them that nobody pays into, are from the Federal Ministry of Labour (https://www.bmas.de/DE/Service/Statistiken-Open-Data/Statistik-zu-Riester-Vertraegen/statistik-zusaetzliche-altersvorsorge.html). The end of new contracts after 2026, and the old rules for the contracts that exist, are in the act as it was passed (https://dserver.bundestag.de/brd/2026/0206-26.pdf, article 2 number 3 and article 6 number 17).

Figures: `Riester_DE_S` of lifelib 0.17.8, run with modelx 0.33.0.
