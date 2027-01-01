# Rürup Pension (Basisrente) in Germany: narration script

Voice: Kokoro TTS, `af_heart` (US English). Length 4 min 48 s.

| Time | Line | Narration |
|---|---|---|
| 1.1–11.1s | `title` | In Germany, the Rürup pension is a deal: tax relief now, for money that can only come back as an income for life. Here is how it works, and how lifelib models it. |
| 12.1–34.9s | `product` | Its official name is Basisrente. It was made for the self-employed, and almost three million contracts are in force. Take a man of forty-five. He pays in six thousand euros a year, rising by two percent each year. In good years, he can add a top-up: here, up to four thousand. From sixty-seven, he gets an income for life: here, about eight hundred and seventy euros a month. |
| 35.9–58.8s | `tax` | The main attraction is tax. What he pays in comes off his taxable income, up to a limit of more than thirty thousand euros a year. At a tax rate of forty-two percent, ten thousand euros cost him only five thousand eight hundred. In return, the pension is taxed: ninety-five percent of it, if it starts in 2048. The bet is that his tax rate will be lower by then. |
| 61.1–78.8s | `rules` | The relief comes with five bans. He can't cash the contract in, sell it, borrow against it, or sign it over. And he can't leave it to his heirs. The money only comes out as a monthly income, for life, and not before sixty-two. In return, it is protected from creditors, up to a limit. |
| 79.7–95.0s | `stop` | What if money gets tight? He can't cancel, but he can stop paying. What he has saved stays in, keeps growing, and becomes a smaller pension. If he stops after ten years, he gets about three hundred and ninety euros a month, instead of eight hundred and seventy. |
| 96.3–111.8s | `death` | And if he dies before sixty-seven? Then nothing is paid, to anyone. His savings help pay for those who live on. He can add cover for his wife or children. But that, too, is paid as a pension, and it makes his own smaller: here, by seven percent. |
| 113.1–135.6s | `account` | Where does the money go? Seven and a half percent of each payment goes to administration, and the cost of the sale is spread over five years. The rest earns interest: here, two point six percent a year at first, then a little less, with one percent guaranteed. In all, he pays in two hundred and thirty-seven thousand euros, and by sixty-seven, that has grown to two hundred and sixty-six. |
| 137.3–156.2s | `factor` | At sixty-seven, a final bonus is added, and one number turns the account into a pension. The pension factor says how many euros a month he gets for every ten thousand. Twenty-eight are guaranteed from the start. By then, the insurer may offer more: here, thirty-one and a half. He gets the higher of the two. |
| 158.6–176.6s | `model` | Now, the model. Basis_DE_S is built with modelx, and it has two spaces. Data reads seven input files, once. Projection takes a contract number, and projects that contract, month by month. What stands out is what's missing: no surrender value, no loan, and no lump sum. |
| 178.0–195.6s | `year` | The contract runs in years, but the pension is monthly, so the model keeps two clocks. Take the sixth year. In its first month, the payments come in, less the charges. Every month, a few people die, and expenses are paid. At the end of the year, interest is added, and some contracts stop paying. |
| 196.5–213.8s | `ledgers` | Those who stop paying don't leave. So the model keeps two ledgers: one for contracts that still pay, and one for those that have stopped. In month two hundred and sixty-four, the two are added up, and turned into a pension. It is paid month after month, up to age one hundred and twenty-one. |
| 215.2–235.5s | `thousand` | Now, a thousand contracts. Nobody can cancel, so only death takes anyone out. In the model, four percent stop paying in each of the first five years, and fewer after that. When the pensions start, sixty-seven have died. Four hundred and twenty have stopped, and get a smaller pension. Five hundred and thirteen have paid to the end. |
| 236.5–253.7s | `sure` | How much of his pension is certain? Only what is guaranteed: one percent interest, and twenty-eight euros for every ten thousand. That makes about six hundred and forty euros a month. The extra interest, the final bonus, and the higher factor add the rest, and none of them is promised. |
| 255.0–275.1s | `cash` | Last, the insurer's cash flows. For twenty-two years, money comes in, and only costs go out: no surrenders, no death benefits. Then come the pensions, for more than fifty years. In total, a hundred and sixty-five thousand euros come in, and two hundred and seventy-six thousand go out. Interest has to cover the difference. |
| 277.6–284.7s | `end` | The Rürup pension, opened up. You'll find the model, its specification, and its sources in delib, part of lifelib. |

delib is spoken as “D E lib”, and Basis_DE_S as “BAH-zis, D E S”. Rürup is spoken as “ROO-roop”, and Basisrente as “BAH-zis-ren-ta”.

The contract on screen is model point 1 throughout: a man of 45 who signs in 2026 and pays to 67. The pension of €871 a month is what he gets if he pays to the end. The model pays €630 on average, because it counts those who have stopped paying too. His top-ups are the amounts that the model expects, €2,800 to €3,600 of the €4,000 that he may add. All of these are example figures, not quotes.

Three things are not part of delib, and are labelled so on screen: the man who stops paying after ten years (€392), the cover for his wife (€810), and the steps from the guaranteed pension (€637) to the full one. All are model point 1 with its inputs changed.

How many stop paying, and how long people live, are assumptions of delib. The insurers publish no figures for the first. For the second, the German life table for annuities, DAV 2004 R, belongs to the DAV, the association of German actuaries, so delib has a stand-in of the same shape. The thousand contracts are whole numbers that follow the model's counts.

The tax figures were checked on 1 January 2027: the limit of €32,308 for 2027, and the taxable part of a pension by the year in which it starts (income tax act, section 22). The tax rates of 42% and 25% are examples. The 2.9 million contracts are those of the end of 2025 (GDV). The rules are in the `product-spec.md` and `sources.md` of the product in delib.

Figures: `Basis_DE_S` of lifelib 0.17.8, run with modelx 0.33.0.
